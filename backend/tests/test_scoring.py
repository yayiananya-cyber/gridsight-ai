from app.evaluators.scoring import score,normalize,route_tokens,exact_match,normalized_match

def test_scoring():
    assert exact_match("Exit A","Exit A")
    assert not exact_match("Exit A","exit a")
    assert normalized_match("Exit A","exit a")
    assert score("Exit A","  exit   a. ","text")
    assert not score("Exit A","Exit B","text")
    assert score(12,"12.0","number")
    assert not score(12,"twelve","number")
    assert score(["Room A","J1","Exit A"],'["Room A","J1","Exit A"]',"route")
    assert score(["Room A","J1"],"Room A → J1","route")
    assert not score(["Room A","J1"],"J1 → Room A","route")
    assert not score("Yes",None,"text")

