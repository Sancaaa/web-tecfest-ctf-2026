from PIL import Image
import os

src_path = "Cyber Security.png"
im = Image.open(src_path)

# Crop to non-transparent bounding box
bbox = im.getbbox()
if bbox:
    cropped = im.crop(bbox)
else:
    cropped = im

# Make square with minimal padding
max_dim = max(cropped.size)
square = Image.new("RGBA", (max_dim, max_dim), (0, 0, 0, 0))
offset_x = (max_dim - cropped.size[0]) // 2
offset_y = (max_dim - cropped.size[1]) // 2
square.paste(cropped, (offset_x, offset_y))

dest_dir = "CTFd/themes/tecart/static/img"
os.makedirs(dest_dir, exist_ok=True)

# Generate high-res 128x128 for crisp display on retina and 1x
logo_cybersec = square.resize((128, 128), Image.Resampling.LANCZOS)
logo_cybersec.save(os.path.join(dest_dir, "logo-cybersec.png"), "PNG")

print("Generated logo-cybersec.png (128x128) successfully!")
