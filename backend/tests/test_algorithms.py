import math
import pytest
from app.algorithms.graph import adjacency,reachable,shortest,check_scene
from app.generators.scene import generate_scene,LEVELS
from app.generators.questions import generate_questions,verify_question,solve

def test_graph_algorithms():
    adj={"A":{"B":2,"C":8},"B":{"A":2,"C":3},"C":{"A":8,"B":3},"D":{}}
    assert reachable(adj,"A","C")
    assert not reachable(adj,"A","D")
    assert shortest(adj,"A","C")==(["A","B","C"],5)
    assert shortest(adj,"A","D")==([],math.inf)
    tied={"A":{"B":1,"C":1},"B":{"D":1},"C":{"D":1},"D":{}}
    assert shortest(tied,"A","D")==(["A","B","D"],2)

@pytest.mark.parametrize("level",LEVELS)
def test_generation_reproducible_and_verified(level):
    for seed in range(30):
        scene=generate_scene(seed,level)
        assert scene==generate_scene(seed,level)
        assert check_scene(scene)
        tasks=generate_questions(scene)
        assert len(tasks)==6
        assert len({q["text"] for q in tasks})==6
        assert all(verify_question(scene,q) for q in tasks)
        bad={**tasks[0],"answer":-999}
        assert not verify_question(scene,bad)
        assert tasks==generate_questions(generate_scene(seed,level))
    assert generate_scene(1,level)!=generate_scene(2,level)

def test_invalid_scene_and_ambiguous_question():
    s=generate_scene(1,"easy")
    s["edges"][0]["weight"]=-1
    with pytest.raises(ValueError): check_scene(s)
    s=generate_scene(1,"easy")
    s["nodes"]["Room A"]["x"]=550
    s["nodes"]["Room A"]["y"]=370
    s["nodes"]["Exit A"]["y"]=370
    s["nodes"]["Exit B"]["y"]=370
    with pytest.raises(ValueError): solve(s,{"kind":"nearest","room":"Room A"})

