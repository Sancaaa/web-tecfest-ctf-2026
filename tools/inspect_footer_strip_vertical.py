from PIL import Image

im = Image.open('CTFd/themes/tecart/static/img/footer-strip.png')
w, h = im.size
print("Width:", w, "Height:", h)

for y in range(0, h, 10):
    c = im.getpixel((w//2, y))
    # print description
    desc = ""
    if c[3] == 0:
        desc = "Transparent"
    elif c[1] > 120 and c[0] < 100:
        desc = "Green Grass"
    elif c[0] > 150 and c[1] > 100:
        desc = "Yellow/Orange Ground"
    elif c[0] > 80 and c[1] < 60:
        desc = "Brown Fence"
    print(f"y={y:3d}: RGBA={c} -> {desc}")
