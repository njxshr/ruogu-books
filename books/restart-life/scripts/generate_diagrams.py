from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import math

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / 'assets'
TMP = ROOT / 'tmp'
ASSETS.mkdir(exist_ok=True)
TMP.mkdir(exist_ok=True)

COLORS = {
    'primary': '#17324D',
    'secondary': '#2F6F73',
    'accent': '#D99A3D',
    'ink': '#1F2937',
    'muted': '#667085',
    'paper': '#F7F3EA',
    'white': '#FFFDF8',
}

font_candidates = [
    '/System/Library/Fonts/PingFang.ttc',
    '/System/Library/Fonts/STHeiti Light.ttc',
    '/Library/Fonts/Arial Unicode.ttf',
]
font_path = next((p for p in font_candidates if Path(p).exists()), None)
if not font_path:
    raise RuntimeError('No CJK font found')

def font(size):
    return ImageFont.truetype(font_path, size=size)

def centered_text(draw, box, text, text_font, fill, spacing=8):
    x0, y0, x1, y1 = box
    bounds = draw.multiline_textbbox((0, 0), text, font=text_font, spacing=spacing, align='center')
    width = bounds[2] - bounds[0]
    height = bounds[3] - bounds[1]
    draw.multiline_text(((x0+x1-width)/2, (y0+y1-height)/2-bounds[1]), text,
                        font=text_font, fill=fill, spacing=spacing, align='center')

def arrow(draw, start, end, color, width=6, head=18, shorten=135):
    sx, sy = start
    ex, ey = end
    dx, dy = ex-sx, ey-sy
    length = math.hypot(dx, dy)
    ux, uy = dx/length, dy/length
    x0, y0 = sx+ux*shorten, sy+uy*shorten
    x1, y1 = ex-ux*shorten, ey-uy*shorten
    draw.line((x0, y0, x1, y1), fill=color, width=width)
    angle = math.atan2(y1-y0, x1-x0)
    left = (x1-head*math.cos(angle)+head*0.65*math.sin(angle),
            y1-head*math.sin(angle)-head*0.65*math.cos(angle))
    right = (x1-head*math.cos(angle)-head*0.65*math.sin(angle),
             y1-head*math.sin(angle)+head*0.65*math.cos(angle))
    draw.polygon([(x1, y1), left, right], fill=color)

def cycle_diagram(filename, title, labels, center_text, note):
    image = Image.new('RGB', (1600, 1100), COLORS['paper'])
    draw = ImageDraw.Draw(image)
    centered_text(draw, (100, 45, 1500, 140), title, font(56), COLORS['primary'])
    center = (800, 580)
    rx, ry = 540, 340
    nodes = []
    for i, label in enumerate(labels):
        angle = -math.pi/2 + i*2*math.pi/len(labels)
        nodes.append((center[0]+rx*math.cos(angle), center[1]+ry*math.sin(angle), label))
    for i in range(len(nodes)):
        start = nodes[i][:2]
        end = nodes[(i+1) % len(nodes)][:2]
        arrow(draw, start, end, COLORS['accent'], shorten=125 if len(nodes) > 5 else 145)
    node_w, node_h = (280, 112) if len(nodes) > 5 else (300, 124)
    for x, y, label in nodes:
        box = (x-node_w/2, y-node_h/2, x+node_w/2, y+node_h/2)
        draw.rounded_rectangle(box, radius=24, fill=COLORS['white'], outline=COLORS['secondary'], width=4)
        centered_text(draw, box, label, font(32), COLORS['ink'])
    center_box = (570, 475, 1030, 685)
    draw.ellipse(center_box, fill=COLORS['primary'])
    centered_text(draw, center_box, center_text, font(38), COLORS['white'])
    centered_text(draw, (120, 1010, 1480, 1070), note, font(28), COLORS['muted'])
    image.save(ASSETS / filename, optimize=True)

cycle_diagram(
    'identity-loop.png',
    '身份认同的八个环节',
    ['1  目标', '2  感知现实', '3  注意与学习', '4  行动与反馈',
     '5  重复与自动化', '6  自我解释', '7  捍卫一致性', '8  塑造新目标'],
    '循环既可限制\n也可支持成长',
    '在第 6 与第 7 环节之间留出观察的缝隙，把人格判决改写为可练习的模式。'
)

cycle_diagram(
    'feedback-loop.png',
    '控制论式反馈回路',
    ['1  确定目标', '2  采取行动', '3  感知现状', '4  比较差异', '5  调整下一步'],
    '反馈不是审判\n而是下一步信息',
    '方向上保持稳定，方法上根据证据灵活调整。'
)

cover = Image.open(ASSETS / 'cover-background.png').convert('RGB')
cover.thumbnail((1000, 1400))
cover.save(TMP / 'cover-preview.jpg', quality=86, optimize=True)
print('Created diagrams and cover preview.')
print(TMP / 'cover-preview.jpg')
