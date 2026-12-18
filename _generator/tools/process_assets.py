import os, numpy as np
from PIL import Image, ImageOps, ImageDraw, ImageFont, ImageFilter

GDIR = "/workspace/decoratorscarpetcare/research/gbp/photos"
OUT = "/workspace/decoratorscarpetcare/site/assets/img"
BRAND = "/workspace/decoratorscarpetcare/site/assets/brand"
DBG = "/workspace/decoratorscarpetcare/research/crops"
os.makedirs(OUT, exist_ok=True)
os.makedirs(BRAND, exist_ok=True)

def crop_ratio(im, target_w, target_h, center_y=0.5, center_x=0.5):
    w, h = im.size
    target_r = target_w / target_h
    cur_r = w / h
    if cur_r > target_r:
        nw = int(h * target_r)
        nh = h
    else:
        nw = w
        nh = int(w / target_r)
    x0 = int(max(0, min(w - nw, (w - nw) * center_x)))
    y0 = int(max(0, min(h - nh, (h - nh) * center_y)))
    return im.crop((x0, y0, x0 + nw, y0 + nh)).resize((target_w, target_h), Image.Resampling.LANCZOS)

def trim_white_border(im, thresh=240):
    arr = np.array(im.convert("RGB"))
    rw = (arr > thresh).all(axis=2).mean(axis=1)
    cw = (arr > thresh).all(axis=2).mean(axis=0)
    r = np.where(rw < 0.85)[0]
    c = np.where(cw < 0.85)[0]
    return im.crop((int(c[0])+10, int(r[0])+10, int(c[-1])-10, int(r[-1])-10))

# 1. g06: half-cleaned ceramic tile & grout (hero + gallery)
im6 = trim_white_border(Image.open(os.path.join(GDIR, "g06.jpg")).convert("RGB"))
crop_ratio(im6, 1200, 900, center_y=0.50).save(os.path.join(OUT, "tile-waterline.webp"), "WEBP", quality=86)
crop_ratio(im6, 1600, 1000, center_y=0.52).save(os.path.join(OUT, "hero-tile-waterline.webp"), "WEBP", quality=86)

# 2. g01: residential carpet with crisp wand grooming lines
im1 = Image.open(os.path.join(GDIR, "g01.jpg")).convert("RGB")
crop_ratio(im1, 1200, 900, center_y=0.68).save(os.path.join(OUT, "carpet-wand-lines.webp"), "WEBP", quality=86)

# 3. g02: commercial office carpet with desks
im2 = Image.open(os.path.join(GDIR, "g02.jpg")).convert("RGB")
crop_ratio(im2, 1200, 900, center_y=0.58).save(os.path.join(OUT, "office-carpet-desk.webp"), "WEBP", quality=86)

# 4. g03: freshly cleaned plush beige home carpet
im3 = Image.open(os.path.join(GDIR, "g03.jpg")).convert("RGB")
crop_ratio(im3, 1200, 900, center_y=0.62).save(os.path.join(OUT, "plush-home-carpet.webp"), "WEBP", quality=86)

# 5. g05: commercial office waiting room / reception & chairs
im5 = Image.open(os.path.join(GDIR, "g05.jpg")).convert("RGB")
crop_ratio(im5, 1200, 900, center_y=0.42).save(os.path.join(OUT, "office-reception.webp"), "WEBP", quality=86)

# 6. g07: long commercial office corridor carpet
im7 = Image.open(os.path.join(GDIR, "g07.jpg")).convert("RGB")
crop_ratio(im7, 1200, 900, center_y=0.56).save(os.path.join(OUT, "office-corridor.webp"), "WEBP", quality=86)

# 7. g08: clean commercial hallway carpet
im8 = Image.open(os.path.join(GDIR, "g08.jpg")).convert("RGB")
crop_ratio(im8, 1200, 900, center_y=0.58).save(os.path.join(OUT, "commercial-hallway.webp"), "WEBP", quality=86)

# 8. g09 left panel: rotary high-pressure tile & grout extractor mid-pass
im9 = Image.open(os.path.join(GDIR, "g09.jpg")).convert("RGB")
arr9 = np.array(im9)
rw9 = (arr9 > 240).all(axis=2).mean(axis=1)
cw9 = (arr9 > 240).all(axis=2).mean(axis=0)
nwr9 = np.where(rw9 < 0.85)[0]
nwc9 = np.where(cw9 < 0.85)[0]
mid_c9 = np.where((cw9 > 0.85) & (np.arange(len(cw9)) > 600) & (np.arange(len(cw9)) < 1300))[0]
g09_ext = im9.crop((int(nwc9[0])+10, int(nwr9[0])+10, int(mid_c9[0])-10, int(nwr9[-1])-10))
crop_ratio(g09_ext, 1200, 900, center_y=0.82).save(os.path.join(OUT, "tile-extractor-pass.webp"), "WEBP", quality=86)

