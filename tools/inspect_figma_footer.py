import json

with open('tools/dump_60-137.json', 'r', encoding='utf-8') as f:
    d = json.load(f)

doc = d['nodes']['60:137']['document']['children'][0]['children'][0]
footer = [c for c in doc['children'] if 'footer' in c.get('name', '').lower() or c.get('id') == '104:837'][0]

def print_text_and_fills(n, depth=0):
    indent = '  ' * depth
    name = n.get('name', '')
    ntype = n.get('type', '')
    fills = n.get('fills', [])
    box = n.get('absoluteBoundingBox', {})
    if ntype == 'TEXT':
        font_info = n.get("style", {})
        print(f'{indent}TEXT: "{n.get("characters")}" size={font_info.get("fontSize")} font={font_info.get("fontFamily")} color={fills}')
    else:
        print(f'{indent}{name} ({ntype}) {box.get("width")}x{box.get("height")} fills={[f.get("type") for f in fills]}')
    for c in n.get('children', []):
        print_text_and_fills(c, depth + 1)

print_text_and_fills(footer)
