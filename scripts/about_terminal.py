"""Rebuild the animated About Me graphics from the accessible README text."""
from html import escape, unescape
from pathlib import Path
import re
import textwrap

ROOT = Path(__file__).resolve().parents[1]
TITLE = r"prayush\~\codes\readme.md"
TYPE_SECONDS = 1.5
READ_SECONDS = 15
SELECT_SECONDS = 1
PAUSE_SECONDS = 1
SELECT_AT = TYPE_SECONDS + READ_SECONDS
DELETE_AT = SELECT_AT + SELECT_SECONDS
CYCLE = DELETE_AT + PAUSE_SECONDS


def pct(seconds):
    return f"{max(0, 100 * seconds / CYCLE - 0.0001):.5f}%"


def render(entries, mobile):
    width = 450 if mobile else 900
    margin = 18 if mobile else 26
    cell = 9.6
    y = 72
    lines = []

    def line(x, text, tone="body"):
        nonlocal y
        lines.append((x, y, text, tone))
        y += 22

    prompt = "prayush@linux:~/codes$ "
    line(margin + len(prompt)*cell, "cat readme.md")
    y += 10
    for label, content in entries:
        x = margin if mobile else 186
        line(margin, label, "label")
        if not mobile:
            y -= 22
        limit = int((width - x - margin - cell) / cell)
        parts = textwrap.wrap(content, limit, break_on_hyphens=False)
        if len(parts) > 1 and len(parts[-1]) < 12:
            parts = textwrap.wrap(content, limit - 9, break_on_hyphens=False)
        for part in parts:
            line(x, part)
        y += 13
    height = y - 5
    total = sum(len(text) for _, _, text, _ in lines)
    written = 0
    css, normal, selected, covers = [], [], [], []
    for i, (x, baseline, text, tone) in enumerate(lines):
        count = len(text)
        length = count * cell
        start = pct(TYPE_SECONDS * written / total)
        written += count
        end = pct(TYPE_SECONDS * written / total)
        top = baseline - 16
        normal.append(f'<text id="l{i}" class="{tone}" x="{x:g}" y="{baseline}" textLength="{length:g}" lengthAdjust="spacingAndGlyphs">{escape(text)}</text>')
        selected.append(f'<rect x="{x:g}" y="{top}" width="{length:g}" height="22"/>')
        # Each moving cover uncovers a single line one character at a time.
        css.append(f"""@keyframes type{i} {{
  0%, {start} {{transform:translateX(0)}}
  {end}, 100% {{transform:translateX({length:g}px)}}
}}
@keyframes mask{i} {{0% {{opacity:1}} {end},100% {{opacity:0}}}}
@keyframes caret{i} {{
  0% {{opacity:0}} {start} {{opacity:1}} {end},100% {{opacity:0}}
}}""")
        covers.append(f'''<g style="animation:type{i} var(--cycle) steps({count},end) infinite">
<rect x="{x:g}" y="{top}" width="{length+11:g}" height="22" fill="#282829" style="animation:mask{i} var(--cycle) step-end infinite"/>
<rect x="{x:g}" y="{top+1}" width="9" height="20" fill="#f4f3ef" style="animation:caret{i} var(--cycle) step-end infinite"/>
</g>''')
    blink = "".join(f"{pct(TYPE_SECONDS + i / 2)} {{opacity:{1-i%2}}}" for i in range(READ_SECONDS * 2))
    last_x = x + length
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">
<title>About Me — {TITLE}</title>
<style>
svg{{--cycle:{CYCLE}s}}
text{{font:16px 'Liberation Mono','DejaVu Sans Mono',monospace;fill:#e5e3e0}}
.label{{fill:#d7a3a4;font-weight:bold}}
.selection,.covers,.cursor{{display:none}}
@media (prefers-reduced-motion:no-preference){{
  .covers{{display:inline}}
  .output{{animation:delete var(--cycle) step-end infinite}}
  .selection{{display:inline;animation:select var(--cycle) step-end infinite}}
  .cursor{{display:inline;animation:read var(--cycle) step-end infinite}}
  .cursor rect{{animation:blink var(--cycle) step-end infinite}}
}}
@keyframes delete{{0%{{opacity:1}} {pct(DELETE_AT)},100%{{opacity:0}}}}
@keyframes select{{0%{{opacity:0}} {pct(SELECT_AT)}{{opacity:1}} {pct(DELETE_AT)},100%{{opacity:0}}}}
@keyframes read{{0%{{opacity:0}} {pct(TYPE_SECONDS)}{{opacity:1}} {pct(SELECT_AT)},100%{{opacity:0}}}}
@media (prefers-reduced-motion:reduce){{.covers *{{animation:none!important}}}}
@keyframes blink{{{blink}}}
{chr(10).join(css)}
</style>
<clipPath id="window"><rect width="{width}" height="{height}" rx="11"/></clipPath>
<g clip-path="url(#window)">
<rect width="{width}" height="{height}" fill="#282829"/>
<rect width="{width}" height="39" fill="#1e1e1f"/>
<text x="{width/2:g}" y="25" text-anchor="middle" style="font:bold 14px monospace">{TITLE}</text>
<g transform="translate({width-78} 19)">
<g fill="#363638"><circle r="10"/><circle cx="28" r="10"/><circle cx="56" r="10"/></g>
<path stroke="#c6c4c1" fill="none" d="M-4 1h8M25 -3h6v6h-6zM53 -3l6 6m0 -6l-6 6"/>
</g>
<text x="{margin}" y="72"><tspan fill="#a8cd80" font-weight="bold">prayush@linux</tspan>:<tspan fill="#a6bdda">~/codes</tspan>$</text>
<g class="output">
<g class="selection" fill="#62546b">{chr(10).join(selected)}</g>
{chr(10).join(normal)}
<g class="covers">{chr(10).join(covers)}</g>
<g class="cursor"><rect x="{last_x:g}" y="{baseline-15}" width="9" height="20" fill="#f4f3ef"/></g>
</g>
</g>
</svg>
'''


if __name__ == "__main__":
    readme = (ROOT / "README.md").read_text()
    alt = re.search(r'src="./assets/about-terminal.svg".*?alt="([^"]+)"', readme).group(1)
    entries = [unescape(row).split(": ", 1) for row in alt.strip().splitlines()]
    for mobile, suffix in [(False, ""), (True, "-mobile")]:
        (ROOT / f"assets/about-terminal{suffix}.svg").write_text(render(entries, mobile))
