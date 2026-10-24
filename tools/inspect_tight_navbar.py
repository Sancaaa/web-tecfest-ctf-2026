from PIL import Image

im = Image.open('C:/Users/luffy/.gemini/antigravity/brain/5797d8c4-9b6d-4b1b-bb9a-f2784939c634/navbar_scoreboard_tight.png')
w, h = im.size

# Let's inspect:
# 1. Is the logo button cream? (#f7ebd2 -> ~247, 235, 210)
# 2. Is Scoreboard active with dark amber background and gold text?
# 3. Are the theme/sound buttons visible?
# 4. Is the profile chip visible?

# Scan middle row y=40
colors = [im.getpixel((x, 40)) for x in range(0, w, 10)]
print("Sample colors along y=40:")
for i, c in enumerate(colors):
    x = i * 10
    # check if interesting
    if c[0] > 200 and c[1] > 200:
        print(f" x={x}: Cream/White {c}")
    elif c[0] > 180 and c[1] > 140 and c[2] < 50:
        print(f" x={x}: Gold {c}")
    elif c[0] < 50 and c[1] < 30:
        print(f" x={x}: Dark groove/border {c}")
