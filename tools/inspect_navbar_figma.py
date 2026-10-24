import json

with open("tools/dump_60-137.json", "r", encoding="utf-8") as f:
    d = json.load(f)

doc = d['nodes']['60:137']['document']['children'][0]['children'][0]
navbar = [c for c in doc['children'] if c['id'] == '60:1005'][0]

print("Navbar properties:")
print("fills:", navbar.get('fills'))
print("absoluteBoundingBox:", navbar.get('absoluteBoundingBox'))
print("children count:", len(navbar.get('children', [])))

def inspect_tree(node, depth=0):
    indent = "  " * depth
    nid = node.get("id")
    name = node.get("name")
    ntype = node.get("type")
    fills = [f.get("type") for f in node.get("fills", [])]
    box = node.get("absoluteBoundingBox", {})
    w, h = box.get("width"), box.get("height")
    print(f"{indent}{name} [{nid}] ({ntype}) fills={fills} size={w}x{h}")
    for ch in node.get("children", []):
        inspect_tree(ch, depth + 1)

inspect_tree(navbar)
