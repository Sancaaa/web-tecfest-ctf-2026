"""Run inside the disposable collector to exercise actual HTTP/TCP -> logs -> UI."""
import concurrent.futures
import http.cookiejar
import json
import re
import socket
import time
import urllib.parse
import urllib.request

BASE = "http://collector:8000"


def login(name):
    client = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
    html = client.open(BASE + "/login").read().decode()
    nonce = re.search(r'name="nonce"[^>]*value="([^"]+)"', html).group(1)
    client.open(BASE + "/login", urllib.parse.urlencode({"name": name, "password": "smoke-test-only", "nonce": nonce}).encode()).read()
    return client


participant = login("smoke-user")
for path in ("/", "/challenges", "/scoreboard", "/teams", "/users"):
    with participant.open(BASE + path) as response:
        html = response.read().decode()
        assert response.status == 200
        assert "/themes/tecart/" in html, "Final theme should render at " + path
nonce = re.search(r"['\"]csrfNonce['\"]\s*:\s*\"([^\"]+)\"", html).group(1)
request = urllib.request.Request(BASE + "/api/v1/challenges/attempt",
    data=json.dumps({"challenge_id": 17, "submission": "TecFest26{monitor-smoke}"}).encode(),
    headers={"Content-Type": "application/json", "CSRF-Token": nonce})
result = json.loads(participant.open(request).read())
assert result["data"]["status"] == "incorrect", "Final validation must reject missing proof"
boundary = "tecart-monitor-smoke-boundary"
parts = []
for name, value in {"challenge_id": "17", "submission": "TecFest26{monitor-smoke}",
                    "ai_source": "https://chatgpt.com/share/smoke", "nonce": nonce}.items():
    parts.append('--%s\r\nContent-Disposition: form-data; name="%s"\r\n\r\n%s\r\n' % (boundary, name, value))
parts.append('--%s\r\nContent-Disposition: form-data; name="solver_file"; filename="solve.py"\r\nContent-Type: text/plain\r\n\r\nprint("smoke")\n\r\n--%s--\r\n' % (boundary, boundary))
request = urllib.request.Request(BASE + "/api/v1/challenges/attempt", data="".join(parts).encode(),
    headers={"Content-Type": "multipart/form-data; boundary=" + boundary, "CSRF-Token": nonce})
result = json.loads(participant.open(request).read())
assert result["data"]["status"] == "correct", "Complete proof should keep the final submission flow working"
participant.open(BASE + "/api/v1/challenges/9").read()


def access(index):
    req = urllib.request.Request("http://proxy:8080/probe-%s?token=MUST_NOT_BE_LOGGED" % index, headers={"X-Forwarded-For": "1.2.3.4"})
    with urllib.request.urlopen(req) as response:
        assert response.status == 200


with concurrent.futures.ThreadPoolExecutor(max_workers=50) as pool:
    list(pool.map(access, range(50)))
with socket.create_connection(("proxy", 31337), timeout=5) as connection:
    greeting = connection.recv(4096)
    assert b"TECART" in greeting
    connection.sendall(b"smoke-tcp\n")
    assert b"smoke-tcp" in connection.recv(4096)

admin = login("smoke-admin")
for path in ("/admin/submissions", "/admin/submissions/correct", "/admin/submissions/incorrect", "/admin/tecart/captures?challenge_id=17", "/admin/tecart/platform"):
    html = admin.open(BASE + path).read().decode()
    for expected in ("smoke-user", "Smoke Team", "TecFest26{monitor-smoke}"):
        assert expected in html, "Missing participant submission in " + path
    if path == "/admin/submissions/correct":
        assert "TecFest26{legacy-demo}" in html
        assert "Tidak tercatat (data lama)" in html
        assert "198.51.100.10" in html
        assert "IP submit" in html
        assert "solve.py" in html
for _ in range(45):
    page = admin.open(BASE + "/admin/tecart/activity").read().decode()
    if "probe-49" in page and "Koneksi TCP" in page:
        break
    time.sleep(1)
else:
    raise AssertionError("HTTP/TCP logs did not reach the CTFd activity page")
assert "MUST_NOT_BE_LOGGED" not in page
assert "Smoke Team" in page, "IP observation should match the participant"
assert "1.2.3.4" not in page, "Client-supplied forwarding headers must not spoof the source"
print("PASS: final theme + strict submission + native Submissions (all/correct/incorrect), including legacy NULL user; 50 concurrent HTTP clients + TCP echo -> shipper -> CTFd panel; IP matched and query stripped")
