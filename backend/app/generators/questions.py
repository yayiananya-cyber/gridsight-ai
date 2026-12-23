"""Generate semantic tasks and verify answers directly against the scene."""
import hashlib
import json
import random
from app.algorithms.graph import adjacency, reachable, shortest, independent_distance, distance, check_scene

CATEGORIES=("object","spatial","route","obstacle","connectivity","multistep")

def solve(scene, spec):
    adj=adjacency(scene); kind=spec["kind"]
    if kind=="count":
        return sum(n["kind"]==spec["object"] for n in scene["nodes"].values()) if spec["object"] in ("room","exit") else sum(o["kind"]==spec["object"] for o in scene["objects"])
    if kind=="nearest":
        ranks=sorted((distance(scene,spec["room"],e),e) for e,n in scene["nodes"].items() if n["kind"]=="exit")
        if len(ranks)<2 or ranks[0][0]==ranks[1][0]: raise ValueError("Ambiguous nearest exit")
        return ranks[0][1]
    if kind=="relative":
        a,b=scene["nodes"][spec["a"]],scene["nodes"][spec["b"]]
        if a["x"]==b["x"]: raise ValueError("No horizontal ordering")
        return "Left" if a["x"]<b["x"] else "Right"
    if kind=="blocked_count":
        return sum(e["blocked"] for e in scene["edges"])
    if kind=="degree":
        return len(adj[spec["node"]])
    if kind=="exit_count":
        return sum(reachable(adj,spec["room"],n) for n,p in scene["nodes"].items() if p["kind"]=="exit")
    if kind=="closure":
        changed={**scene,"edges":[{**e,"blocked":True} if frozenset((e["a"],e["b"]))==frozenset((spec["a"],spec["b"])) else e for e in scene["edges"]]}
        changed_adj=adjacency(changed)
        exits=[n for n,p in scene["nodes"].items() if p["kind"]=="exit"]
        values=[reachable(changed_adj,spec["room"],n) for n in exits]
        if values!=[independent_distance(changed,spec["room"],n)!=float("inf") for n in exits]:
            raise ValueError("Closure verification failed")
        return sum(values)
    if kind=="blocked":
        pair=frozenset((spec["a"],spec["b"]))
        matches=[e for e in scene["edges"] if frozenset((e["a"],e["b"]))==pair]
        if len(matches)!=1: raise ValueError("Missing connection")
        return "Yes" if matches[0]["blocked"] else "No"
    if kind=="reachable":
        result=reachable(adj,spec["start"],spec["end"])
        if result!=(independent_distance(scene,spec["start"],spec["end"])!=float("inf")):
            raise ValueError("Connectivity verification failed")
        return "Yes" if result else "No"
    if kind in ("route","via"):
        stops=[spec["start"]]+([spec["via"]] if kind=="via" else [])+[spec["end"]]
        result=[]; total=0
        for a,b in zip(stops,stops[1:]):
            path,dist=shortest(adj,a,b)
            if not path or dist!=independent_distance(scene,a,b): raise ValueError("Route verification failed")
            result+=path if not result else path[1:]; total+=dist
        if len(set(result))!=len(result): raise ValueError("Route repeats a node")
        return result
    raise ValueError("Unknown task type")

def generate_questions(scene, revision=0):
    check_scene(scene)
    rng=random.Random((scene["seed"] ^ 0x9E3779B9)+revision*104729)
    rooms=[k for k,n in scene["nodes"].items() if n["kind"]=="room"]
    exits=[k for k,n in scene["nodes"].items() if n["kind"]=="exit"]
    junctions=[k for k,n in scene["nodes"].items() if n["kind"]=="junction"]
    edges=[e for e in scene["edges"] if e["kind"]=="corridor"]
    rng.shuffle(rooms); rng.shuffle(exits); rng.shuffle(junctions); rng.shuffle(edges)
    candidates={k:[] for k in CATEGORIES}
    for obj in ("room","exit","stairs","extinguisher"):
        plural={"room":"rooms","exit":"emergency exits","stairs":"stair symbols","extinguisher":"fire extinguishers"}[obj]
        candidates["object"].append((f"How many {plural} are shown?",{"kind":"count","object":obj},"number"))
    rng.shuffle(candidates["object"])
    for room in rooms:
        candidates["spatial"].append((f"Which exit is closest to {room} in a straight line?",{"kind":"nearest","room":room},"text"))
        for ex in exits:
            candidates["spatial"].append((f"Is {room} to the left or right of {ex} in the diagram?",{"kind":"relative","a":room,"b":ex},"text"))
            candidates["route"].append((f"What is the shortest traversable route from {room} to {ex}? List every node in order. Break distance ties alphabetically by node sequence.",{"kind":"route","start":room,"end":ex},"route"))
            candidates["connectivity"].append((f"Is {ex} reachable from {room} using open connections?",{"kind":"reachable","start":room,"end":ex},"text"))
            candidates["connectivity"].append((f"How many exits can {room} reach using open connections?",{"kind":"exit_count","room":room},"number"))
            for e in edges[:3]:
                a,b=e["a"],e["b"]
                if not e["blocked"]:
                    candidates["multistep"].append((f"If the connection between {a} and {b} were closed, how many exits could {room} reach?",{"kind":"closure","room":room,"a":a,"b":b},"number"))
            for j in junctions[:4]:
                candidates["multistep"].append((f"Travel from {room} to {ex} via {j}. List the shortest route for each leg, in order. Break ties alphabetically by node sequence.",{"kind":"via","start":room,"end":ex,"via":j},"route"))
    for e in edges:
        a,b=e["a"],e["b"]
        candidates["obstacle"].append((f"Is the direct connection between {a} and {b} blocked?",{"kind":"blocked","a":a,"b":b},"text"))
    candidates["obstacle"].append(("How many connections are marked with a red blockage symbol?",{"kind":"blocked_count"},"number"))
    for j in junctions:
        candidates["connectivity"].append((f"How many open connections directly meet at {j}?",{"kind":"degree","node":j},"number"))
    result=[]; seen=set()
    for category in CATEGORIES:
        rng.shuffle(candidates[category])
        for text,spec,fmt in candidates[category]:
            key=json.dumps(spec,sort_keys=True)
            if key in seen: continue
            try: answer=solve(scene,spec)
            except ValueError: continue
            seen.add(key)
            result.append({"text":text,"category":category,"difficulty":scene["difficulty"],"spec":spec,
                           "answer":answer,"format":fmt,"method":{"count":"scene object count","nearest":"Euclidean distance","relative":"horizontal coordinate comparison","blocked":"edge inspection","blocked_count":"blocked edge count","degree":"open edge count","exit_count":"BFS exit count","closure":"BFS after closure and NetworkX cross-check","reachable":"BFS and NetworkX cross-check","route":"Dijkstra and NetworkX distance cross-check","via":"Dijkstra per leg and NetworkX distance cross-check"}[spec["kind"]]})
            break
    return result

def verify_question(scene, question):
    return solve(scene,question["spec"])==question["answer"]

def fingerprint(scene, spec):
    return hashlib.sha256(json.dumps([scene,spec],sort_keys=True).encode()).hexdigest()

