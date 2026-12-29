"""Run python3 scripts/footer.py with Pillow to rebuild the README footer."""
from itertools import groupby
from pathlib import Path
from math import sin
from random import Random

from PIL import Image, ImageFilter, ImageOps

ASSETS = Path(__file__).resolve().parents[1] / "assets"
COLS, ROWS = 336, 91
WIDTH, HEIGHT = COLS * 6, ROWS * 9
RAMP = "   ..,:;~-+=!*ox%#@"
# Position and scale of the petals in a 650px-wide preview.
PETALS = [(54, 109, 8), (122, 47, 5), (172, 162, 7), (85, 218, 4),
          (204, 68, 4), (425, 58, 6), (554, 91, 9), (600, 182, 5),
          (618, 34, 4), (563, 221, 7), (143, 193, 3), (483, 87, 3)]

STYLE = """
<style>
  svg {color:#cccbc7}
  .scenery {color:#b5b6b8;opacity:.68}
  .scenery {--sky:currentColor;--gold:currentColor;--rose:currentColor}
  text {fill:currentColor;font:bold 10px 'Liberation Mono','DejaVu Sans Mono',monospace;white-space:pre}
  .petal text {stroke:currentColor;stroke-width:.8}
  .wave {fill:#a2a8ad}
  .sky {fill:var(--sky,#b6c5cd)}
  .gold {fill:var(--gold,#d2c6b7)}
  .rose {fill:var(--rose,#c6acad)}
  .flight {color:#d5bcb7}
  @media (prefers-color-scheme:light) {
    svg {color:#353239}
    .scenery {color:#45474a}
    .wave {fill:#53575a}
    .sky {fill:var(--sky,#475560)}
    .gold {fill:var(--gold,#635549)}
    .rose {fill:var(--rose,#644e58)}
    .flight {color:#826063}
  }
  @media (prefers-reduced-motion:no-preference) {
    .wave {animation:swell var(--speed) ease-in-out var(--delay) infinite alternate}
    .flight {animation:east var(--duration) linear var(--phase) infinite}
    .drift {animation:breeze var(--speed) ease-in-out var(--delay) infinite alternate}
    .petal {animation:turn 3.6s ease-in-out var(--delay) infinite alternate}
  }
  @keyframes swell {
    from {transform:translateX(-7px);opacity:.78}
    to {transform:translateX(7px);opacity:1}
  }
  @keyframes east {
    from {transform:translateX(var(--start))}
    to {transform:translateX(var(--end))}
  }
  @keyframes breeze {
    0% {transform:translateY(-32px)}
    33% {transform:translateY(14px)}
    64% {transform:translateY(-14px)}
    100% {transform:translateY(53px)}
  }
  @keyframes turn {
    from {transform:rotate(-44deg) scaleX(.55)}
    to {transform:rotate(62deg) scaleX(1)}
  }
</style>"""


def landscape(lines):
    rows = ROWS - 10
    with Image.open(ASSETS / "Untitled design (1).png") as source:
        rgb = source.convert("RGB").resize((COLS, rows), Image.Resampling.LANCZOS)
    gray = ImageOps.grayscale(rgb)
    soft = gray.filter(ImageFilter.GaussianBlur(2))
    sky_x = round(222 * COLS / 650)
    for row in range(rows):
        line = []
        colors = []
        # Extend a strip of clear sky across the left cloud. Stop above
        # the skirt and blend into the original lower sky.
        y = row * 650 * 9 / WIDTH
        for col in range(COLS):
            point = col, row
            r, g, b = rgb.getpixel(point)
            if b-r > 22 and g-r > 10:
                colors.append("sky")
            elif r-b > 19:
                colors.append("gold")
            elif min(r, b)-g > 12:
                colors.append("rose")
            else:
                colors.append("")
            value = gray.getpixel(point)
            # Subdue the blue sky and bring out the hair and dress folds.
            tone = value + 1.6 * (value - soft.getpixel(point)) - max(0, b-r) * .34
            if col < sky_x and y < 205 and (y < 187 or col * 650 / COLS < 196):
                blend = min(1, (205 - y) / 18, (sky_x - col) / 5)
                source = (sky_x + col % 3, row)
                sky = gray.getpixel(source)
                red, _, blue = rgb.getpixel(source)
                tone = (1 - blend) * tone + blend * (sky - (blue-red) * .34)
                colors[-1] = "sky"
            line.append(RAMP[round(max(0, min(1, (tone-20)/229)) * (len(RAMP)-1))])
        lines.append(''.join(line))
        spans = []
        for color, indices in groupby(range(COLS), key=colors.__getitem__):
            chars = ''.join(line[i] for i in indices)
            spans.append(f'<tspan class="{color}">{chars}</tspan>' if color and chars.strip() else chars)
        yield f'<text y="{9*(row+1)}">{"".join(spans)}</text>'



