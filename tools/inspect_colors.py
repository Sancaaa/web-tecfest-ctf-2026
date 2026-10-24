from PIL import Image

f_im = Image.open('C:/Users/luffy/.gemini/antigravity/brain/5797d8c4-9b6d-4b1b-bb9a-f2784939c634/figma_navbar_crop.png')
u_crop = Image.open('C:/Users/luffy/.gemini/antigravity/brain/5797d8c4-9b6d-4b1b-bb9a-f2784939c634/user_navbar_crop.png')

print("Figma top edge color:", [f_im.getpixel((x, 0)) for x in [10, 50, 100, 200]])
print("Figma y=5 color:", [f_im.getpixel((x, 5)) for x in [10, 50, 100, 200]])
print("Figma y=15 color:", [f_im.getpixel((x, 15)) for x in [10, 50, 100, 200]])

print("User top edge color:", [u_crop.getpixel((x, 0)) for x in [10, 50, 100, 200]])
print("User y=5 color:", [u_crop.getpixel((x, 5)) for x in [10, 50, 100, 200]])
print("User y=15 color:", [u_crop.getpixel((x, 15)) for x in [10, 50, 100, 200]])
