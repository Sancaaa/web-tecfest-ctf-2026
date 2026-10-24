import json
import sys

sys.stdout.reconfigure(encoding="utf-8")

def analyze_fonts(json_file):
    print(f"\n=================== {json_file} ===================")
    with open(json_file, "r", encoding="utf-8") as f:
        data = json.load(f)
    
    found_texts = []
    def walk(node):
        if node.get("type") == "TEXT":
            style = node.get("style", {})
            chars = node.get("characters", "").strip().replace("\n", " ")
            nid = node.get("id")
            name = node.get("name")
            found_texts.append({
                "id": nid,
                "name": name,
                "text": chars[:40],
                "font": style.get("fontFamily"),
                "size": style.get("fontSize"),
                "weight": style.get("fontWeight"),
                "lineHeight": style.get("lineHeightPx")
            })
        for c in node.get("children", []):
            walk(c)
            
    for top_k, top_v in data.get("nodes", {}).items():
        doc = top_v.get("document", {})
        walk(doc)
        
    for item in found_texts:
        print(f"[{item['id']}] '{item['name']}': \"{item['text']}\" -> {item['font']} {item['weight']} {item['size']}px")

for f in ["tools/dump_60-137.json", "tools/dump_108-2710.json", "tools/dump_111-274.json"]:
    analyze_fonts(f)
