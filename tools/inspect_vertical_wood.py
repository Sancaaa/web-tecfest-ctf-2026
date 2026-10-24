from PIL import Image

im = Image.open('C:/Users/luffy/.gemini/antigravity/brain/5797d8c4-9b6d-4b1b-bb9a-f2784939c634/figma_navbar_crop.png')

print("Column 635 colors from y=0 to 79:")
for y in range(0, im.height):
    r, g, b, a = im.getpixel((635, y))
    print(f"y={y:2d}: ({r:3d}, {g:3d}, {b:3d}) #{r:02x}{g:02x}{b:02x}")
