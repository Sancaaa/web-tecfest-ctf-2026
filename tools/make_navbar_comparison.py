from PIL import Image

ref_im = Image.open('C:/Users/luffy/.gemini/antigravity/brain/5797d8c4-9b6d-4b1b-bb9a-f2784939c634/user_navbar_crop.png')
# ref_im is 1003 x 86

# Let's crop rendered navbar to 1003 x 80 around container
rend_im = Image.open('C:/Users/luffy/.gemini/antigravity/brain/5797d8c4-9b6d-4b1b-bb9a-f2784939c634/navbar_scoreboard_crop.png')
# Center 1003 width
offset_x = (rend_im.width - 1003) // 2
rend_crop = rend_im.crop((offset_x, 0, offset_x + 1003, 80))

# Create a combined comparison image
comb = Image.new('RGB', (1003, ref_im.height + rend_crop.height + 20), (30, 30, 30))
comb.paste(ref_im, (0, 0))
comb.paste(rend_crop, (0, ref_im.height + 20))
comb.save('C:/Users/luffy/.gemini/antigravity/brain/5797d8c4-9b6d-4b1b-bb9a-f2784939c634/navbar_comparison.png')
print("Saved navbar_comparison.png!")
