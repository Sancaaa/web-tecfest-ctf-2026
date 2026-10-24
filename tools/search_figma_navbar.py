import json

with open("tools/dump_60-137.json", "r", encoding="utf-8") as f:
    data = json.load(f)

def search_nodes(node, path=""):
    name = node.get("name", "")
    nid = node.get("id", "")
    curr = f"{path} > {name} [{nid}]"
    if any(k in name.lower() for k in ["nav", "wood", "header", "bar", "plank"]):
        print(curr, node.get("type"))
    for child in node.get("children", []):
        search_nodes(child, curr)

search_nodes(data)
