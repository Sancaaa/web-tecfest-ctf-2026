import json

with open("tools/dump_60-137.json", "r", encoding="utf-8") as f:
    d = json.load(f)

doc = d['nodes']['60:137']['document']['children'][0]['children'][0]
navbar = [c for c in doc['children'] if c['id'] == '60:1005'][0]

out = []

def dump_node(n, indent=0):
    pref = "  " * indent
    name = n.get("name", "")
    nid = n.get("id", "")
    ntype = n.get("type", "")
    bbox = n.get("absoluteBoundingBox", {})
    w, h = bbox.get("width"), bbox.get("height")
    fills = n.get("fills", [])
    strokes = n.get("strokes", [])
    radius = n.get("cornerRadius", 0)
    out.append(f"{pref}[{nid}] {name} ({ntype}) {w}x{h} radius={radius}")
    if fills:
        out.append(f"{pref}  fills: {fills}")
    if strokes:
        out.append(f"{pref}  strokes: {strokes} weight={n.get('strokeWeight')}")
    if n.get("effects"):
        out.append(f"{pref}  effects: {n.get('effects')}")
    if ntype == "TEXT":
        out.append(f"{pref}  text: {n.get('characters')} style={n.get('style')}")
    for c in n.get("children", []):
        dump_node(c, indent + 1)

dump_node(navbar)

with open("tools/navbar_figma.txt", "w", encoding="utf-8") as f:
    f.write("\n".join(out))

print("Wrote tools/navbar_figma.txt")
