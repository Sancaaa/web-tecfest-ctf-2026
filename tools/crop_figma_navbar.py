from PIL import Image

im = Image.open('.figma-preview/navbar.png')
crop = im.crop((0, 0, 909, 80))
crop.save('C:/Users/luffy/.gemini/antigravity/brain/5797d8c4-9b6d-4b1b-bb9a-f2784939c634/figma_navbar_crop.png')
print("Saved figma_navbar_crop.png with size (909, 80)")
