import json
import os
import sys

from figma_client import inspect_node, load_dotenv, download_assets

load_dotenv()
token = os.environ.get("FIGMA_PERSONAL_ACCESS_TOKEN") or os.environ.get("FIGMA_TOKEN")
file_key = "mK7R7Z0Ip9t0sQgidwWsUn"

data = inspect_node(file_key, "113-347", token)
if not data:
    print("No data returned")
    sys.exit(1)

def print_tree(node, depth=0):
    nid = node.get("id")
    name = node.get("name")
    ntype = node.get("type")
    fills = [f.get("type") for f in node.get("fills", [])]
    print("  " * depth + f"[{nid}] {name} ({ntype}) fills={fills}")
    for c in node.get("children", []):
        print_tree(c, depth + 1)

doc = data["nodes"]["113:347"]["document"]
print_tree(doc)
