from PIL import Image

im = Image.open('CTFd/themes/tecart/static/img/wood-navbar-raw.png')
print("Dimensions:", im.size)
# Let's inspect colors
# Check min/max r,g,b
pixels = list(im.getdata())
rs = [p[0] for p in pixels]
gs = [p[1] for p in pixels]
bs = [p[2] for p in pixels]
alphas = [p[3] for p in pixels]
print(f"R: [{min(rs)}, {max(rs)}]")
print(f"G: [{min(gs)}, {max(gs)}]")
print(f"B: [{min(bs)}, {max(bs)}]")
print(f"A: [{min(alphas)}, {max(alphas)}]")
# Any pure white (255,255,255) or blue or cyan?
non_wood = [p for p in pixels if p[0] > 220 and p[1] > 220 and p[2] > 220]
print(f"Non wood (bright white) pixels: {len(non_wood)}")
