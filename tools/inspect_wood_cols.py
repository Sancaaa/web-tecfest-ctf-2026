from PIL import Image

im = Image.open('C:/Users/luffy/.gemini/antigravity/brain/5797d8c4-9b6d-4b1b-bb9a-f2784939c634/figma_navbar_crop.png')
w, h = im.size
print("Width:", w, "Height:", h)

# Let's inspect where elements are located:
# Left logo: x=0 to ~150
# Menu links: x=~150 to ~650
# Utility icons + profile: x=~650 to ~909
# Between menu and utility icons: e.g. x=600 to 660 or right of profile (x=880 to 909)
# Let's check columns that are just wood texture
for x in [600, 610, 620, 630, 640, 650, 890, 900]:
    colors = [im.getpixel((x, y)) for y in range(0, h, 8)]
    print(f"x={x}:", colors[:5])

