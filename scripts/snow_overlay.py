"""Self-contained Christmas snowfall for GitHub SVG images (no JavaScript)."""

import random
import re
from xml.etree import ElementTree

START = "<!-- christmas-snow:start -->"
END = "<!-- christmas-snow:end -->"
SNOW_ASSETS = {
    "header-wave.svg", "profile-card.svg", "contrib-bars.svg", "skills.svg",
    "repo-nonotion.svg", "repo-inventory-manager.svg", "repo-chulo.svg",
}


def add_snow(svg):
    """Add or replace a clipped overlay; freeze fully covered at 1,800 seconds."""
    svg = re.sub(re.escape(START) + r".*?" + re.escape(END), "", svg,
                 flags=re.DOTALL)
    root = ElementTree.fromstring(svg)
    left, top, width, height = map(float, root.attrib["viewBox"].split())
    rng = random.Random(1225)
    flakes = []
    for i in range(max(20, int(width / 18))):
        x = rng.uniform(0, width)
        drift = rng.uniform(-18, 18)
        radius = rng.uniform(1, 2.8)
        duration = rng.uniform(8, 17)
        opacity = rng.uniform(.45, .9)
        phase = rng.uniform(0, duration)
        sparkle = ""
        # One in five flakes has a soft halo and a slow, staggered star glint.
        # Nested groups keep the twinkle independent of the falling motion.
        if i % 5 == 0:
            period = 3.2 + (i % 7) * .35
            sparkle = f'''<g class="snow-sparkle" opacity=".12">
<animate attributeName="opacity" values=".12;.12;1;.12;.12" keyTimes="0;.3;.5;.7;1" dur="{period:.2f}s" begin="{-phase:.2f}s" repeatCount="indefinite"/>
<circle r="8" fill="url(#christmas-snow-shine)" style="filter:none"/>
<path d="M 0,-5 L 1.1,-1.1 L 5,0 L 1.1,1.1 L 0,5 L -1.1,1.1 L -5,0 L -1.1,-1.1 Z" fill="#fffbed" style="filter:none">
<animateTransform attributeName="transform" type="scale" values=".55;.55;1.15;.55;.55" keyTimes="0;.3;.5;.7;1" dur="{period:.2f}s" begin="{-phase:.2f}s" repeatCount="indefinite"/>
</path>
</g>'''
        # Negative starts distribute flakes along their paths on first paint.
        flakes.append(f'''<g>
<animateMotion path="M {x:.2f},-6 Q {x+drift:.2f},{height/2:.2f} {x:.2f},{height+6:.2f}" dur="{duration:.2f}s" begin="{-phase:.2f}s" repeatCount="indefinite"/>
<circle cx="0" cy="0" r="{radius:.2f}" fill="#fff" opacity="{opacity:.2f}" style="filter:none"/>
{sparkle}
</g>''')
    # An uneven surface moves upward as one continuous bank, masking landed flakes.
    surface = f"M -24,4 Q {width*.12:.2f},-6 {width*.25:.2f},3 T {width*.5:.2f},2 T {width*.75:.2f},4 T {width+24:.2f},2"
    bank = f"{surface} V {height+32:.2f} H -24 Z"
    overlay = f'''{START}
<defs><clipPath id="christmas-snow-clip"><rect x="{left:g}" y="{top:g}" width="{width:g}" height="{height:g}"/></clipPath>
<radialGradient id="christmas-snow-shine"><stop offset="0" stop-color="#fffbed" stop-opacity=".85"/><stop offset=".35" stop-color="#d9f4ff" stop-opacity=".4"/><stop offset="1" stop-color="#d9f4ff" stop-opacity="0"/></radialGradient></defs>
<style>@media (prefers-reduced-motion:reduce){{.christmas-snow{{display:none}}}}</style>
<g class="christmas-snow" clip-path="url(#christmas-snow-clip)" pointer-events="none" aria-hidden="true">
<g transform="translate({left:g} {top:g})">
{''.join(flakes)}
<g transform="translate(0 {height+12:g})">
<animateTransform attributeName="transform" type="translate" from="0 {height+12:g}" to="0 -12" dur="1800s" calcMode="linear" fill="freeze"/>
<path d="{bank}" fill="#f5faff" style="filter:none"/>
<path d="{surface}" fill="none" stroke="#dcebf5" stroke-width="2" style="filter:none"/>
</g>
</g>
</g>
{END}'''
    return svg.rstrip().removesuffix("</svg>").rstrip() + "\n" + overlay + "\n</svg>"
