"""Builds the SVG panels used in README.md.

Edit the data below, then run:  python .assets/generate.py
"""
import json
import random
import re
import urllib.request
from pathlib import Path

OUT = Path(__file__).parent

BG = "#0e0d0b"
CARD = "#171511"
LINE = "#2b271e"
TEXT = "#ece8df"
MUTED = "#9a9384"
GOLD = "#f2c14e"

STYLE = """<style>
  .sans { font-family: 'Segoe UI', -apple-system, BlinkMacSystemFont, 'Helvetica Neue', Arial, sans-serif; }
  .mono { font-family: 'JetBrains Mono', 'Cascadia Code', 'SF Mono', Consolas, Menlo, monospace; }
</style>"""

ARROW = '<path d="M{x0} {y1} L{x1} {y0} M{x2} {y0} H{x1} V{y2}" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def svg(w, h, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
            f'viewBox="0 0 {w} {h}" fill="none">\n{STYLE}\n{body}\n</svg>\n')


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def write(name, content):
    (OUT / name).write_text(content, encoding="utf-8")
    print("wrote", name)


# ---------------------------------------------------------------- banner
def banner():
    W, H = 1000, 280
    rnd = random.Random(7)
    xs = [430, 500, 575, 640, 720, 790, 860, 935]
    ys = [30, 85, 140, 195, 250]
    streets, paths, cars, blips = [], [], [], []

    for y in ys:
        streets.append(f"M{xs[0] - 40} {y}H{W}")
    for x in xs:
        streets.append(f"M{x} 0V{H}")
    # a couple of diagonal avenues
    streets.append("M500 280L720 30")
    streets.append("M640 280L860 85")

    # city blocks: faint filled lots between streets
    lots = []
    for i in range(len(xs) - 1):
        for j in range(len(ys) - 1):
            if rnd.random() < 0.45:
                x0, x1 = xs[i] + 8, xs[i + 1] - 8
                y0, y1 = ys[j] + 8, ys[j + 1] - 8
                lots.append(f'<rect x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}" rx="3" '
                            f'fill="{GOLD}" fill-opacity="{rnd.choice([0.03, 0.05, 0.07])}"/>')

    # cars: dots driving along street segments
    for k in range(12):
        if k % 2:
            y = rnd.choice(ys)
            i = rnd.randrange(len(xs) - 2)
            a, b = (xs[i], xs[i + 2]) if rnd.random() < .5 else (xs[i + 2], xs[i])
            d = f"M{a} {y}L{b} {y}"
        else:
            x = rnd.choice(xs)
            j = rnd.randrange(len(ys) - 2)
            a, b = (ys[j], ys[j + 2]) if rnd.random() < .5 else (ys[j + 2], ys[j])
            d = f"M{x} {a}L{x} {b}"
        paths.append(f'<path id="r{k}" d="{d}"/>')
        dur = round(rnd.uniform(2.6, 4.6), 1)
        beg = round(-rnd.uniform(0, dur), 1)
        cars.append(
            f'<circle r="2.6" fill="{GOLD}" filter="url(#soft)">'
            f'<animateMotion dur="{dur}s" begin="{beg}s" repeatCount="indefinite"><mpath href="#r{k}"/></animateMotion>'
            f'<animate attributeName="opacity" values="0;1;1;0" keyTimes="0;.15;.85;1" dur="{dur}s" begin="{beg}s" repeatCount="indefinite"/>'
            f'</circle>')

    # map blips: pulsing rings at a few intersections
    spots = [(790, 140), (575, 195), (860, 30), (640, 85), (935, 250)]
    for n, (x, y) in enumerate(spots):
        dur = 2.4 + n * 0.3
        blips.append(
            f'<circle cx="{x}" cy="{y}" r="4" stroke="{GOLD}" stroke-width="1.4" fill="none">'
            f'<animate attributeName="r" values="4;16" dur="{dur}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values=".8;0" dur="{dur}s" repeatCount="indefinite"/></circle>'
            f'<circle cx="{x}" cy="{y}" r="4" fill="{GOLD}" filter="url(#soft)"/>')

    body = f"""<defs>
  <linearGradient id="fadeGrad" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="#000"/><stop offset="0.38" stop-color="#000"/>
    <stop offset="0.56" stop-color="#fff"/><stop offset="1" stop-color="#fff"/>
  </linearGradient>
  <mask id="fade"><rect width="{W}" height="{H}" fill="url(#fadeGrad)"/></mask>
  <clipPath id="clip"><rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="13"/></clipPath>
  <radialGradient id="glow" cx="0.76" cy="0.5" r="0.55">
    <stop offset="0" stop-color="{GOLD}" stop-opacity="0.10"/><stop offset="1" stop-color="{GOLD}" stop-opacity="0"/>
  </radialGradient>
  <filter id="soft" x="-200%" y="-200%" width="500%" height="500%">
    <feGaussianBlur stdDeviation="2.2" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
  </filter>
  {''.join(paths)}
</defs>
<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="14" fill="{BG}" stroke="{LINE}"/>
<g clip-path="url(#clip)">
  <rect width="{W}" height="{H}" fill="url(#glow)"/>
  <g mask="url(#fade)">
    {''.join(lots)}
    <path d="{''.join(streets)}" stroke="{GOLD}" stroke-opacity="0.18" stroke-width="1"/>
    {''.join(cars)}
    {''.join(blips)}
  </g>
</g>
<text x="56" y="88" class="mono" font-size="14" fill="{GOLD}" letter-spacing="2.5">FIVEM DEVELOPER</text>
<text x="56" y="156" class="sans" font-size="64" font-weight="700" fill="{TEXT}">GLDNRMZ</text>
<text x="56" y="198" class="sans" font-size="20" fill="{MUTED}">Jobs, systems and gameplay scripts</text>
<text x="56" y="226" class="sans" font-size="20" fill="{MUTED}">for QBCore and QBox servers.</text>"""
    write("banner.svg", svg(W, H, body))


