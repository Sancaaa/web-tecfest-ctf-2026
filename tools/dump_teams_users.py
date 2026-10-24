import os
import json
import sys

from figma_client import inspect_node, load_dotenv

load_dotenv()
token = os.environ.get("FIGMA_PERSONAL_ACCESS_TOKEN") or os.environ.get("FIGMA_TOKEN")
file_key = "mK7R7Z0Ip9t0sQgidwWsUn"

for nid in ["60-137", "108-2710", "111-274", "111-288"]:
    data = inspect_node(file_key, nid, token, f"tools/dump_{nid}.json")
    print(f"Dumped {nid}")
