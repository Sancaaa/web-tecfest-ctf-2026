from PIL import Image

f_im = Image.open('C:/Users/luffy/.gemini/antigravity/brain/5797d8c4-9b6d-4b1b-bb9a-f2784939c634/figma_navbar_crop.png')
u_im = Image.open('C:/Users/luffy/.gemini/antigravity/brain/5797d8c4-9b6d-4b1b-bb9a-f2784939c634/.user_uploaded/media_1792838618157_7395f97f.png')

print("Figma crop size:", f_im.size)
print("User upload size:", u_im.size)

# In user upload, find exact bounding box of the wood navbar
# Let's inspect x=9, y=2 to x=1011, y=87
u_crop = u_im.crop((9, 2, 1012, 88))
u_crop.save('C:/Users/luffy/.gemini/antigravity/brain/5797d8c4-9b6d-4b1b-bb9a-f2784939c634/user_navbar_crop.png')
print("Saved user_navbar_crop.png with size", u_crop.size)

