from PIL import Image

for name in ['navbar.png', 'render-navbar.png']:
    p = f".figma-preview/{name}"
    im = Image.open(p)
    print(f"{p}: size={im.size}")
    # inspect top-left and middle colors
    print(" (0,0):", im.getpixel((0,0)))
    print(" (100,20):", im.getpixel((100,20)))
    print(" (w//2, h//2):", im.getpixel((im.size[0]//2, im.size[1]//2)))

