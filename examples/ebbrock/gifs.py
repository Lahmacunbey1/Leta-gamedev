"""python3 gifs.py FRAMES_FOLDER OUT_FOLDER   frames to GIF (needs ffmpeg, pillow)"""
import sys, os, glob, math, subprocess, tempfile; from PIL import Image, ImageDraw, ImageFont
F, O = sys.argv[1:3]; FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'; font = lambda s: ImageFont.truetype(FONT, s)
def gif(frames, out, fps, colors=200):
    if not frames: return print(out, 'skipped: no frames')
    with tempfile.TemporaryDirectory() as t:
        for i, m in enumerate(frames): m.save(f'{t}/{i:03d}.png')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(fps), '-i', t + '/%03d.png', '-filter_complex', f'split[a][b];[a]palettegen=max_colors={colors}:stats_mode=full[p];[b][p]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle', '-loop', '0', f'{O}/{out}'], check=True)
    print(out, os.path.getsize(f'{O}/{out}') // 1024, 'KB')
L = lambda n: [Image.open(f) for f in sorted(glob.glob(f'{F}/{n}/*.png'))]
def back(m, k, a=(196, 214, 214), b=(38, 50, 78)):
    c = tuple(int(x + (y - x) * k) for x, y in zip(a, b)); g = Image.new('RGB', m.size, c); g.paste(m, (0, 0), m.convert('RGBA')); return g
isl = L('island'); n = len(isl); e = lambda x: (lambda t: t * t * (3 - 2 * t))(max(0, min(1, x))); dusk = lambda i: e((.5 - .5 * math.cos(math.tau * i / n)) * 1.25 - .2)
frames = [back(m, dusk(i)) for i, m in enumerate(isl)]; gif(frames, 'island-tide.gif', 12.5); gif([m.convert('RGB') for m in L('diver')], 'diver-run.gif', 25); gif([m.convert('RGB') for m in L('lift')], 'crane-lift.gif', 20)
pair = []
for a, b in zip(L('first'), L('finished' if os.path.isdir(F + '/finished') else 'gate')):
    w, h = a.size; c = Image.new('RGB', (w * 2 + 8, h - 40 + 34), (28, 34, 38)); c.paste(a.convert('RGB').crop((0, 0, w, h - 40)), (0, 34)); c.paste(b.convert('RGB').crop((0, 0, w, h - 40)), (w + 8, 34)); d = ImageDraw.Draw(c); d.text((12, 8), 'First working version', font=font(16), fill=(190, 196, 198)); d.text((w + 20, 8), 'After three passes', font=font(16), fill=(255, 198, 107)); pair.append(c)
gif(pair, 'gate-first-vs-finished.gif', 20)
T = 560; N = 'lighthouse hut crane bell boat pans cart gate'.split(); s = Image.new('RGB', (T * 4 + 18, T * 2 + 6), (255, 255, 255))
for i, k in enumerate(N): m = Image.open(f'{F}/sheet/{k}.png').convert('RGB'); ImageDraw.Draw(m).text((24, 516), dict(pans='Salt pans', hut='Stilt hut', bell='Tide bell', gate='Sea gate').get(k, k.capitalize()), font=font(24), fill=(70, 62, 50)); s.paste(m, (i % 4 * (T + 6), i // 4 * (T + 6)))
s.save(f'{O}/props.jpg', quality=88)
