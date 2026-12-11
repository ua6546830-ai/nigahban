import sys, glob, os
from PIL import Image
name = sys.argv[1]; cols = int(sys.argv[2]) if len(sys.argv) > 2 else 7
fs = glob.glob(f'out/probe-{name}/*.png')
fs.sort(key=lambda p: float(os.path.basename(p)[1:-4].replace('_', '.')))
tw, th = 268, 476
rows = (len(fs) + cols - 1) // cols
sh = Image.new('RGB', (cols * tw, rows * th), (28, 28, 30))
for i, f in enumerate(fs):
    sh.paste(Image.open(f).convert('RGB').resize((tw - 6, th - 6)), ((i % cols) * tw + 3, (i // cols) * th + 3))
out = f'out/sheet-{name}.png'; sh.save(out); print(out, sh.size, len(fs), 'frames')
