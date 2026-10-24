import json
import os

token = os.environ.get("FIGMA_PERSONAL_ACCESS_TOKEN") or os.environ.get("FIGMA_TOKEN")
with open("tools/modal_dump.json", "w", encoding="utf-8") as f:
    pass

from tools.figma_client import inspect_node
data = inspect_node("mK7R7Z0Ip9t0sQgidwWsUn", "113-347", token, "tools/modal_dump.json")

def inspect_details(node):
    nid = node.get("id")
    name = node.get("name")
    box = node.get("absoluteBoundingBox", {})
    style = node.get("style", {})
    fills = node.get("fills", [])
    strokes = node.get("strokes", [])
    radius = node.get("cornerRadius")
    padding = {k: node.get(k) for k in ["paddingLeft", "paddingRight", "paddingTop", "paddingBottom", "itemSpacing"] if node.get(k) is not None}
    print(f"[{nid}] {name}:")
    print(f"  size: {box.get('width')}x{box.get('height')}, radius: {radius}")
    if padding:
        print(f"  padding: {padding}")
    if style:
        print(f"  font: {style.get('fontFamily')} {style.get('fontWeight')} {style.get('fontSize')}px, align: {style.get('textAlignHorizontal')}, color: {fills}")
    elif fills:
        print(f"  fills: {fills}")
    if strokes:
        print(f"  strokes: {strokes}, weight: {node.get('strokeWeight')}")
    for c in node.get("children", []):
        inspect_details(c)

inspect_details(data["nodes"]["113:347"]["document"])
