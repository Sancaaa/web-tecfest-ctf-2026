path = "CTFd/themes/tecart/templates/components/home.html"
with open(path, "r", encoding="utf-8") as f:
    content = f.read()

start_marker = "{# --------------------------------------------------------------------------\n   INFORMASI — dua kartu"
end_marker = "{# --------------------------------------------------------------------------\n   CARA BERMAIN — empat langkah"

# Handle both \r\n and \n
if start_marker not in content:
    start_marker = start_marker.replace("\n", "\r\n")
if end_marker not in content:
    end_marker = end_marker.replace("\n", "\r\n")

if start_marker in content and end_marker in content:
    part1 = content[:content.find(start_marker)]
    part2 = content[content.find(end_marker):]
    new_content = part1 + part2
    with open(path, "w", encoding="utf-8") as f:
        f.write(new_content)
    print("Successfully removed Informasi section from home.html")
else:
    print("Markers not found:", start_marker in content, end_marker in content)
