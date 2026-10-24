"""Figma API client to inspect design nodes and download assets.

Usage:
  python tools/figma_client.py inspect --file mK7R7Z0Ip9t0sQgidwWsUn --node 0-1
  python tools/figma_client.py download --file mK7R7Z0Ip9t0sQgidwWsUn --nodes 37-1239 --format png --scale 2 --out CTFd/themes/tecart/static/img
"""

import argparse
import json
import os
import sys
import urllib.request
import urllib.parse

def load_dotenv():
    env_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".env")
    if os.path.exists(env_path):
        with open(env_path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    k, v = line.split("=", 1)
                    k = k.strip()
                    v = v.strip().strip("'\"")
                    if k not in os.environ:
                        os.environ[k] = v

load_dotenv()

API_BASE = "https://api.figma.com/v1"

def get_headers(token: str):
    return {
        "X-Figma-Token": token,
        "User-Agent": "Antigravity-Figma-Client/1.0"
    }

def request_api(endpoint: str, token: str):
    url = f"{API_BASE}/{endpoint}"
    req = urllib.request.Request(url, headers=get_headers(token))
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")
        print(f"[Error {e.code}] {body}", file=sys.stderr)
        return None
    except Exception as e:
        print(f"[Error] {e}", file=sys.stderr)
        return None

def inspect_node(file_key: str, node_id: str, token: str, output_path: str = None):
    api_node_id = node_id.replace("-", ":")
    endpoint = f"files/{file_key}/nodes?ids={urllib.parse.quote(api_node_id)}"
    data = request_api(endpoint, token)
    if not data:
        return None

    if output_path:
        os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
        print(f"[OK] Saved node data to {output_path}")
    else:
        print(json.dumps(data, indent=2))
    return data

def download_assets(file_key: str, node_ids: list, token: str, out_dir: str, img_format: str = "png", scale: float = 2.0):
    os.makedirs(out_dir, exist_ok=True)
    api_node_ids = [nid.replace("-", ":") for nid in node_ids]
    ids_param = ",".join(api_node_ids)
    
    endpoint = f"images/{file_key}?ids={urllib.parse.quote(ids_param)}&format={img_format}&scale={scale}"
    data = request_api(endpoint, token)
    if not data or "images" not in data:
        print("[Error] Failed to get image URLs from Figma", file=sys.stderr)
        return

    images = data["images"]
    for nid, img_url in images.items():
        if not img_url:
            print(f"[Warning] No export URL returned for node {nid}")
            continue
        safe_nid = nid.replace(":", "-")
        filename = f"{safe_nid}.{img_format}"
        target_path = os.path.join(out_dir, filename)
        print(f"Downloading node {nid} -> {target_path} ...")
        
        req = urllib.request.Request(img_url, headers={"User-Agent": "Antigravity-Figma-Client/1.0"})
        with urllib.request.urlopen(req, timeout=30) as r, open(target_path, "wb") as f:
            f.write(r.read())
        print(f"[OK] Successfully saved {target_path}")

def summarize_file(json_path: str):
    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    nodes = data.get("nodes", {})
    for nid, node_info in nodes.items():
        doc = node_info.get("document", {})
        print(f"Node [{nid}] - Name: {doc.get('name')} (Type: {doc.get('type')})")
        children = doc.get("children", [])
        print(f"Total top-level elements: {len(children)}")
        for c in children:
            bbox = c.get("absoluteBoundingBox", {})
            w = bbox.get("width", 0) if bbox else 0
            h = bbox.get("height", 0) if bbox else 0
            print(f"  * [{c.get('id')}] {c.get('name')} | {c.get('type')} ({w}x{h})")

def frame_detail(json_path: str, target_id: str):
    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    
    target_api = target_id.replace("-", ":")
    def search(node):
        if node.get("id") == target_api:
            return node
        for c in node.get("children", []):
            res = search(c)
            if res:
                return res
        return None

    for root_id, root_node in data.get("nodes", {}).items():
        found = search(root_node.get("document", {}))
        if found:
            print(f"=== Frame [{found.get('id')}] {found.get('name')} ({found.get('type')}) ===")
            bbox = found.get("absoluteBoundingBox", {})
            print(f"Size: {bbox.get('width')} x {bbox.get('height')}")
            for i, child in enumerate(found.get("children", [])):
                cbox = child.get("absoluteBoundingBox", {})
                print(f" {i+1}. [{child.get('id')}] {child.get('name')} | {child.get('type')} ({cbox.get('width')}x{cbox.get('height')})")
            return
    print(f"Node {target_id} not found.")

def css_inspect(json_path: str, node_ids: list):
    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    
    def hex_color(c):
        if not c: return "none"
        r = int(c.get("r", 0) * 255)
        g = int(c.get("g", 0) * 255)
        b = int(c.get("b", 0) * 255)
        a = c.get("a", 1.0)
        if a < 0.99: return f"rgba({r},{g},{b},{a:.2f})"
        return f"#{r:02x}{g:02x}{b:02x}"

    def search(node, nid):
        if node.get("id") == nid: return node
        for c in node.get("children", []):
            res = search(c, nid)
            if res: return res
        return None

    for nid in node_ids:
        api_nid = nid.replace("-", ":")
        found = None
        for rk, rv in data.get("nodes", {}).items():
            found = search(rv.get("document", {}), api_nid)
            if found: break
        if not found:
            print(f"[Node {nid} not found]")
            continue
        print(f"\n=== Node {api_nid}: {found.get('name')} ({found.get('type')}) ===")
        bbox = found.get("absoluteBoundingBox") or {}
        print(f" Size: {bbox.get('width')} x {bbox.get('height')}")
        fills = [hex_color(f.get("color")) for f in found.get("fills", []) if f.get("visible", True) and f.get("type") == "SOLID"]
        strokes = [hex_color(s.get("color")) for s in found.get("strokes", []) if s.get("visible", True)]
        sw = found.get("strokeWeight", 0)
        cr = found.get("cornerRadius", 0)
        print(f" Fills: {fills}, Strokes: {strokes} (wt={sw}px), Radius: {cr}px")
        for e in found.get("effects", []):
            if e.get("visible", True):
                ec = hex_color(e.get("color"))
                off = e.get("offset", {})
                print(f" Effect {e.get('type')}: {ec} offset={off} radius={e.get('radius')}")

def main():
    parser = argparse.ArgumentParser(description="Figma API Client")
    subparsers = parser.add_subparsers(dest="command")

    p_inspect = subparsers.add_parser("inspect", help="Inspect node hierarchy and styles")
    p_inspect.add_argument("--file", required=True, help="Figma file key")
    p_inspect.add_argument("--node", required=True, help="Node ID (e.g. 0-1 or 0:1)")
    p_inspect.add_argument("--token", default=os.getenv("FIGMA_PERSONAL_ACCESS_TOKEN", os.getenv("FIGMA_API_KEY", "")), help="Figma Personal Access Token")
    p_inspect.add_argument("--out", help="Output JSON file path")

    p_download = subparsers.add_parser("download", help="Download node renders/assets")
    p_download.add_argument("--file", required=True, help="Figma file key")
    p_download.add_argument("--nodes", required=True, nargs="+", help="Node IDs (e.g. 37-1239)")
    p_download.add_argument("--token", default=os.getenv("FIGMA_PERSONAL_ACCESS_TOKEN", os.getenv("FIGMA_API_KEY", "")), help="Figma Personal Access Token")
    p_download.add_argument("--format", default="png", choices=["png", "svg", "jpg", "pdf"])
    p_download.add_argument("--scale", type=float, default=2.0)
    p_download.add_argument("--out", default="CTFd/themes/tecart/static/img", help="Output directory")

    # Summary
    p_sum = subparsers.add_parser("summary", help="Summarize saved node JSON")
    p_sum.add_argument("file", help="Path to JSON file")

    # Detail
    p_det = subparsers.add_parser("detail", help="Show frame child details")
    p_det.add_argument("file", help="Path to JSON file")
    p_det.add_argument("node", help="Node ID (e.g. 3:3)")

    # CSS
    p_css = subparsers.add_parser("css", help="Show node CSS properties")
    p_css.add_argument("file", help="Path to JSON file")
    p_css.add_argument("nodes", nargs="+", help="Node IDs")

    args = parser.parse_args()
    if not args.command:
        parser.print_help()
        sys.exit(1)

    if args.command == "summary":
        summarize_file(args.file)
        sys.exit(0)
    elif args.command == "detail":
        frame_detail(args.file, args.node)
        sys.exit(0)
    elif args.command == "css":
        css_inspect(args.file, args.nodes)
        sys.exit(0)

    if not args.token:
        print("[Error] Figma token not provided. Pass --token or set FIGMA_PERSONAL_ACCESS_TOKEN env var.", file=sys.stderr)
        print("To generate a token: Figma -> Settings -> Security -> Personal Access Tokens -> Generate new token.", file=sys.stderr)
        sys.exit(1)

    if args.command == "inspect":
        inspect_node(args.file, args.node, args.token, args.out)
    elif args.command == "download":
        download_assets(args.file, args.nodes, args.token, args.out, args.format, args.scale)

if __name__ == "__main__":
    main()
