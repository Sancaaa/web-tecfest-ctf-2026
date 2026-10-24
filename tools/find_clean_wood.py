from PIL import Image

im = Image.open('C:/Users/luffy/.gemini/antigravity/brain/5797d8c4-9b6d-4b1b-bb9a-f2784939c634/figma_navbar_crop.png')
h = im.height
clean_cols = []
for x in range(0, im.width):
    pixels = [im.getpixel((x, y)) for y in range(h)]
    button_pixels = 0
    for r, g, b, a in pixels:
        if r > 190 and g > 180 and b > 150: # cream/white
            button_pixels += 1
        elif r > 180 and g > 130 and b < 50: # gold/yellow
            button_pixels += 1
        elif r < 20 and g < 20 and b < 20: # deep black borders
            # top/bottom edges have dark borders, so only count if in middle y=20..60
            pass
    # check middle rows y=20..60
    mid_pixels = [im.getpixel((x, y)) for y in range(25, 55)]
    is_pure_wood = True
    for r, g, b, a in mid_pixels:
        # wood is brown: r in [70, 160], g in [35, 95], b in [10, 45]
        if not (60 <= r <= 170 and 25 <= g <= 105 and 5 <= b <= 50):
            is_pure_wood = False
            break
    if is_pure_wood:
        clean_cols.append(x)

print(f"Total clean columns: {len(clean_cols)}")
# find contiguous ranges
ranges = []
if clean_cols:
    start = clean_cols[0]
    prev = start
    for c in clean_cols[1:]:
        if c == prev + 1:
            prev = c
        else:
            ranges.append((start, prev, prev - start + 1))
            start = c
            prev = c
    ranges.append((start, prev, prev - start + 1))
for r in ranges:
    print(f"Range x=[{r[0]}, {r[1]}], width={r[2]}")
