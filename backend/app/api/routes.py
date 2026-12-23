from datetime import date
from pathlib import Path
from fastapi import APIRouter,Depends,HTTPException,Response
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.models.entities import Challenge,GeneratedImage,AIModel,EvaluationRun,BenchmarkReport
from app.schemas.requests import GenerateRequest,DatasetRequest,EvaluateRequest,SaveRequest
from app.services.challenges import create_challenge,serialize,remove_challenge,uid,regenerate_questions
from app.services.evaluation import evaluate
from app.services.analytics import analytics
from app.services.reports import csv_report,pdf_report
from app.core.config import DATA_DIR,settings
from app.generators.questions import verify_question

router=APIRouter(prefix="/api")
def get_ch(db,id):
    ch=db.get(Challenge,id)
    if not ch: raise HTTPException(404,"Challenge not found")
    return ch

@router.get("/health")
def health(): return {"status":"ok"}

@router.get("/images/{filename}")
def image(filename:str,db:Session=Depends(get_db)):
    from fastapi.responses import FileResponse
    stem,_,ext=filename.rpartition(".")
    im=db.get(GeneratedImage,stem) if ext in ("png","svg") else None
    if not im: raise HTTPException(404,"Image not found")
    return FileResponse(DATA_DIR/(im.png if ext=="png" else im.svg),media_type="image/png" if ext=="png" else "image/svg+xml")

@router.post("/challenges",status_code=201)
def generate(req:GenerateRequest,db:Session=Depends(get_db)):
    try: return serialize(create_challenge(db,req.seed,req.difficulty))
    except ValueError as e: raise HTTPException(422,str(e))

@router.post("/datasets",status_code=201)
def dataset(req:DatasetRequest,db:Session=Depends(get_db)):
    ids=[]
    for i in range(req.count):
        ch=create_challenge(db,req.seed+i,("easy","medium","hard","expert")[i%4])
        ids.append(ch.id)
    return {"challenge_ids":ids,"questions":len(ids)*6}

@router.get("/challenges")
def challenges(db:Session=Depends(get_db)):
    return [serialize(c) for c in db.scalars(select(Challenge).order_by(Challenge.created_at.desc())).all()]

@router.get("/challenges/{id}")
def challenge(id:str,db:Session=Depends(get_db)): return serialize(get_ch(db,id))

@router.patch("/challenges/{id}")
def save(id:str,req:SaveRequest,db:Session=Depends(get_db)):
    ch=get_ch(db,id); ch.saved=req.saved; db.commit(); return serialize(ch)

@router.delete("/challenges/{id}",status_code=204)
def delete(id:str,db:Session=Depends(get_db)):
    remove_challenge(db,get_ch(db,id)); return Response(status_code=204)

@router.post("/challenges/{id}/regenerate",status_code=201)
def regenerate(id:str,db:Session=Depends(get_db)):
    ch=get_ch(db,id)
    return serialize(create_challenge(db,ch.image.seed,ch.image.difficulty))

@router.post("/challenges/{id}/verify")
def verify(id:str,db:Session=Depends(get_db)):
    ch=get_ch(db,id); scene=ch.image.scene.data
    return {"valid":all(verify_question(scene,{"spec":q.spec,"answer":q.truth.answer}) for q in ch.questions),"questions":len(ch.questions)}

@router.post("/challenges/{id}/questions/regenerate")
def regenerate_tasks(id:str,db:Session=Depends(get_db)):
    try: return serialize(regenerate_questions(db,get_ch(db,id)))
    except ValueError as e: raise HTTPException(422,str(e))

@router.get("/models")
def models(db:Session=Depends(get_db)):
    return [{"id":m.id,"name":m.name,"provider":m.provider,"is_mock":m.is_mock,
             "configured":m.is_mock or bool(settings.openai_api_key)} for m in db.scalars(select(AIModel)).all()]

def run_data(run,details=False):
    rs=run.results
    scored=[r for r in rs if r.status=="completed"]
    data={"id":run.id,"model_id":run.model_id,"model":run.model.name,"is_mock":run.model.is_mock,
          "status":run.status,"created_at":run.created_at.isoformat(),"total":len(rs),
          "correct":sum(r.correct for r in scored),"accuracy":round(100*sum(r.correct for r in scored)/len(scored),2) if scored else 0,
          "avg_ms":round(sum(r.latency_ms for r in rs)/len(rs),1) if rs else 0}
    if details:
        data["results"]=[{"question_id":r.question_id,"question":r.question_text,"category":r.category,"difficulty":r.difficulty,
                          "expected":r.expected,"response":r.response,"correct":r.correct,"status":r.status,
                          "latency_ms":round(r.latency_ms,1),"usage":r.usage,"error":r.error} for r in rs]
    return data

@router.post("/evaluations",status_code=201)
def run_evaluation(req:EvaluateRequest,db:Session=Depends(get_db)):
    ids=list(dict.fromkeys(req.challenge_ids))
    cs=[get_ch(db,id) for id in ids]
    try: return run_data(evaluate(db,cs,req.model_id),True)
    except ValueError as e: raise HTTPException(422,str(e))

@router.get("/evaluations")
def history(db:Session=Depends(get_db)):
    return [run_data(r) for r in db.scalars(select(EvaluationRun).order_by(EvaluationRun.created_at.desc())).all()]

@router.get("/evaluations/{id}")
def detail(id:str,db:Session=Depends(get_db)):
    run=db.get(EvaluationRun,id)
    if not run: raise HTTPException(404,"Run not found")
    return run_data(run,True)

def filters(model:str|None=None,category:str|None=None,difficulty:str|None=None,start:date|None=None,end:date|None=None,status:str|None=None):
    return dict(model=model,category=category,difficulty=difficulty,start=start,end=end,status=status)

@router.get("/analytics")
def get_analytics(f=Depends(filters),db:Session=Depends(get_db)): return analytics(db,**f)

@router.get("/compare")
def compare(f=Depends(filters),db:Session=Depends(get_db)): return analytics(db,**f)["models"]

@router.get("/reports/{format}")
def report(format:str,f=Depends(filters),db:Session=Depends(get_db)):
    if format not in ("csv","pdf"): raise HTTPException(400,"Use csv or pdf")
    data=analytics(db,**f)
    db.add(BenchmarkReport(id=uid(),format=format,filters={k:str(v) for k,v in f.items() if v is not None},snapshot=data))
    db.commit()
    return Response(content=csv_report(data) if format=="csv" else pdf_report(data),
                    media_type="text/csv" if format=="csv" else "application/pdf",
                    headers={"Content-Disposition":f'attachment; filename="gridsight-report.{format}"'})