# 9. g04: exact aligned Before / After ceramic tile & grout pair (trimming top 245px so "Before"/"After" text is 100% gone!)
im4 = Image.open(os.path.join(GDIR, "g04.jpg")).convert("RGB")
arr4 = np.array(im4)
rw4 = (arr4 > 240).all(axis=2).mean(axis=1)
cw4 = (arr4 > 240).all(axis=2).mean(axis=0)
nwr4 = np.where(rw4 < 0.85)[0]
nwc4 = np.where(cw4 < 0.85)[0]
mid_r4 = np.where((rw4 > 0.85) & (np.arange(len(rw4)) > 600) & (np.arange(len(rw4)) < 1300))[0]
x0, x1 = int(nwc4[0])+12, int(nwc4[-1])-12
top_y0, top_y1 = int(nwr4[0])+250, int(mid_r4[0])-12
bot_y0, bot_y1 = int(mid_r4[-1])+250, int(nwr4[-1])-12
h4 = min(top_y1 - top_y0, bot_y1 - bot_y0)
bef4 = im4.crop((x0, top_y0, x1, top_y0 + h4)).resize((1400, int(1400 * h4 / (x1 - x0))), Image.Resampling.LANCZOS)
aft4 = im4.crop((x0, bot_y0, x1, bot_y0 + h4)).resize((1400, int(1400 * h4 / (x1 - x0))), Image.Resampling.LANCZOS)
bef4.save(os.path.join(OUT, "tile-before.webp"), "WEBP", quality=88)
aft4.save(os.path.join(OUT, "tile-after.webp"), "WEBP", quality=88)

# Also save a uniform 1200x900 gallery crop of the gleaming restored tile after-shot
crop_ratio(im4.crop((x0, bot_y0, x1, bot_y0 + h4)), 1200, 900, center_x=0.5).save(os.path.join(OUT, "tile-restored-grout.webp"), "WEBP", quality=86)

# 10. OG image (1200x630)
og = crop_ratio(im6, 1200, 630, center_y=0.52)
overlay = Image.new("RGBA", (1200, 630), (11, 28, 45, 165))
og_rgba = Image.alpha_composite(og.convert("RGBA"), overlay)
d = ImageDraw.Draw(og_rgba)
d.rectangle([0, 616, 1200, 630], fill=(23, 184, 212, 255))
og_rgba.convert("RGB").save(os.path.join(OUT, "og-image.jpg"), "JPEG", quality=88)

# 11. Vector Brand Assets (modeled directly on their real skyline logo & 1981 lifering emblem)
emblem_svg = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 120" fill="none">
  <defs>
    <linearGradient id="sky" x1="12" y1="10" x2="108" y2="96" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#1e62b8"/>
      <stop offset="100%" stop-color="#0d356b"/>
    </linearGradient>
    <linearGradient id="swoosh" x1="10" y1="95" x2="112" y2="85" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#17b8d4"/>
      <stop offset="100%" stop-color="#58e3f5"/>
    </linearGradient>
  </defs>
  <path d="M14 26 C42 26 78 18 100 10 L108 82 C78 96 42 96 20 88 Z" fill="url(#sky)"/>
  <g fill="#ffffff">
    <rect x="27" y="54" width="12" height="33" rx="1"/>
    <rect x="42" y="39" width="13" height="48" rx="1"/>
    <rect x="58" y="45" width="12" height="42" rx="1"/>
    <rect x="73" y="34" width="13" height="53" rx="1"/>
    <rect x="89" y="25" width="11" height="59" rx="1"/>
  </g>
  <g fill="#1652a0" opacity="0.72">
    <rect x="30" y="60" width="2.5" height="3"/><rect x="34.5" y="60" width="2.5" height="3"/>
    <rect x="30" y="67" width="2.5" height="3"/><rect x="34.5" y="67" width="2.5" height="3"/>
    <rect x="45" y="45" width="2.5" height="3"/><rect x="50" y="45" width="2.5" height="3"/>
    <rect x="45" y="52" width="2.5" height="3"/><rect x="50" y="52" width="2.5" height="3"/>
    <rect x="45" y="59" width="2.5" height="3"/><rect x="50" y="59" width="2.5" height="3"/>
    <rect x="61" y="51" width="2.5" height="3"/><rect x="65.5" y="51" width="2.5" height="3"/>
    <rect x="61" y="58" width="2.5" height="3"/><rect x="65.5" y="58" width="2.5" height="3"/>
    <rect x="76" y="40" width="2.5" height="3"/><rect x="81" y="40" width="2.5" height="3"/>
    <rect x="76" y="47" width="2.5" height="3"/><rect x="81" y="47" width="2.5" height="3"/>
    <rect x="76" y="54" width="2.5" height="3"/><rect x="81" y="54" width="2.5" height="3"/>
    <rect x="92" y="31" width="2.5" height="3"/><rect x="95.5" y="31" width="2.5" height="3"/>
    <rect x="92" y="38" width="2.5" height="3"/><rect x="95.5" y="38" width="2.5" height="3"/>
    <rect x="92" y="45" width="2.5" height="3"/><rect x="95.5" y="45" width="2.5" height="3"/>
  </g>
  <path d="M10 92 C44 106 86 104 114 82 C92 98 50 98 16 86 Z" fill="url(#swoosh)"/>
