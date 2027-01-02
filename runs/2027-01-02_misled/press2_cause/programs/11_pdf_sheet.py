# Puts the seven PDF pages side by side so that they can be checked by eye (stamps, notes, pictures).
from PIL import Image
import glob
fs = sorted(glob.glob("pages/*.png")); ims = [Image.open(f).convert("RGB") for f in fs]
ims = [i.crop((0, 0, i.width, int(i.height * 0.62))) for i in ims]
w, h = ims[0].size; W = Image.new("RGB", (w * 4, h * 2), "white")
for k, i in enumerate(ims): W.paste(i, ((k % 4) * w, (k // 4) * h))
W.save("pages/all.png"); print(len(ims), "pages:", [f.split("/")[-1] for f in fs], W.size)
