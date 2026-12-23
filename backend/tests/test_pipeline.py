from fastapi.testclient import TestClient
from app.main import app
from app.evaluators.providers import MockProvider

def test_complete_pipeline(monkeypatch):
    with TestClient(app) as client:
        assert client.get("/api/health").json()["status"]=="ok"
        r=client.post("/api/challenges",json={"seed":42,"difficulty":"hard"})
        assert r.status_code==201,r.text
        c=r.json()
        assert client.get(c["image_url"]).content.startswith(b"\x89PNG")
        assert client.get(c["svg_url"]).status_code==200
        assert client.post("/api/challenges/"+c["id"]+"/verify").json()["valid"]
        other=client.post("/api/challenges/"+c["id"]+"/regenerate").json()
        assert [q["answer"] for q in sorted(c["questions"],key=lambda q:q["category"])]==[q["answer"] for q in sorted(other["questions"],key=lambda q:q["category"])]
        monkeypatch.setattr(MockProvider,"evaluate",lambda *args,**kwargs:("incorrect",{}))
        run=client.post("/api/evaluations",json={"challenge_ids":[c["id"]],"model_id":"mock"})
        assert run.status_code==201,run.text
        data=run.json()
        assert data["is_mock"] and data["accuracy"]==0
        assert all(not r["correct"] for r in data["results"])
        assert client.get("/api/evaluations/"+data["id"]).status_code==200
        stats=client.get("/api/analytics?model=mock&difficulty=hard").json()
        assert stats["overall"]["total"]>=6
        for fmt,magic in [("pdf",b"%PDF"),("csv",b"\xef\xbb\xbf")]:
            response=client.get("/api/reports/"+fmt)
            assert response.status_code==200 and response.content.startswith(magic)
        assert client.delete("/api/challenges/"+c["id"]).status_code==204
        assert client.get("/api/evaluations/"+data["id"]).json()["total"]==6
        regenerated=client.post("/api/challenges/"+other["id"]+"/questions/regenerate")
        assert regenerated.status_code==200,regenerated.text
        assert regenerated.json()["question_revision"]>0
        assert {q["text"] for q in regenerated.json()["questions"]}!={q["text"] for q in other["questions"]}
        assert client.post("/api/challenges/"+other["id"]+"/verify").json()["valid"]
        assert client.post("/api/challenges",json={"difficulty":"invalid"}).status_code==422

def test_dataset_and_missing_key():
    from app.core.config import settings
    from unittest.mock import patch
    with TestClient(app) as client:
        ds=client.post("/api/datasets",json={"seed":500,"count":4})
        assert ds.status_code==201 and ds.json()["questions"]==24
        with patch.object(settings,"openai_api_key",""):
            response=client.post("/api/evaluations",json={"challenge_ids":ds.json()["challenge_ids"][:1],"model_id":"openai"})
            assert response.status_code==422

