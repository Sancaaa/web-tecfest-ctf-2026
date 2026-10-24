import json
import os
import sys

from figma_client import inspect_node, load_dotenv, download_assets

load_dotenv()
token = os.environ.get("FIGMA_PERSONAL_ACCESS_TOKEN") or os.environ.get("FIGMA_TOKEN")
file_key = "mK7R7Z0Ip9t0sQgidwWsUn"

out_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "CTFd", "themes", "tecart", "static", "img", "demo")
os.makedirs(out_dir, exist_ok=True)

download_assets(file_key, ["118:1295"], token, out_dir, img_format="png", scale=2.0)
src = os.path.join(out_dir, "118-1295.png")
dst = os.path.join(out_dir, "howdy.png")
if os.path.exists(src):
    if os.path.exists(dst):
        os.remove(dst)
    os.rename(src, dst)
    print("Saved to", dst)
