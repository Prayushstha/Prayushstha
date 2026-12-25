"""Generate the profile, contribution chart and project cards for README.md."""
import argparse, os, json, base64, textwrap, urllib.request
from xml.sax.saxutils import escape
from pathlib import Path
from snow_overlay import SNOW_ASSETS, add_snow

USER = os.environ.get("GH_USER", "Prayushstha")
TOKEN = os.environ.get("GH_TOKEN")
REPOS = ["NoNotion", "Inventory-Manager", "Hey-Listen-Offline"]
# Active work is independent of the featured repository cards and GitHub API.
CURRENTLY_BUILDING = [
    {
        "name": "NoNotion",
        "description": "A desktop productivity and habit-tracking application.",
        "tech": ["React", "TypeScript", "Electron", "SQLite"],
        "status": "In Development",
        "repository": "https://github.com/Prayushstha/NoNotion",
    },
    {
        "name": "Collaborative 2D Game",
        "description": "A story-driven 2D game being developed with a team.",
        "tech": ["Godot", "GDScript"],
        "status": "In Development",
        "repository": None,
    },
]

def gql(query, variables):
    if not TOKEN:
        raise RuntimeError("Set GH_TOKEN to refresh GitHub profile graphics.")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": variables}).encode(),
        headers={"Authorization": f"bearer {TOKEN}", "Content-Type": "application/json",
                 "User-Agent": "prayushstha-readme"})
    with urllib.request.urlopen(req) as r:
        return json.load(r)["data"]

USER_Q = """query($login:String!){user(login:$login){
  name login followers{totalCount}
  repositories(ownerAffiliations:OWNER){totalCount}
  contributionsCollection{contributionCalendar{totalContributions
    weeks{contributionDays{date contributionCount}}}}}}"""

def repos_q():
    parts = "".join(
        f'r{i}:repository(owner:$login,name:"{n}"){{name description stargazerCount forkCount primaryLanguage{{name color}}}}'
        for i, n in enumerate(REPOS))
    return f"query($login:String!){{{parts}}}"

FONT = "font-family:'Segoe UI',Helvetica,Arial,sans-serif;"


PROFILE_STYLE = """
<style>
text{fill:#27262a;font-family:Arial,sans-serif}
.meta{fill:#554e4d;font:13px monospace;letter-spacing:1px}
@media (prefers-reduced-motion: no-preference) {
  image {animation: interference 5s steps(1,end) infinite}
}
@keyframes interference {
  0%, 96%, 99%, 100% {filter:none}
  93%, 97% {filter:url(#static1)}
  94%, 98% {filter:url(#static2)}
  95% {filter:url(#static3)}
}
</style>
<defs>
  <linearGradient id="fade"><stop stop-color="black"/><stop offset=".28" stop-color="white"/></linearGradient>
  <mask id="edge" maskContentUnits="objectBoundingBox"><rect width="1" height="1" fill="url(#fade)"/></mask>
  <pattern id="scan" width="1" height="4" patternUnits="userSpaceOnUse">
    <rect width="1" height="1" fill="#211e25" opacity=".095"/>
  </pattern>
  <filter id="grain"><feTurbulence type="fractalNoise" baseFrequency=".74" numOctaves="2"/><feColorMatrix type="saturate" values="0"/></filter>
</defs>
"""


def static_filter(seed, strength):
    # Shift horizontal strips, then blend monochrome noise into the ink only.
    return f"""<filter id="static{seed}" color-interpolation-filters="sRGB">
  <feTurbulence type="fractalNoise" baseFrequency="0 .12" seed="{seed}"/>
  <feColorMatrix values="1 0 0 0 0  0 0 0 0 .5  0 0 0 0 0  0 0 0 0 1" result="strips"/>
  <feDisplacementMap in="SourceGraphic" in2="strips" scale="{strength}"
                     xChannelSelector="R" yChannelSelector="G" result="shifted"/>
  <feTurbulence type="fractalNoise" baseFrequency=".43 .72" seed="{seed}"/>
  <feColorMatrix values="4 0 0 0 -1.5  4 0 0 0 -1.5  4 0 0 0 -1.5  0 0 0 0 .32"/>
  <feComposite in2="shifted" operator="atop"/>
</filter>"""


