from PIL import Image
import os

src_path = "Cyber Security.png"
im = Image.open(src_path)

# Crop any extraneous transparent margins if bbox is smaller
bbox = im.getbbox()
print("Original size:", im.size, "Bbox:", bbox)
if bbox:
    cropped = im.crop(bbox)
else:
    cropped = im

# Make it square by placing on a transparent square canvas if aspect ratio is not 1:1
max_dim = max(cropped.size)
square = Image.new("RGBA", (max_dim, max_dim), (0, 0, 0, 0))
offset_x = (max_dim - cropped.size[0]) // 2
offset_y = (max_dim - cropped.size[1]) // 2
square.paste(cropped, (offset_x, offset_y))

dest_dir = "CTFd/themes/tecart/static/img"
os.makedirs(dest_dir, exist_ok=True)

# 1. Save favicon.png (192x192)
png_192 = square.resize((192, 192), Image.Resampling.LANCZOS)
png_192.save(os.path.join(dest_dir, "favicon.png"), "PNG")
png_192.save(os.path.join(dest_dir, "favicon-192.png"), "PNG")

# 2. Save favicon-32.png
png_32 = square.resize((32, 32), Image.Resampling.LANCZOS)
png_32.save(os.path.join(dest_dir, "favicon-32.png"), "PNG")

# 3. Save favicon.ico with multiple sizes (16, 32, 48)
ico_path = os.path.join(dest_dir, "favicon.ico")
square.save(ico_path, format="ICO", sizes=[(16, 16), (32, 32), (48, 48)])

# Also copy to static root
square.save("CTFd/themes/tecart/static/favicon.ico", format="ICO", sizes=[(16, 16), (32, 32), (48, 48)])

print("Successfully generated all favicons!")
