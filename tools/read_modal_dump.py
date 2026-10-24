import json

with open("tools/modal_dump.json", "r", encoding="utf-8") as f:
    data = json.load(f)

def rgb_to_hex(color):
    if not color:
        return ""
    r = int(round(color.get("r", 0) * 255))
    g = int(round(color.get("g", 0) * 255))
    b = int(round(color.get("b", 0) * 255))
    a = color.get("a", 1.0)
    if a < 1.0:
        return f"rgba({r}, {g}, {b}, {a:.2f})"
    return f"#{r:02x}{g:02x}{b:02x}"

def walk(node, depth=0):
    nid = node.get("id")
    name = node.get("name")
    box = node.get("absoluteBoundingBox", {})
    style = node.get("style", {})
    fills = [rgb_to_hex(f.get("color")) for f in node.get("fills", []) if f.get("color")]
    strokes = [rgb_to_hex(s.get("color")) for s in node.get("strokes", []) if s.get("color")]
    radius = node.get("cornerRadius")
    effects = [e.get("type") for e in node.get("effects", []) if e.get("visible", True)]
    
    extra = []
    if fills: extra.append(f"fill={fills}")
    if strokes: extra.append(f"stroke={strokes} (w={node.get('strokeWeight')})")
    if radius: extra.append(f"r={radius}")
    if style:
        extra.append(f"font='{style.get('fontFamily')}' {style.get('fontWeight')} {style.get('fontSize')}px ({style.get('textAlignHorizontal')})")
    if effects: extra.append(f"effects={effects}")
    
    w = box.get("width")
    h = box.get("height")
    print("  " * depth + f"[{nid}] '{name}' ({node.get('type')}) {w}x{h} " + " | ".join(extra))
    for c in node.get("children", []):
        walk(c, depth + 1)

walk(data["nodes"]["113:347"]["document"])
