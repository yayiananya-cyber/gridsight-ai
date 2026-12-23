from collections import defaultdict,Counter
from sqlalchemy import select,func
from app.models.entities import GeneratedImage,Question,EvaluationRun,EvaluationResult,AIModel

def analytics(db,model=None,category=None,difficulty=None,start=None,end=None,status=None):
    stmt=select(EvaluationResult,EvaluationRun,AIModel).join(EvaluationRun,EvaluationResult.run_id==EvaluationRun.id).join(AIModel,EvaluationRun.model_id==AIModel.id)
    if model: stmt=stmt.where(AIModel.id==model)
    if category: stmt=stmt.where(EvaluationResult.category==category)
    if difficulty: stmt=stmt.where(EvaluationResult.difficulty==difficulty)
    if start: stmt=stmt.where(func.date(EvaluationRun.created_at)>=start.isoformat())
    if end: stmt=stmt.where(func.date(EvaluationRun.created_at)<=end.isoformat())
    if status: stmt=stmt.where(EvaluationResult.status==status)
    rows=db.execute(stmt).all()
    def bucket(): return {"total":0,"correct":0,"errors":0,"latency":0}
    overall=bucket(); cats=defaultdict(bucket); levels=defaultdict(bucket); models=defaultdict(bucket); failures=Counter()
    for r,run,m in rows:
        for b in (overall,cats[r.category],levels[r.difficulty],models[(m.id,m.name,m.is_mock)]):
            b["total"]+=1; b["correct"]+=int(r.correct); b["errors"]+=int(r.status=="error"); b["latency"]+=r.latency_ms
        if not r.correct: failures[r.category]+=1
    def finish(b):
        n=b["total"]; scored=n-b["errors"]
        return {"total":n,"correct":b["correct"],"errors":b["errors"],"accuracy":round(100*b["correct"]/scored,2) if scored else 0,
                "avg_ms":round(b["latency"]/n,1) if n else 0}
    return {"images":db.scalar(select(func.count()).select_from(GeneratedImage)),
            "questions":db.scalar(select(func.count()).select_from(Question)),
            "runs":db.scalar(select(func.count()).select_from(EvaluationRun)),
            "overall":finish(overall),"categories":[{"name":k,**finish(v)} for k,v in sorted(cats.items())],
            "difficulties":[{"name":k,**finish(levels[k])} for k in ("easy","medium","hard","expert") if k in levels],
            "models":[{"id":k[0],"name":k[1],"is_mock":k[2],**finish(v)} for k,v in models.items()],
            "failures":[{"name":k,"count":v} for k,v in failures.most_common()]}

