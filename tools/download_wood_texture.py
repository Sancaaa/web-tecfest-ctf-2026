import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import urllib.request
import json
from tools.figma_client import load_dotenv

load_dotenv()
token = os.environ.get("FIGMA_PERSONAL_ACCESS_TOKEN") or os.environ.get("FIGMA_TOKEN")
file_key = "mK7R7Z0Ip9t0sQgidwWsUn"

# Test 1: Get image URL for image fill eeb46bbcd419241df45cf4d9a5841b7657acbbc3
url = f"https://api.figma.com/v1/files/{file_key}/images"
req = urllib.request.Request(url, headers={"X-Figma-Token": token})
try:
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read().decode("utf-8"))
        images = data.get("meta", {}).get("images", {})
        print("Image fill found:", 'eeb46bbcd419241df45cf4d9a5841b7657acbbc3' in images)
        if 'eeb46bbcd419241df45cf4d9a5841b7657acbbc3' in images:
            img_url = images['eeb46bbcd419241df45cf4d9a5841b7657acbbc3']
            print("Downloading raw wood texture from Figma...")
            os.makedirs("CTFd/themes/tecart/static/img", exist_ok=True)
            urllib.request.urlretrieve(img_url, "CTFd/themes/tecart/static/img/wood-navbar-raw.png")
            print("Saved CTFd/themes/tecart/static/img/wood-navbar-raw.png successfully!")
except Exception as e:
    print("Error:", e)

# Test 2: Also render node 60:1006 directly
url2 = f"https://api.figma.com/v1/images/{file_key}?ids=60:1006&format=png&scale=2"
req2 = urllib.request.Request(url2, headers={"X-Figma-Token": token})
try:
    with urllib.request.urlopen(req2, timeout=30) as resp:
        data2 = json.loads(resp.read().decode("utf-8"))
        print("Render node 60:1006:", data2)
        node_url = data2.get("images", {}).get("60:1006")
        if node_url:
            os.makedirs("scratch", exist_ok=True)
            urllib.request.urlretrieve(node_url, "scratch/navbar_node_60_1006.png")
            print("Saved scratch/navbar_node_60_1006.png")
except Exception as e:
    print("Error 2:", e)
