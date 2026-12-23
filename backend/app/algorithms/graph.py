"""Reference algorithms over scene data. No model calls are made here."""
from collections import deque
import heapq
import math
import networkx as nx

def adjacency(scene):
    adj={n:{} for n in scene["nodes"]}
    for e in scene["edges"]:
        if not e["blocked"]:
            a,b,w=e["a"],e["b"],e["weight"]
            adj[a][b]=w; adj[b][a]=w
    return adj

def reachable(adj, start, end):
    queue=deque([start]); seen={start}
    while queue:
        n=queue.popleft()
        if n==end: return True
        for nxt in adj[n]:
            if nxt not in seen: seen.add(nxt); queue.append(nxt)
    return False

def shortest(adj, start, end):
    # Lexicographic path ordering makes equal-distance routes reproducible.
    heap=[(0,(start,),start)]; best={}
    while heap:
        dist,path,n=heapq.heappop(heap)
        if n in best: continue
        best[n]=dist
        if n==end: return list(path),dist
        for nxt,w in adj[n].items():
            if nxt not in best: heapq.heappush(heap,(dist+w,path+(nxt,),nxt))
    return [],math.inf

def independent_distance(scene, start, end):
    g=nx.Graph()
    g.add_nodes_from(scene["nodes"])
    g.add_weighted_edges_from((e["a"],e["b"],e["weight"]) for e in scene["edges"] if not e["blocked"])
    try: return nx.shortest_path_length(g,start,end,weight="weight")
    except nx.NetworkXNoPath: return math.inf

def distance(scene, a, b):
    p,q=scene["nodes"][a],scene["nodes"][b]
    return math.hypot(p["x"]-q["x"],p["y"]-q["y"])

def check_scene(scene):
    nodes=scene["nodes"]; pairs=set()
    if not nodes: raise ValueError("Empty scene")
    for n in nodes.values():
        if not (0<=n["x"]<=scene["width"] and 0<=n["y"]<=scene["height"]):
            raise ValueError("Node outside image")
    for e in scene["edges"]:
        a,b=e["a"],e["b"]; pair=frozenset((a,b))
        if a not in nodes or b not in nodes or a==b or pair in pairs or e["weight"]<=0:
            raise ValueError("Invalid edge")
        pairs.add(pair)
        p,q=nodes[a],nodes[b]
        if e["weight"]!=abs(p["x"]-q["x"])+abs(p["y"]-q["y"]):
            raise ValueError("Edge length mismatch")
    return True