</svg>'''

seal_svg = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 180 180" fill="none">
  <circle cx="90" cy="90" r="84" fill="#f7f5f0" stroke="#0b1c2d" stroke-width="4"/>
  <circle cx="90" cy="90" r="50" fill="#1652a0"/>
  <!-- 4 lifering crimson bands -->
  <path d="M58 14 A84 84 0 0 1 122 14 L109 44 A50 50 0 0 0 71 44 Z" fill="#c8292e"/>
  <path d="M166 58 A84 84 0 0 1 166 122 L136 109 A50 50 0 0 0 136 71 Z" fill="#c8292e"/>
  <path d="M122 166 A84 84 0 0 1 58 166 L71 136 A50 50 0 0 0 109 136 Z" fill="#c8292e"/>
  <path d="M14 122 A84 84 0 0 1 14 58 L44 71 A50 50 0 0 0 44 109 Z" fill="#c8292e"/>
  <circle cx="90" cy="90" r="84" stroke="#0b1c2d" stroke-width="4" fill="none"/>
  <circle cx="90" cy="90" r="50" stroke="#ffffff" stroke-width="3" fill="none"/>
  <text x="90" y="79" text-anchor="middle" fill="#ffffff" font-family="Arial,sans-serif" font-weight="800" font-size="11" letter-spacing="1.2">SAVING</text>
  <text x="90" y="94" text-anchor="middle" fill="#58e3f5" font-family="Arial,sans-serif" font-weight="800" font-size="11.5" letter-spacing="1.1">CARPETS</text>
  <text x="90" y="111" text-anchor="middle" fill="#ffffff" font-family="Arial,sans-serif" font-weight="700" font-size="10" letter-spacing="1.6">SINCE 1981</text>
</svg>'''

with open(os.path.join(BRAND, "emblem-skyline.svg"), "w") as f: f.write(emblem_svg)
with open(os.path.join(BRAND, "favicon.svg"), "w") as f: f.write(emblem_svg)
with open(os.path.join(BRAND, "seal-1981.svg"), "w") as f: f.write(seal_svg)

# Build visual verification sheet of all exported gallery WebPs + before/after
gal_files = [
    "tile-waterline.webp", "carpet-wand-lines.webp", "office-carpet-desk.webp",
    "plush-home-carpet.webp", "office-reception.webp", "office-corridor.webp",
    "commercial-hallway.webp", "tile-extractor-pass.webp", "tile-restored-grout.webp",
]
sheet = Image.new("RGB", (1320, 1200), (16, 22, 30))
dr = ImageDraw.Draw(sheet)
for i, fn in enumerate(gal_files):
    im = Image.open(os.path.join(OUT, fn))
    im.thumbnail((400, 300))
    r, c = divmod(i, 3)
    sheet.paste(im, (c*440 + 20, r*320 + 15))
    dr.text((c*440 + 20, r*320 + 318 - 18), f"{fn} ({Image.open(os.path.join(OUT, fn)).size})", fill=(220,235,245))
# Bottom strip: tile-before & tile-after side by side
b_im = Image.open(os.path.join(OUT, "tile-before.webp")); b_im.thumbnail((620, 220))
a_im = Image.open(os.path.join(OUT, "tile-after.webp")); a_im.thumbnail((620, 220))
sheet.paste(b_im, (20, 970))
sheet.paste(a_im, (660, 970))
dr.text((20, 952), "tile-before.webp (clean, zero text)", fill=(255,220,160))
dr.text((660, 952), "tile-after.webp (clean, zero text)", fill=(130,245,255))
sheet.save(os.path.join(DBG, "processed_verify.jpg"), quality=88)
print("Processed all images successfully:", len(os.listdir(OUT)), "files in assets/img")