# ---------------------------------------------------------------- stats
USER = "GLDNRMZ"
PREFIX = "gldnrmz-"
FALLBACK_COUNT = 13  # used if GitHub can't be reached


def resource_count():
    """Count public, non-fork repos whose name starts with PREFIX."""
    names, page = [], 1
    try:
        while True:
            url = f"https://api.github.com/users/{USER}/repos?type=owner&per_page=100&page={page}"
            req = urllib.request.Request(url, headers={"User-Agent": "profile-readme-generator"})
            with urllib.request.urlopen(req, timeout=15) as r:
                batch = json.load(r)
            if not batch:
                break
            names += [b["name"] for b in batch if not b["fork"] and b["name"].lower().startswith(PREFIX)]
            page += 1
    except Exception as e:
        print(f"could not reach GitHub ({e}); using {FALLBACK_COUNT}")
        return FALLBACK_COUNT
    print(f"{len(names)} public {PREFIX} repos")
    return len(names)


COUNT = resource_count()

STATS = [
    (str(COUNT), "OPEN-SOURCE RESOURCES"),
    ("QBox", "PRIMARY FRAMEWORK"),
    ("ox_lib", "UI AND CALLBACKS"),
    ("2023", "BUILDING SINCE"),
]


def stats():
    W, H = 1000, 120
    col = W / len(STATS)
    parts = [f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="14" fill="{CARD}" stroke="{LINE}"/>']
    for i, (big, small) in enumerate(STATS):
        cx = col * i + col / 2
        parts.append(f'<text x="{cx:g}" y="64" text-anchor="middle" class="sans" font-size="40" font-weight="700" fill="{GOLD}">{esc(big)}</text>')
        parts.append(f'<text x="{cx:g}" y="92" text-anchor="middle" class="mono" font-size="13" fill="{MUTED}" letter-spacing="1.2">{esc(small)}</text>')
        if i:
            parts.append(f'<line x1="{col * i:g}" y1="26" x2="{col * i:g}" y2="94" stroke="{LINE}"/>')
    write("stats.svg", svg(W, H, "\n".join(parts)))
    # keep the README's alt text in step with the panel
    readme = OUT.parent / "README.md"
    text = readme.read_text(encoding="utf-8")
    new = re.sub(r'alt="\d+ open-source resources', f'alt="{COUNT} open-source resources', text)
    if new != text:
        readme.write_text(new, encoding="utf-8")
        print("updated README count")


# ---------------------------------------------------------------- cards
# (file, tag, title, description lines, width)
CARDS = [
    ("card-aidoc.svg", "LUA · QBCORE · QBOX · ESX", "gldnrmz-aidoc",
     ["An NPC ambulance crew drives to downed players and performs CPR when",
      "no EMS are on duty. Server-checked, with hospital transport as a fallback."], 1000),
    ("card-dumpsters.svg", "LUA · OX_INVENTORY", "gldnrmz-dumpsters",
     ["Search dumpsters for tiered loot, sell trash", "to homeless peds and stash items in bins."], 500),
    ("card-housekeeper.svg", "LUA · JOB", "gldnrmz-housekeeper",
     ["House cleaning job with 16 routes, synced", "props, banked wages and loot."], 500),
    ("card-hostage.svg", "LUA · SERVER-VALIDATED", "gldnrmz-hostage",
     ["Take players or NPCs hostage at gunpoint,", "with police alerts."], 500),
    ("card-elevators.svg", "LUA · OX_LIB", "gldnrmz-elevators",
     ["Multi-floor elevators locked by job, grade,", "item or citizen ID, with a floor menu."], 500),
    ("card-buyers.svg", "LUA · ECONOMY", "gldnrmz-buyers",
     ["Configurable buyers and shops: drugs, pawn,", "meat, fish and more, with job and time limits."], 500),
    ("card-clawmachine.svg", "LUA · MINIGAME", "gldnrmz-clawmachine",
     ["Server-validated claw machines with item", "and cash prizes."], 500),
]


def card(name, tag, title, lines, W):
    H = 170
    body = [f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="14" fill="{CARD}" stroke="{LINE}"/>',
            f'<text x="28" y="40" class="mono" font-size="12" fill="{GOLD}" letter-spacing="1.5">{esc(tag)}</text>',
            f'<text x="28" y="80" class="sans" font-size="28" font-weight="700" fill="{TEXT}">{esc(title)}</text>']
    for n, line in enumerate(lines):
        body.append(f'<text x="28" y="{110 + n * 23}" class="sans" font-size="16" fill="{MUTED}">{esc(line)}</text>')
    x1 = W - 28
    body.append(ARROW.format(x0=x1 - 14, x1=x1, x2=x1 - 10, y0=30, y1=44, y2=40, c=GOLD, w=2))
    body.append(f'<rect x="28" y="150" width="28" height="3" rx="1.5" fill="{GOLD}"/>')
    write(name, svg(W, H, "\n".join(body)))


# ---------------------------------------------------------------- buttons
ICONS = {
    "discord": "M20.317 4.3698a19.7913 19.7913 0 00-4.8851-1.5152.0741.0741 0 00-.0785.0371c-.211.3753-.4447.8648-.6083 1.2495-1.8447-.2762-3.68-.2762-5.4868 0-.1636-.3933-.4058-.8742-.6177-1.2495a.077.077 0 00-.0785-.037 19.7363 19.7363 0 00-4.8852 1.515.0699.0699 0 00-.0321.0277C.5334 9.0458-.319 13.5799.0992 18.0578a.0824.0824 0 00.0312.0561c2.0528 1.5076 4.0413 2.4228 5.9929 3.0294a.0777.0777 0 00.0842-.0276c.4616-.6304.8731-1.2952 1.226-1.9942a.076.076 0 00-.0416-.1057c-.6528-.2476-1.2743-.5495-1.8722-.8923a.077.077 0 01-.0076-.1277c.1258-.0943.2517-.1923.3718-.2914a.0743.0743 0 01.0776-.0105c3.9278 1.7933 8.18 1.7933 12.0614 0a.0739.0739 0 01.0785.0095c.1202.099.246.1981.3728.2924a.077.077 0 01-.0066.1276 12.2986 12.2986 0 01-1.873.8914.0766.0766 0 00-.0407.1067c.3604.698.7719 1.3628 1.225 1.9932a.076.076 0 00.0842.0286c1.961-.6067 3.9495-1.5219 6.0023-3.0294a.077.077 0 00.0313-.0552c.5004-5.177-.8382-9.6739-3.5485-13.6604a.061.061 0 00-.0312-.0286zM8.02 15.3312c-1.1825 0-2.1569-1.0857-2.1569-2.419 0-1.3332.9555-2.4189 2.157-2.4189 1.2108 0 2.1757 1.0952 2.1568 2.419 0 1.3332-.9555 2.4189-2.1569 2.4189zm7.9748 0c-1.1825 0-2.1569-1.0857-2.1569-2.419 0-1.3332.9554-2.4189 2.1569-2.4189 1.2108 0 2.1757 1.0952 2.1568 2.419 0 1.3332-.946 2.4189-2.1568 2.4189Z",
    # simple outline glyphs, drawn on a 24x24 box
    "globe": "M12 3a9 9 0 1 0 0 18a9 9 0 1 0 0-18zM3 12h18M12 3c2.5 2.5 3.8 5.5 3.8 9s-1.3 6.5-3.8 9M12 3c-2.5 2.5-3.8 5.5-3.8 9s1.3 6.5 3.8 9",
    "chart": "M3 20h18M6 16v-5M11 16V7M16 16v-8M21 16V4",
    "forum": "M4 5h16v10H9l-5 4z",
    "coffee": "M4 8h13v6a5 5 0 0 1-5 5H9a5 5 0 0 1-5-5zM17 10h2a2 2 0 0 1 0 4h-2M8 3v2M12 3v2",
}

BUTTONS = [
    ("btn-discord.svg", "discord", "Discord", True),
    ("btn-website.svg", "globe", "Website", False),
    ("btn-5metrics.svg", "chart", "5Metrics", False),
    ("btn-cfx.svg", "forum", "Cfx.re forum", False),
    ("btn-coffee.svg", "coffee", "Buy me a coffee", False),
]


def button(name, icon, label, filled):
    W = int(56 + len(label) * 9.2 + 52)
    H = 52
    if filled:
        glyph = f'<path d="{ICONS[icon]}" fill="{GOLD}"/>'
    else:
        glyph = f'<path d="{ICONS[icon]}" stroke="{GOLD}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>'
    x1 = W - 21
    body = "\n".join([
        f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="10" fill="{CARD}" stroke="{LINE}"/>',
        f'<g transform="translate(20 14)">{glyph}</g>',
        f'<text x="56" y="31.5" class="mono" font-size="15" fill="{TEXT}">{esc(label)}</text>',
        ARROW.format(x0=x1 - 9, x1=x1, x2=x1 - 6, y0=23, y1=32, y2=29, c=MUTED, w=1.6),
    ])
    write(name, svg(W, H, body))


if __name__ == "__main__":
    banner()
    stats()
    for c in CARDS:
        card(*c)
    for b in BUTTONS:
        button(*b)