def reflection(lines):
    rows = len(lines)
    # Extend the frame with a shallow, broken reflection of the lower edge.
    rng = Random(23)
    for i in range(10):
        reflected = lines[-1-2*i]
        shift = round(8*sin(i*2.6))
        ripple = ''.join(rng.choice("~=+*") if char in "ox%#@" else rng.choice(" .-")
                         for char in reflected[shift:]+reflected[:shift])
        opacity = .85 - i*.075
        yield (f'<g opacity="{opacity:.2f}"><text class="wave" y="{9*(rows+i+1)}" '
               f'style="--speed:{2.4+i*.11:.2f}s;--delay:-{i*.78:.2f}s">{ripple}</text></g>')


# Trace the foreground in 650px preview coordinates. The mask also hides
# leaves in the spaces between glyphs, including the dark jacket and skirt.
FOREGROUND = f"""
<defs>

    <g id="figure" transform="scale({WIDTH/650} {(ROWS-10)*9/236})" fill="currentColor"
       stroke="currentColor" stroke-width="3" stroke-linejoin="round">
      <path d="M293 0H449L451 31 433 38 402 28 370 22 337 16 301 4
               288 25 290 31 275 50 262 75 270 68 289 79 304 74
               296 63 299 57 294 48 300 44 292 38
               Q296 10 325 14 Q355 15 353 48 L365 52 363 64
               355 61 361 75 374 78 377 95 387 108
               Q427 80 423 118 Q458 83 505 99 L487 122
               Q561 102 532 171 L550 170 Q557 176 544 201 L532 236
               H204 Q193 204 235 188 Q239 170 270 166 L275 156
               271 124 265 121 275 105 260 103 259 97 236 84
               Q242 64 261 47 Q255 37 268 21 L274 23 267 40
               276 19 284 10 288 10Z"/>
      <path d="M334 115L340 109 344 114 359 114 369 124 361 131
               362 118 353 115 334 130 327 142 313 136 331 134Z"
            fill="var(--gap)" stroke="none"/>
    </g>
  <mask id="behind">
    <rect width="100%" height="100%" fill="white"/>
    <use href="#figure" style="color:black;--gap:white"/>
  </mask>
  <mask id="front">
    <use href="#figure" style="color:white;--gap:black"/>
  </mask>
</defs>"""


def petals():
    rng = Random(19)
    for x, y, size in PETALS:
        # Keep the horizontal loop outside the rotation so it always travels right.
        offset = x * WIDTH / 650
        duration = 17 + size
        start = -50 - offset
        phase = duration * start / (WIDTH + 100)
        yield f'<g transform="translate({offset:.1f} {y*WIDTH/650:.1f})">'
        yield (f'<g class="flight" style="--start:{start:.1f}px;--end:{WIDTH+50-offset:.1f}px;'
               f'--duration:{duration}s;--phase:{phase:.3f}s">')
        yield f'<g transform="rotate({rng.randrange(-65, 65)})">'
        yield f'<g class="drift" style="--speed:{rng.uniform(5, 10):.2f}s;--delay:-{rng.uniform(0, 12):.2f}s">'
        yield f'<g transform="scale({size/6:.2f})"><g class="petal">'
        for i, line in enumerate([".o", "/%#", "(#@%", "Y%/", "v"]):
            yield f'<text x="{-3*len(line)}" y="{9*i-14}">{line}</text>'
        yield '</g></g></g></g></g></g>'


def build():
    lines = []
    art = "\n".join([
        FOREGROUND, '<defs><g id="scene">', *landscape(lines), '</g></defs>',
        '<g mask="url(#behind)"><use class="scenery" href="#scene"/>',
        *petals(), '</g>', '<use href="#scene" mask="url(#front)"/>',
        *reflection(lines)
    ])
    static = STYLE.split("  @media (prefers-reduced")[0] + "</style>"
    for suffix, style in [("", STYLE), ("-static", static)]:
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="900" '
               f'height="{900*HEIGHT/WIDTH:.2f}" viewBox="0 0 {WIDTH} {HEIGHT}">\n'
               f'<title>Leaves drifting behind Violet and her parasol in ASCII</title>\n{style}\n{art}\n</svg>\n')
        (ASSETS / f"signature{suffix}.svg").write_text(svg)


if __name__ == "__main__":
    build()
