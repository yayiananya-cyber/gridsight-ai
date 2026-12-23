from time import perf_counter
from app.core.config import DATA_DIR,settings
from app.models.entities import AIModel,EvaluationRun,EvaluationResult
from app.services.challenges import uid
from app.evaluators.providers import provider_for
from app.evaluators.scoring import score

def ensure_models(db):
    for id_,provider,name,mock in [("mock","mock","Mock simulator",True),("openai","openai",settings.openai_vision_model,False)]:
        m=db.get(AIModel,id_)
        if not m: db.add(AIModel(id=id_,provider=provider,name=name,is_mock=mock))
        elif id_=="openai": m.name=name
    db.commit()

def evaluate(db,challenges,model_id):
    model=db.get(AIModel,model_id)
    if not model: raise ValueError("Unknown model")
    if model.provider=="openai" and not settings.openai_api_key:
        raise ValueError("Live evaluation requires OPENAI_API_KEY in .env.")
    provider=provider_for(model.provider)
    run=EvaluationRun(id=uid(),model_id=model.id,status="running")
    db.add(run); db.flush()
    errors=0
    for ch in challenges:
        for q in ch.questions:
            start=perf_counter(); response=None; usage={}; error=None
            try:
                # Reference values never cross the live provider boundary.
                kwargs={"reference":q.truth.answer,"seed":ch.image.seed} if model.is_mock else {}
                response,usage=provider.evaluate(DATA_DIR/ch.image.png,q.text,**kwargs)
            except Exception as exc:
                error=f"{type(exc).__name__}: evaluation request failed"; errors+=1
            elapsed=(perf_counter()-start)*1000
            db.add(EvaluationResult(id=uid(),run_id=run.id,question_id=q.id,question_text=q.text,
                category=q.category,difficulty=q.difficulty,expected=q.truth.answer,response=response,
                correct=score(q.truth.answer,response,q.format) if not error else False,
                status="error" if error else "completed",latency_ms=elapsed,usage=usage,error=error))
    run.status="completed" if not errors else ("failed" if errors==sum(len(c.questions) for c in challenges) else "partial")
    db.commit()
    return run

