"""Render the code-defined Finder installation background (development only)."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
SCALE = 2
image = Image.new('RGB', (660*SCALE, 400*SCALE), '#f7f8fa')
draw = ImageDraw.Draw(image)
fonts = Path('/System/Library/Fonts/Supplemental')
def text(value, y, size, color='#20232a', bold=False):
    font = ImageFont.truetype(str(fonts/('Arial Bold.ttf' if bold else 'Arial.ttf')), size*SCALE)
    draw.text((330*SCALE,y*SCALE), value, font=font, fill=color, anchor='mt')
text('Install TangFPGA Flasher', 35, 30, bold=True)
text('Drag the app to the Applications folder', 83, 17, '#545a66')
for x,color in zip([250,290,330,370],['#ff1320','#0085ff','#14c835','#f5c800']):
    draw.rectangle((x*SCALE,117*SCALE,(x+34)*SCALE,121*SCALE),fill=color)
# Native Finder app and Applications icons sit on either side of this arrow.
draw.line([(295*SCALE,218*SCALE),(365*SCALE,218*SCALE)],fill='#d91d32',width=4*SCALE)
draw.line([(350*SCALE,204*SCALE),(365*SCALE,218*SCALE),(350*SCALE,232*SCALE)],fill='#d91d32',width=4*SCALE)
text('After copying, open the app from Applications.', 331, 16, '#545a66')
text('You can then eject this disk image.', 358, 14, '#6c727d')
image.resize((660,400),Image.Resampling.LANCZOS).save(ROOT/'src-tauri/icons/dmg-background.png')
