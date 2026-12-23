"""Deterministic schematic floor plans and matching raster/vector renderers."""
import random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from xml.sax.saxutils import escape

LEVELS = ("easy", "medium", "hard", "expert")
WIDTH, HEIGHT = 1100, 740

def generate_scene(seed: int, difficulty: str) -> dict:
    if difficulty not in LEVELS:
        raise ValueError("Unknown difficulty")
    rng = random.Random(seed)
    level = LEVELS.index(difficulty)
    cols = 4 + (level >= 2) + (level >= 3)
    rows = 2 + (level >= 2)
    xs = [round(190 + i * 720 / (cols - 1)) + (rng.randint(-18,18) if 0<i<cols-1 else 0) for i in range(cols)]
    ys = [round(275 + j * 190 / (rows - 1)) + (rng.randint(-12,12) if 0<j<rows-1 else 0) for j in range(rows)]
    nodes, edges, objects = {}, [], []
    def node(name, x, y, kind):
        nodes[name] = {"x": x, "y": y, "kind": kind}
    def edge(a, b, kind="corridor"):
        p, q = nodes[a], nodes[b]
        edges.append({"a": a, "b": b, "weight": abs(p["x"]-q["x"])+abs(p["y"]-q["y"]), "blocked": False, "kind": kind})
    def junction(r, c):
        return f"J{r*cols+c+1}"
    for r, y in enumerate(ys):
        for c, x in enumerate(xs):
            node(junction(r,c), x, y, "junction")
    for r in range(rows):
        for c in range(cols):
            if c+1 < cols: edge(junction(r,c), junction(r,c+1))
            if r+1 < rows: edge(junction(r,c), junction(r+1,c))
    for side in range(2):
        for c, x in enumerate(xs):
            name = f"Room {chr(65+side*cols+c)}"
            node(name, x, 105 if side == 0 else 635, "room")
            edge(name, junction(0 if side == 0 else rows-1,c), "door")
    mid = rows//2
    node("Exit A", 48, ys[mid], "exit")
    node("Exit B", 1052, ys[mid], "exit")
    edge("Exit A", junction(mid,0), "exit")
    edge("Exit B", junction(mid,cols-1), "exit")
    candidates = [e for e in edges if e["kind"] == "corridor"]
    rng.shuffle(candidates)
    # Keep the traversable network connected while placing obstacles.
    import networkx as nx
    graph = nx.Graph()
    graph.add_edges_from((e["a"],e["b"]) for e in edges)
    for e in candidates:
        if sum(x["blocked"] for x in edges) >= 1 + level*2: break
        graph.remove_edge(e["a"],e["b"])
        if nx.is_connected(graph): e["blocked"] = True
        else: graph.add_edge(e["a"],e["b"])
    if level >= 2 and seed % 2:
        door = rng.choice([e for e in edges if e["kind"] == "door"])
        door["blocked"] = True
    for c in rng.sample(range(cols), 1+level):
        objects.append({"kind":"extinguisher","x":xs[c]+24,"y":ys[0]-30})
    for c in rng.sample(range(cols-1), 1+level//2):
        objects.append({"kind":"stairs","x":(xs[c]+xs[c+1])//2,"y":215})
    objects.append({"kind":"restricted","x":(xs[0]+xs[1])//2,"y":(ys[0]+ys[1])//2})
    return {"version":1,"seed":seed,"difficulty":difficulty,"width":WIDTH,"height":HEIGHT,
            "nodes":nodes,"edges":edges,"objects":objects}

def render_scene(scene: dict, png: Path, svg: Path):
    im = Image.new("RGB",(WIDTH,HEIGHT),"#eef3f7")
    d = ImageDraw.Draw(im)
    try: font = ImageFont.truetype("arial.ttf", 16); small = ImageFont.truetype("arial.ttf", 12)
    except OSError: font = ImageFont.load_default(size=16); small = ImageFont.load_default(size=12)
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" viewBox="0 0 {WIDTH} {HEIGHT}">']
    def rect(box, fill, stroke="none", sw=1):
        x,y,X,Y=box
        d.rectangle(box,fill=fill,outline=None if stroke=="none" else stroke,width=sw)
        parts.append(f'<rect x="{x}" y="{y}" width="{X-x}" height="{Y-y}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')
    def line(points, color, width):
        d.line(points,fill=color,width=width)
        parts.append(f'<polyline points="{ " ".join(f"{x},{y}" for x,y in points) }" fill="none" stroke="{color}" stroke-width="{width}"/>')
    def label(x,y,s,color="#20354b",tiny=False):
        f=small if tiny else font
        d.text((x,y),s,font=f,fill=color,anchor="mm")
        parts.append(f'<text x="{x}" y="{y}" fill="{color}" font-family="Arial" font-size="{12 if tiny else 16}" text-anchor="middle" dominant-baseline="middle">{escape(s)}</text>')
    rect((0,0,WIDTH,HEIGHT),"#eef3f7")
    label(550,26,"GRIDSIGHT  /  EVACUATION SCHEMATIC")
    n=scene["nodes"]
    # Paint the corridor outlines first, then their interiors so junctions remain open.
    for color,width in (("#526779",40),("#ffffff",32)):
        for e in scene["edges"]:
            a,b=n[e["a"]],n[e["b"]]
            line([(a["x"],a["y"]),(b["x"],b["y"])],color,width)
    for name,p in n.items():
        x,y=p["x"],p["y"]
        if p["kind"]=="room":
            rect((x-57,y-48,x+57,y+48),"#dbe8f5","#526779",3)
            # Door opening faces the corridor.
            door_y=y+48 if y<300 else y-48
            line([(x-13,door_y),(x+13,door_y)],"#ffffff",5)
            label(x,y,name)
        elif p["kind"]=="junction":
            label(x,y,name,tiny=True)
        elif p["kind"]=="exit":
            rect((x-34,y-23,x+34,y+23),"#13795b","#07563d",2)
            label(x,y,name,"#ffffff",True)
    for e in scene["edges"]:
        if e["blocked"]:
            a,b=n[e["a"]],n[e["b"]]; x=(a["x"]+b["x"])//2; y=(a["y"]+b["y"])//2
            rect((x-10,y-10,x+10,y+10),"#c73b42","#852027",2)
            label(x,y,"×","#ffffff")
        elif e["kind"]=="corridor":
            a,b=n[e["a"]],n[e["b"]]; x=(2*a["x"]+b["x"])//3; y=(2*a["y"]+b["y"])//3
            label(x,y,"↔" if a["y"]==b["y"] else "↕","#217959",True)
    for o in scene["objects"]:
        x,y=o["x"],o["y"]
        if o["kind"]=="extinguisher":
            rect((x-5,y-8,x+5,y+8),"#d94445","#852027"); label(x,y,"F","#ffffff",True)
        elif o["kind"]=="stairs":
            rect((x-17,y-11,x+17,y+11),"#d0d8df","#526779")
            for k in range(4): line([(x-14+k*8,y-9),(x-14+k*8,y+9)],"#526779",1)
            label(x,y-17,"STAIRS",tiny=True)
        else:
            rect((x-37,y-12,x+37,y+12),"#ffe6b1","#a46b19",2)
            label(x,y,"RESTRICTED",tiny=True)
    label(550,718,"F  Extinguisher     ×  Blocked link     Green  Exit / direction",tiny=True)
    png.parent.mkdir(parents=True,exist_ok=True)
    im.save(png); parts.append("</svg>"); svg.write_text("".join(parts),encoding="utf-8")

