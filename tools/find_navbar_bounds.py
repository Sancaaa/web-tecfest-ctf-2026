from PIL import Image

img_path = "C:/Users/luffy/.gemini/antigravity/brain/5797d8c4-9b6d-4b1b-bb9a-f2784939c634/.user_uploaded/media_1792838618157_7395f97f.png"
im = Image.open(img_path)
w, h = im.size

# Find bounds where color is not (104, 104, 104)
# Let's inspect column by column and row by row
min_x, max_x = w, 0
min_y, max_y = h, 0

for x in range(w):
    for y in range(h):
        r, g, b, a = im.getpixel((x, y))
        # Figma grey is around 100-108
        if not (100 <= r <= 108 and 100 <= g <= 108 and 100 <= b <= 108):
            # Also ignore the green tree tops at bottom (y > 88)
            if y < 88:
                if x < min_x: min_x = x
                if x > max_x: max_x = x
                if y < min_y: min_y = y
                if y > max_y: max_y = y

print(f"Navbar bounding box: x=[{min_x}, {max_x}], y=[{min_y}, {max_y}] (width={max_x - min_x + 1}, height={max_y - min_y + 1})")
