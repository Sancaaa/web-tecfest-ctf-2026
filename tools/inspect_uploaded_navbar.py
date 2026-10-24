from PIL import Image

img_path = "C:/Users/luffy/.gemini/antigravity/brain/5797d8c4-9b6d-4b1b-bb9a-f2784939c634/.user_uploaded/media_1792838618157_7395f97f.png"
im = Image.open(img_path)
w, h = im.size
print(f"Image dimensions: {w}x{h}")

# Check top and bottom rows to see where the wood texture starts and ends
# e.g. does it have transparent/green background at top or bottom?
for y in [0, 5, 10, 20, 50, 80, 90, 95, 100]:
    colors = [im.getpixel((x, y)) for x in range(0, w, 100)]
    print(f"y={y}: sample pixels={colors[:3]}")

