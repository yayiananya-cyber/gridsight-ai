"""Build a reproducible portable dataset and reference reports."""
import argparse,json,shutil
from pathlib import Path
from alembic import command
from alembic.config import Config
from app.database.session import SessionLocal
from app.core.config import DATA_DIR
from app.services.challenges import create_challenge
from app.services.evaluation import ensure_models,evaluate
from app.services.analytics import analytics
from app.services.reports import csv_report,pdf_report

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--output",type=Path,default=Path("../datasets/sample"))
    args=parser.parse_args(); out=args.output; out.mkdir(parents=True,exist_ok=True)
    command.upgrade(Config("alembic.ini"),"head")
    with SessionLocal() as db:
        ensure_models(db)
        cs=[create_challenge(db,1000+i,("easy","medium","hard","expert")[i%4]) for i in range(20)]
        records=[]
        for c in cs:
            image=c.image
            stem=f"{image.seed}-{image.difficulty}"
            shutil.copyfile(DATA_DIR/image.png,out/(stem+".png"))
            shutil.copyfile(DATA_DIR/image.svg,out/(stem+".svg"))
            records.append({"image":stem+".png","seed":image.seed,"difficulty":image.difficulty,"scene":image.scene.data,
                "questions":[{"text":q.text,"category":q.category,"spec":q.spec,"answer":q.truth.answer,"method":q.truth.method} for q in c.questions]})
        (out/"dataset.json").write_text(json.dumps(records,indent=2),encoding="utf-8")
        evaluate(db,cs,"mock")
        data=analytics(db,model="mock")
        reports=out.parent.parent/"reports"; reports.mkdir(exist_ok=True)
        (reports/"mock-report.csv").write_bytes(csv_report(data))
        (reports/"mock-report.pdf").write_bytes(pdf_report(data))

if __name__=="__main__": main()