def profile_card(u, total, mobile=False):
    portrait = base64.b64encode(Path("assets/portrait.webp").read_bytes()).decode()
    filters = "".join(static_filter(i, scale * (.65 if mobile else 1))
                      for i, scale in enumerate((10, 18, 7), 1))
    name = escape(u["name"] or u["login"])
    bio = "CS student · Frontend web developer"
    stats = [(44, "REPOS", u["repositories"]["totalCount"]),
             (157, "FOLLOWERS", u["followers"]["totalCount"]),
             (305, "CONTRIBUTIONS / YR", total)]
    details = "".join(f'<text x="{x}" y="246" font-size="28">{value}</text>'
                      f'<text class="meta" x="{x}" y="269">{label}</text>'
                      for x, label, value in stats)
    if mobile:
        lines = textwrap.wrap(bio, 46)
        summary = "".join(f'<text x="22" y="{221+i*21}" font-size="16">{escape(line)}</text>'
                          for i, line in enumerate(lines))
        return f"""<svg xmlns="http://www.w3.org/2000/svg" width="450" height="354" viewBox="0 0 450 354">
{PROFILE_STYLE}
<defs>{filters}</defs>
<clipPath id="frame"><rect width="450" height="354" rx="12"/></clipPath>
<g clip-path="url(#frame)">
<rect width="450" height="354" fill="#cccbc7"/>
<rect width="100%" height="100%" filter="url(#grain)" opacity=".14"/>
<image href="data:image/webp;base64,{portrait}" x="230" y="-1" width="221" height="197"/>
<rect x="230" y="-1" width="221" height="197" mask="url(#edge)" fill="url(#scan)"/>
</g>
<text class="meta" x="22" y="46" style="font-size:16px">@{escape(u['login'])}</text>
<g style="font:52px Georgia,'Times New Roman',serif;letter-spacing:-2px">
<text x="20" y="109" style="font:inherit">{name.split(" ",1)[0]}</text>
<text x="20" y="160" style="font:inherit">{name.partition(" ")[2]}</text>
</g>
{summary}
<path stroke="#aba6a3" d="M22 266H428"/>
<g transform="translate(-14 82) scale(.88 .95)">{details}</g>
</svg>"""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 314" width="900" height="314">
{PROFILE_STYLE}
<defs>{filters}</defs>
<clipPath id="frame"><rect width="900" height="314" rx="12"/></clipPath>
<g clip-path="url(#frame)">
<rect width="900" height="314" fill="#cccbc7"/>
<rect width="100%" height="100%" filter="url(#grain)" opacity=".14"/>
<image href="data:image/webp;base64,{portrait}" x="504" y="-1" width="398" height="355"/>
<rect x="504" y="-1" width="398" height="355" mask="url(#edge)" fill="url(#scan)"/>
</g>
<path fill="#94696a" d="M54 32l3 10 10 3-10 3-3 10-3-10-10-3 10-3z"/>
<text x="78" y="50" class="meta" style="font-size:16px">@{escape(u['login'])}</text>
<text x="41" y="125" style="font:60px Georgia,'Times New Roman',serif;letter-spacing:-2px">{name}</text>
<text x="44" y="161" font-size="16">{escape(bio)}</text>
<path stroke="#aba6a3" d="M44 196H492"/>
{details}
</svg>"""


DEFS = """
<style>
svg{color:#bdb9bf}
text{font-family:Arial,sans-serif;fill:#e9e6e2}
.muted{fill:#b8b4b4;font-family:monospace}
.bar{fill:url(#silver)}
.top{stop-color:#e0ddda}.base{stop-color:#88848e}
.peak{fill:#d99fa3}
.rule{stroke:#898589;stroke-opacity:.30}
@media(prefers-color-scheme:light){
 svg{color:#59555c}
 text{fill:#29282c}
 .muted{fill:#605b60}
 .top{stop-color:#454248}.base{stop-color:#8c8990}
 .peak{fill:#99585d}
}
</style>
"""


def contrib_bars(cal, mobile=False):
    weeks = cal["weeks"]
    counts = [sum(d["contributionCount"] for d in w["contributionDays"]) for w in weeks]
    peak = max(counts)
    width = 450 if mobile else 900
    slot = (width - 24) / len(weeks)
    bars, labels = [], []
    months = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
    prev, last_label = None, -6
    for i, (count, week) in enumerate(zip(counts, weeks)):
        x = 2 + i * slot
        h = max(3, count / (peak or 1) * 90)
        tone = "peak" if count and count == peak else "bar"
        opacity = .45 + .55 * count / peak if count else .25
        bars.append(f'<rect class="{tone}" x="{x:.1f}" y="{141-h:.1f}" width="{slot*.66:.1f}" '
                    f'height="{h:.1f}" rx="2" opacity="{opacity:.2f}"><title>{count} contributions</title></rect>')
        month = int(week["contributionDays"][0]["date"][5:7])
        if month != prev and (i == 0 or i > 1) and (not mobile or i == 0 or i - last_label >= 6):
            last_label = i
            labels.append(f'<text class="muted" x="{x:.1f}" y="165" font-size="14">{months[month-1]}</text>')
            prev = month
    offset = 28 if mobile else 0
    height = 175 + offset
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">
{DEFS}
<linearGradient id="silver" x2="0" y2="1"><stop class="top"/><stop class="base" offset="1"/></linearGradient>
<text x="0" y="20" font-size="16">Weekly commits, PRs, issues &amp; reviews over the last year</text>
<text class="muted" x="{0 if mobile else 898}" y="{20+offset}" text-anchor="{"start" if mobile else "end"}" font-size="15">{cal['totalContributions']} TOTAL · PEAK WEEK {peak}</text>
<g transform="translate(0 {offset})">
<path class="rule" stroke-dasharray="3 5" d="M0 51H900M0 96H900"/>
{''.join(bars)}
{''.join(labels)}</g>
</svg>"""


# Keep the README's project summaries independent of repository description edits.
PROJECTS = [
    ("NoNotion", ["Track habits and productivity", "on your desktop."], "M16 10v6H2V2h9M6 8l3 3 8-9"),
    ("Inventory Manager", ["Manage shop inventory", "from your desktop."], "M1 5l8-4 8 4v9l-8 4-8-4zM1 5l8 4 8-4M9 9v9"),
    ("Hey! Listen Offline", ["Play local MP3 files offline", "on your device."], "M1 7v4M5 3v12M9 0v18M13 4v10M17 6v6"),
]


def repo_card(r, idx, mobile=False):
    name, lines, icon = PROJECTS[idx]
    lang = escape((r.get("primaryLanguage") or {}).get("name", ""))
    if mobile:
        title = textwrap.wrap(name, 12)
        summary = textwrap.wrap(" ".join(lines), 15)
        def rows(parts, y, size, weight):
            return "".join(f'<text x="10" y="{y+i*17}" font-size="{size}" font-weight="{weight}">{escape(part)}</text>'
                           for i, part in enumerate(parts))
        return f"""<svg xmlns="http://www.w3.org/2000/svg" width="132" height="184" viewBox="0 0 132 184">
{DEFS}
<rect class="rule" x=".5" y=".5" width="131" height="183" rx="8" fill="#91898b" fill-opacity=".065"/>
<path transform="translate(10 9) scale(.85)" stroke="currentColor" fill="none" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" d="{icon}"/>
{rows(title, 44, 15, 600)}
{rows(summary, 82, 14, 400)}
<text class="muted" x="10" y="153" font-size="13">{lang}</text>
<text class="muted" x="10" y="173" font-size="13">★ {r['stargazerCount']}  ⑂ {r['forkCount']}</text>
</svg>"""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="250" height="130" viewBox="0 0 250 130">
{DEFS}
<rect class="rule" x=".5" y=".5" width="249" height="129" rx="10" fill="#91898b" fill-opacity=".065"/>
<path transform="translate(13 14)" stroke="currentColor" fill="none" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" d="{icon}"/>
<text x="39" y="30" font-size="18" font-weight="600">{escape(name)}</text>
<path class="rule" fill="none" stroke-width="2" d="M223 29l12-12m-11 0h11v11"/>
<text x="13" y="59" font-size="16">{escape(lines[0])}</text>
<text x="13" y="79" font-size="16">{escape(lines[1])}</text>
<text class="muted" x="13" y="111" font-size="14">{lang}</text>
<text class="muted" x="237" y="111" text-anchor="end" font-size="14">★ {r['stargazerCount']}  ⑂ {r['forkCount']}</text>
</svg>"""


def currently_building_svg(stacked=False):
    # A separate mobile source avoids shrinking desktop text on small screens.
    width, padding, gap = (480 if stacked else 900), 6, 12
    card_width = width - padding * 2 if stacked else (width - padding * 2 - gap) / 2
    card_height = 178 if stacked else 146
    rows = len(CURRENTLY_BUILDING) if stacked else 1
    height = padding * 2 + rows * card_height + (rows - 1) * gap
    cards = []
    for i, project in enumerate(CURRENTLY_BUILDING):
        left = padding if stacked else padding + i * (card_width + gap)
        top = padding + i * (card_height + gap) if stacked else padding
        x = left + 18
        description = textwrap.wrap(project["description"], 44) if stacked else [project["description"]]
        description_size = 18 if stacked else 13
        description_svg = "".join(
            f'<text class="secondary" x="{x}" y="{top+60+j*24}" font-size="{description_size}">{escape(line)}</text>'
            for j, line in enumerate(description)
        )
        chip_y = top + (104 if stacked else 79)
        chip_x = x
        chips = []
        for tech in project["tech"]:
            chip_width = len(tech) * (9.4 if stacked else 7.2) + 18
            chip_height, chip_baseline, chip_font = (28, 20, 16) if stacked else (24, 16, 12)
            chips.append(f'''<rect class="border" x="{chip_x}" y="{chip_y}" width="{chip_width}" height="{chip_height}" rx="6" fill="none"/>
<text class="primary" x="{chip_x+9}" y="{chip_y+chip_baseline}" font-size="{chip_font}">{escape(tech)}</text>''')
            chip_x += chip_width + 7
        status_y = top + card_height - 20
        cards.append(f'''<g>
<rect class="border" x="{left}" y="{top}" width="{card_width}" height="{card_height}" rx="12" fill="none"/>
<text class="name" x="{x}" y="{top+30}" font-size="22" font-weight="600">{escape(project['name'])}</text>
{description_svg}
{''.join(chips)}
<circle class="status-dot" cx="{x+3}" cy="{status_y-4}" r="3"/>
<text class="secondary" x="{x+14}" y="{status_y}" font-size="{16 if stacked else 12}">{escape(project['status'])}</text>
</g>''')
    title = escape("Currently Building: " + " and ".join(p["name"] for p in CURRENTLY_BUILDING))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="building-title">
<title id="building-title">{title}</title>
<style>
  svg{{--accent:#E3B341;--highlight:#F2CC60;--primary:#E6EDF3;--secondary:#9DA7B3;--border:#30363D}}
  text{{{FONT}}}
  .name{{fill:var(--accent)}}
  .primary{{fill:var(--primary)}}
  .secondary{{fill:var(--secondary)}}
  .border{{stroke:var(--border);stroke-width:1}}
  .status-dot{{fill:var(--highlight);opacity:.65}}
  @media (prefers-color-scheme:light){{
    svg{{--accent:#9A6700;--highlight:#BF8700;--primary:#24292F;--secondary:#57606A;--border:#D0D7DE}}
  }}
</style>
{''.join(cards)}
</svg>'''


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--currently-building-only", action="store_true",
                        help="Generate only the active projects graphic; no GitHub token required.")
    parser.add_argument("--snow-only", action="store_true",
                        help="Apply Christmas snow to existing README SVGs without calling GitHub.")
    args = parser.parse_args()
    if args.snow_only:
        for name in sorted(SNOW_ASSETS):
            path = Path("assets") / name
            path.write_text(add_snow(path.read_text(encoding="utf-8")), encoding="utf-8")
        print("Applied 30-minute Christmas snowfall to README SVGs")
        return
    os.makedirs("assets", exist_ok=True)
    def w(p, s):
        Path(p).write_text(s, encoding="utf-8")
    w("assets/currently-building.svg", currently_building_svg())
    w("assets/currently-building-mobile.svg", currently_building_svg(stacked=True))
    if args.currently_building_only:
        print("Generated desktop and mobile Currently Building graphics")
        return
    u = gql(USER_Q, {"login": USER})["user"]
    cal = u["contributionsCollection"]["contributionCalendar"]
    rd = gql(repos_q(), {"login": USER})
    w("assets/profile-card.svg", profile_card(u, cal["totalContributions"]))
    w("assets/profile-card-mobile.svg", profile_card(u, cal["totalContributions"], mobile=True))
    w("assets/contrib-bars.svg", contrib_bars(cal))
    w("assets/contrib-bars-mobile.svg", contrib_bars(cal, mobile=True))
    for i, n in enumerate(REPOS):
        r = rd.get(f"r{i}") or {"name": n, "description": None, "stargazerCount": 0, "forkCount": 0}
        w(f"assets/repo-{n.lower()}.svg", repo_card(r, i))
        w(f"assets/repo-{n.lower()}-mobile.svg", repo_card(r, i, mobile=True))
    print("done")


if __name__ == "__main__":
    main()
