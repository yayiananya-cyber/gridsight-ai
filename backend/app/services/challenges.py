import json
import secrets
from uuid import uuid4
from app.core.config import DATA_DIR
from app.generators.scene import generate_scene,render_scene,LEVELS
from app.generators.questions import generate_questions,verify_question
from app.models.entities import GeneratedImage,SceneMetadata,Challenge,Question,GroundTruthAnswer

def uid(): return str(uuid4())

def question_record(q,difficulty):
    return Question(id=uid(),text=q["text"],category=q["category"],difficulty=difficulty,
        format=q["format"],spec=q["spec"],truth=GroundTruthAnswer(answer=q["answer"],method=q["method"]))

def create_challenge(db, seed=None, difficulty="medium"):
    if difficulty not in LEVELS: raise ValueError("Unknown difficulty")
    seed=secrets.randbelow(2**31) if seed is None else seed
    scene=generate_scene(seed,difficulty)
    questions=generate_questions(scene)
    if len(questions)!=6 or not all(verify_question(scene,q) for q in questions):
        raise ValueError("Scene did not produce six verified tasks")
    image_id=uid(); png=f"{image_id}.png"; svg=f"{image_id}.svg"
    render_scene(scene,DATA_DIR/png,DATA_DIR/svg)
    image=GeneratedImage(id=image_id,png=png,svg=svg,seed=seed,difficulty=difficulty,scene=SceneMetadata(data=scene))
    challenge=Challenge(id=uid(),image=image,saved=True)
    for q in questions:
        challenge.questions.append(question_record(q,difficulty))
    try:
        db.add(challenge); db.commit()
    except Exception:
        db.rollback(); (DATA_DIR/png).unlink(missing_ok=True); (DATA_DIR/svg).unlink(missing_ok=True); raise
    return challenge

def serialize(ch):
    return {"id":ch.id,"image_id":ch.image_id,"seed":ch.image.seed,"difficulty":ch.image.difficulty,
            "image_url":f"/api/images/{ch.image_id}.png","svg_url":f"/api/images/{ch.image_id}.svg",
            "saved":ch.saved,"question_revision":ch.question_revision,"created_at":ch.created_at.isoformat(),
            "questions":[{"id":q.id,"text":q.text,"category":q.category,"difficulty":q.difficulty,
                          "format":q.format,"answer":q.truth.answer,"method":q.truth.method} for q in ch.questions]}

def regenerate_questions(db,ch):
    scene=ch.image.scene.data
    old={q.text for q in ch.questions}
    for revision in range(ch.question_revision+1,ch.question_revision+101):
        tasks=generate_questions(scene,revision)
        if len(tasks)==6 and {q["text"] for q in tasks}!=old and all(verify_question(scene,q) for q in tasks):
            ch.questions.clear()
            db.flush()
            ch.questions.extend(question_record(q,ch.image.difficulty) for q in tasks)
            ch.question_revision=revision
            db.commit()
            return ch
    raise ValueError("No distinct verified question set found")

def remove_challenge(db,ch):
    png,svg=ch.image.png,ch.image.svg
    image=ch.image
    db.delete(image); db.commit()
    (DATA_DIR/png).unlink(missing_ok=True); (DATA_DIR/svg).unlink(missing_ok=True)

