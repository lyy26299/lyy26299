#!/usr/bin/env python3
"""Generate the SVG artwork the profile README shows.

    python3 build.py

Standard library only. Edit the texts and lists below, run it again and commit
what changes in assets/. The SVGs are shown through <img>, so they can load
nothing from outside: fonts are the viewer's own, taken from the stacks below,
and all motion is CSS or SMIL inside each file.
"""

from __future__ import annotations

import random
from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).parent / "assets"

SANS = "'Helvetica Neue',Helvetica,'Arial Nova',Arial,'Liberation Sans',sans-serif"
SERIF = (
    "Didot,'Bodoni 72','Bodoni MT','Playfair Display','Sitka Banner',"
    "'Sitka Display',Georgia,'Noto Serif','DejaVu Serif',serif"
)
MONO = (
    "ui-monospace,'SF Mono','Cascadia Code','JetBrains Mono',Menlo,Consolas,"
    "'DejaVu Sans Mono',monospace"
)
FONTS = (
    f".sans{{font-family:{SANS};font-weight:700}}"
    f".serif{{font-family:{SERIF};font-style:italic}}"
    f".mono{{font-family:{MONO}}}"
)

# Coolest to hottest is top to bottom of a flame, so gradients run upward.
EMBER = ("#ffe29a", "#ffb347", "#ff6a1a", "#e0263a")

# Everything but the hero comes in one file per GitHub theme, picked in the
# README with <picture>. heat is the ember gradient at a contrast the paper
# of that theme can carry.
THEMES = {
    "light": {"ink": "#191512", "accent": "#e2460b", "paper": "#f7f2ea", "heat": ("#f08a12", "#e2460b", "#b3122e")},
    "dark": {"ink": "#f3ece2", "accent": "#ff8a3d", "paper": "#15110e", "heat": ("#ffd27a", "#ff8a3d", "#f0432e")},
}

NAME = "LYY26299"
FIELD = "AGENTS · VISION · LLM INFRA"
TAGLINE = ("EXPLORING PERCEPTION, INTERACTION", "AND THE SYSTEMS BEHIND AI")
MOTTO_BOLD = ("EXPLORE.", "BUILD.")
MOTTO_ITALIC = "contribute back."

# The upstream project, in its own words.
ROUTER = {
    "org": "vLLM",
    "name": "Semantic Router",
    "repo": "vllm-project/semantic-router",
    "says": ("an open, programmable decision layer", "for models and compute"),
    "facts": "GO · 6.5K+ STARS",
}
PULLS = [
    {"number": 4505, "title": "MCP client lifecycle", "stamp": "MERGED", "when": "2026-10-12", "tags": "GO · MCP · CONCURRENCY"},
    {"number": 4478, "title": "Chinese documentation locale", "stamp": "MERGED", "when": "2026-12-02", "tags": "DOCS · I18N"},
]

# name, role and tags stay Latin, because CJK in an SVG falls back to a
# different font on every system; the Chinese description sits under each card
# in the README as ordinary text.
WORK = [
    {"slug": "vision-agent", "kind": "VISION & INTERACTION", "name": "Vision Agent", "role": "a real-time AI fitness coach", "tags": "YOLO 11 · GEMINI · VOICE FEEDBACK"},
    {"slug": "motion-relay", "kind": "REALTIME MOTION", "name": "Motion Relay", "role": "realtime motion, spoken back", "tags": "PYTHON · VISION-AGENTS · QWEN REALTIME"},
    {"slug": "txt-epub", "kind": "EVERYDAY TOOLS", "name": "TXT → EPUB", "role": "novels, cut into chapters for Kindle", "tags": "PYTHON · EPUB"},
]
# Motion Relay's own benchmark (its README, 2026-10-26): milliseconds from the
# request to each moment of one turn, averaged over 10 runs.
LATENCY = (("FIRST TEXT", 374), ("FIRST AUDIO", 726), ("END TO END", 991))
LATENCY_NOTE = ("AVG OF 10 RUNS", "2026-10-26")

# The marquee. An even number of entries, so that filled and outlined words
# still alternate where the loop joins.
STACK = ["GO", "PYTHON", "JAVASCRIPT", "YOLO", "GEMINI", "MCP", "LLM ROUTING", "COMPUTER VISION"]
# The width one pass is set to, whatever font the viewer has, so that the loop
# joins without a jump. After changing STACK, set this to 0, measure the text
# in a browser (getComputedTextLength) and put the number back.
STACK_LENGTH = 2329

CARE_MOTTO = ("Explore ideas. Build projects.", "Contribute back.")

REDUCED_MOTION = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
# SMIL cannot be told to stop, so a file that uses it draws a second, still
# copy of what moves and swaps the two.
STILL = ".still{display:none}@media (prefers-reduced-motion:reduce){*{animation:none!important}.live{display:none}.still{display:inline}}"

# One squat: stand, go down, hold, come up. Every part that follows the body
# shares this clock.
SQUAT_CLOCK = 'dur="3.4s" repeatCount="indefinite" calcMode="spline" keyTimes="0;.14;.48;.64;1" keySplines="0 0 1 1;.45 0 .55 1;0 0 1 1;.45 0 .55 1"'


def swing(attribute: str, up: object, down: object) -> str:
    return f'<animate attributeName="{attribute}" values="{up};{up};{down};{down};{up}" {SQUAT_CLOCK}/>'


def steps(times: str, values: str, seconds: float = 3.4) -> str:
    """Show or hide in jumps: opacity over one cycle."""
    return f'<animate attributeName="opacity" calcMode="discrete" keyTimes="{times}" values="{values}" dur="{seconds}s" repeatCount="indefinite"/>'


def write(name: str, svg: str) -> str:
    OUT.mkdir(exist_ok=True)
    (OUT / name).write_text(svg.strip() + "\n", encoding="utf-8", newline="\n")
    return name


def stops(colors: tuple[str, ...]) -> str:
    last = len(colors) - 1
    return "".join(f'<stop offset="{i / last:.2f}" stop-color="{color}"/>' for i, color in enumerate(colors))


def arrow(x: int, y: int, theme: dict) -> str:
    return (
        f'<g transform="translate({x} {y})" fill="none"><circle r="21" stroke="{theme["ink"]}" stroke-opacity=".28"/>'
        f'<path d="M-6 6 6-6M-3-6H6V3" stroke="{theme["accent"]}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></g>'
    )


def panel(height: int, theme: dict) -> str:
    return (
        f'<rect x=".5" y=".5" width="1199" height="{height - 1}" rx="22" fill="{theme["paper"]}" '
        f'stroke="{theme["ink"]}" stroke-opacity=".12"/>'
    )


# --- the hero ---------------------------------------------------------------

# The 17 keypoints a pose model reports, seen from the front, standing and at
# the bottom of a squat.
STAND = {
    "nose": (980, 196), "eye_l": (971, 188), "eye_r": (989, 188), "ear_l": (960, 194), "ear_r": (1000, 194),
    "shoulder_l": (940, 250), "shoulder_r": (1020, 250), "elbow_l": (926, 318), "elbow_r": (1034, 318),
    "wrist_l": (920, 382), "wrist_r": (1040, 382), "hip_l": (955, 392), "hip_r": (1005, 392),
    "knee_l": (950, 492), "knee_r": (1010, 492), "ankle_l": (948, 590), "ankle_r": (1012, 590),
}
SQUAT = {
    "nose": (980, 284), "eye_l": (971, 276), "eye_r": (989, 276), "ear_l": (960, 282), "ear_r": (1000, 282),
    "shoulder_l": (938, 336), "shoulder_r": (1022, 336), "elbow_l": (946, 380), "elbow_r": (1014, 380),
    "wrist_l": (964, 352), "wrist_r": (996, 352), "hip_l": (952, 478), "hip_r": (1008, 478),
    "knee_l": (908, 492), "knee_r": (1052, 492), "ankle_l": (944, 590), "ankle_r": (1016, 590),
}
BONES = (
    ("ear_l", "eye_l"), ("eye_l", "nose"), ("nose", "eye_r"), ("eye_r", "ear_r"),
    ("ear_l", "shoulder_l"), ("ear_r", "shoulder_r"), ("shoulder_l", "shoulder_r"),
    ("shoulder_l", "elbow_l"), ("elbow_l", "wrist_l"), ("shoulder_r", "elbow_r"), ("elbow_r", "wrist_r"),
    ("shoulder_l", "hip_l"), ("shoulder_r", "hip_r"), ("hip_l", "hip_r"),
    ("hip_l", "knee_l"), ("knee_l", "ankle_l"), ("hip_r", "knee_r"), ("knee_r", "ankle_r"),
)


def bones(pose: dict) -> str:
    return "".join(f"M{pose[a][0]} {pose[a][1]}L{pose[b][0]} {pose[b][1]}" for a, b in BONES)


def joints(pose: dict) -> str:
    # A stroke with round caps on a segment this short is a dot.
    return "".join(f"M{x} {y}h.01" for x, y in pose.values())


def person(pose: dict, to: dict | None = None) -> str:
    def path(shape, look: str) -> str:
        move = swing("d", shape(pose), shape(to)) if to else ""
        return f'<path d="{shape(pose)}" fill="none" stroke-linecap="round" {look}>{move}</path>'

    return (
        path(bones, 'stroke="#0b0908" stroke-opacity=".85" stroke-width="13"')
        + path(bones, 'stroke="url(#limb)" stroke-width="5"')
        + path(joints, 'stroke="#0b0908" stroke-width="17"')
        + path(joints, 'stroke="#fff6d6" stroke-width="10"')
    )


def detection(top: int, to: int | None = None) -> str:
    """The box a detector draws round the person, and its label."""
    box = (
        f'<rect x="884" y="{top}" width="192" height="{614 - top}" rx="4" fill="none" stroke="#ffb98a" '
        f'stroke-opacity=".62" stroke-width="1.5" stroke-dasharray="5 7">'
    )
    tag = (
        '<rect x="884" y="-26" width="118" height="24" rx="4" fill="#ff8a3d"/>'
        '<text class="mono" x="893" y="-9" font-size="14" fill="#160d09">person 0.98</text>'
    )
    if to is None:
        return f'{box}</rect><g transform="translate(0 {top})">{tag}</g>'
    slide = (
        f'<animateTransform attributeName="transform" type="translate" '
        f'values="0 {top};0 {top};0 {to};0 {to};0 {top}" {SQUAT_CLOCK}/>'
    )
    return (
        f'{box}{swing("y", top, to)}{swing("height", 614 - top, 614 - to)}</rect>'
        f'<g transform="translate(0 {top})">{slide}{tag}</g>'
    )


def hero() -> str:
    rnd = random.Random(11)
    rules: list[str] = []
    sparks: list[str] = []
    for i in range(24):
        x, y = rnd.uniform(790, 1170), rnd.uniform(500, 650)
        radius = rnd.choice((3, 4, 5, 6.5, 8))
        rise = rnd.choice(("riseA", "riseB", "riseC"))
        seconds = rnd.uniform(6, 13)
        sway = rnd.uniform(1.6, 3.2)
        rules.append(f".r{i}{{animation:{rise} {seconds:.1f}s linear -{rnd.uniform(0, seconds):.1f}s infinite}}")
        rules.append(f".s{i}{{animation:sway {sway:.1f}s ease-in-out -{rnd.uniform(0, sway):.1f}s infinite alternate}}")
        sparks.append(
            f'<g class="r{i}"><circle class="s{i}" cx="{x:.0f}" cy="{y:.0f}" r="{radius}" fill="url(#spark)"/></g>'
        )

    style = (
        FONTS
        + "@keyframes riseA{0%{transform:translate(0,0);opacity:0}10%{opacity:.95}60%{opacity:.7}100%{transform:translate(-46px,-430px);opacity:0}}"
        "@keyframes riseB{0%{transform:translate(0,0);opacity:0}15%{opacity:.9}55%{opacity:.6}100%{transform:translate(38px,-360px);opacity:0}}"
        "@keyframes riseC{0%{transform:translate(0,0);opacity:0}8%{opacity:1}100%{transform:translate(-14px,-520px);opacity:0}}"
        "@keyframes sway{from{transform:translateX(-9px)}to{transform:translateX(9px)}}"
        "@keyframes breathe{from{opacity:.72}to{opacity:1}}"
        "@keyframes flicker{0%,100%{opacity:0}18%{opacity:.34}31%{opacity:.08}47%{opacity:.42}63%{opacity:.14}82%{opacity:.3}}"
        ".glow{animation:breathe 5.5s ease-in-out infinite alternate}"
        ".hot{opacity:0;animation:flicker 4.2s ease-in-out infinite}"
        + "".join(rules)
        + STILL
    )

    bold = "".join(
        f'<text class="sans" x="48" y="{256 + 146 * i}" font-size="166" letter-spacing="-6.5" fill="#f6efe5">{escape(line)}</text>'
        for i, line in enumerate(MOTTO_BOLD)
    )
    italic = 'x="54" y="540" font-size="110"'
    motto = " ".join(MOTTO_BOLD).title() + " " + MOTTO_ITALIC.capitalize()

    return f"""
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 680" role="img" aria-labelledby="title desc">
<title id="title">{NAME.lower()}. {motto}</title>
<desc id="desc">A magazine cover in black and ember: the motto set large, and beside it a pose-estimation skeleton of 17 keypoints doing squats inside its detection box.</desc>
<defs>
<clipPath id="frame"><rect width="1200" height="680" rx="26"/></clipPath>
<linearGradient id="ember" x1="0" y1="1" x2="0" y2="0">{stops(EMBER)}</linearGradient>
<linearGradient id="limb" gradientUnits="userSpaceOnUse" x1="0" y1="600" x2="0" y2="180">{stops(EMBER)}</linearGradient>
<radialGradient id="fire" gradientUnits="userSpaceOnUse" cx="980" cy="800" r="700">
<stop offset="0" stop-color="#ff8a2a" stop-opacity=".9"/><stop offset=".3" stop-color="#e63a2e" stop-opacity=".42"/>
<stop offset=".62" stop-color="#8a1245" stop-opacity=".16"/><stop offset="1" stop-color="#8a1245" stop-opacity="0"/>
</radialGradient>
<radialGradient id="core" gradientUnits="userSpaceOnUse" cx="980" cy="700" r="300">
<stop offset="0" stop-color="#ffd27a" stop-opacity=".62"/><stop offset="1" stop-color="#ffd27a" stop-opacity="0"/>
</radialGradient>
<radialGradient id="bed"><stop offset="0" stop-color="#ffe9b0" stop-opacity=".85"/><stop offset=".5" stop-color="#ffb347" stop-opacity=".3"/>
<stop offset="1" stop-color="#ff6a1a" stop-opacity="0"/></radialGradient>
<radialGradient id="spark"><stop offset="0" stop-color="#fff6d6"/><stop offset=".32" stop-color="#ffb347" stop-opacity=".9"/>
<stop offset="1" stop-color="#ff6a1a" stop-opacity="0"/></radialGradient>
<radialGradient id="reach" gradientUnits="userSpaceOnUse" cx="980" cy="700" r="600">
<stop offset="0" stop-color="#fff"/><stop offset=".55" stop-color="#fff" stop-opacity=".45"/><stop offset="1" stop-color="#fff" stop-opacity="0"/>
</radialGradient>
<pattern id="dots" width="9" height="9" patternUnits="userSpaceOnUse"><circle cx="1.5" cy="1.5" r="1.1" fill="#ffb98a"/></pattern>
<mask id="halftone"><rect width="1200" height="680" fill="url(#reach)"/></mask>
</defs>
<style>{style}</style>
<g clip-path="url(#frame)">
<rect width="1200" height="680" fill="#0b0908"/>
<g class="glow"><rect width="1200" height="680" fill="url(#fire)"/><rect width="1200" height="680" fill="url(#core)"/>
<ellipse cx="980" cy="686" rx="560" ry="40" fill="url(#bed)"/></g>
<rect width="1200" height="680" fill="url(#dots)" mask="url(#halftone)" opacity=".3"/>
<text class="sans" x="54" y="60" font-size="18" letter-spacing="6" fill="#f6efe5">{NAME}</text>
<text class="mono" x="1146" y="59" font-size="15" letter-spacing="2" text-anchor="end" fill="#d8ccbf">{escape(FIELD)}</text>
<path d="M54 86H1146" stroke="#fff" stroke-opacity=".14"/>
{bold}
<text class="serif" {italic} fill="url(#ember)">{escape(MOTTO_ITALIC)}</text>
<text class="serif hot" {italic} fill="#fff6d6">{escape(MOTTO_ITALIC)}</text>
<ellipse cx="980" cy="596" rx="150" ry="9" fill="#ffb347" fill-opacity=".2"/>
{"".join(sparks)}
<g class="live">{detection(158, 246)}{person(STAND, SQUAT)}</g>
<g class="still">{detection(246)}{person(SQUAT)}</g>
<text class="mono" x="54" y="612" font-size="16" letter-spacing="2" fill="#f6efe5">{escape(TAGLINE[0])}</text>
<text class="mono" x="54" y="638" font-size="16" letter-spacing="2" fill="#9c8f82">{escape(TAGLINE[1])}</text>
</g>
<rect x=".5" y=".5" width="1199" height="679" rx="25.5" fill="none" stroke="#fff" stroke-opacity=".1"/>
</svg>"""


# --- open source ------------------------------------------------------------


def router_card(theme: dict) -> str:
    """The upstream project: whose it is, what it is, and requests being routed."""
    ink, accent, paper = theme["ink"], theme["accent"], theme["paper"]
    routes = (
        ("MODEL A", 168, "M800 262H948C1002 262 1002 168 1056 168"),
        ("MODEL B", 262, "M800 262H1056"),
        ("MODEL C", 356, "M800 262H948C1002 262 1002 356 1056 356"),
    )
    wires = "".join(f'<path d="{path}" fill="none" stroke="{ink}" stroke-opacity=".3" stroke-width="1.5"/>' for _, _, path in routes)
    nodes, packets, parked = "", "", ""
    for i, (name, y, path) in enumerate(routes):
        begin = f"{i * 0.9:.1f}s"
        clock = f'dur="2.7s" begin="{begin}" repeatCount="indefinite"'
        nodes += (
            f'<rect x="1056" y="{y - 19}" width="96" height="38" rx="9" fill="{paper}" stroke="{accent}" stroke-opacity=".28" stroke-width="1.5">'
            f'<animate attributeName="stroke-opacity" values=".28;.28;1;.28" keyTimes="0;.8;.9;1" {clock}/></rect>'
            f'<text class="mono" x="1104" y="{y + 5}" font-size="13" letter-spacing="1" text-anchor="middle" fill="{ink}" fill-opacity=".8">{name}</text>'
        )
        packets += (
            f'<circle r="5.5" fill="{accent}" opacity="0"><animateMotion path="{path}" {clock}/>'
            f'<animate attributeName="opacity" values="0;1;1;0;0" keyTimes="0;.08;.84;.92;1" {clock}/></circle>'
        )
        # Halfway along each route, which is where its curve crosses x = 1002.
        parked += f'<circle cx="1002" cy="{(y + 262) // 2}" r="5.5" fill="{accent}"/>'
    return f"""
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 450" role="img" aria-label="{ROUTER['org']} {ROUTER['name']}: {escape(' '.join(ROUTER['says']))}. A {ROUTER['org']} project, {ROUTER['repo']}.">
<defs><linearGradient id="heat">{stops(theme['heat'])}</linearGradient></defs>
<style>{FONTS}{STILL}</style>
{panel(450, theme)}
<circle cx="54" cy="57" r="5" fill="{accent}"/>
<text class="mono" x="70" y="62" font-size="15" letter-spacing="3" fill="{ink}">A {ROUTER['org']} PROJECT</text>
<text class="mono" x="1152" y="62" font-size="15" letter-spacing="1" text-anchor="end" fill="{ink}" fill-opacity=".6">{ROUTER['repo']}</text>
<path d="M48 88H1152" stroke="{ink}" stroke-opacity=".14"/>
<text class="sans" x="44" y="186" font-size="94" letter-spacing="-3.5" fill="url(#heat)">{ROUTER['org']}</text>
<text class="sans" x="44" y="282" font-size="94" letter-spacing="-3.5" fill="{ink}">{ROUTER['name']}</text>
<text class="serif" x="48" y="332" font-size="29" fill="{ink}" fill-opacity=".76">{escape(ROUTER['says'][0])}</text>
<text class="serif" x="48" y="368" font-size="29" fill="{ink}" fill-opacity=".76">{escape(ROUTER['says'][1])}</text>
<text class="mono" x="48" y="412" font-size="14" letter-spacing="2" fill="{ink}" fill-opacity=".5">{escape(ROUTER['facts'])}</text>
{wires}
<path d="M911 225 948 262 911 299 874 262Z" fill="{paper}" stroke="{accent}" stroke-width="2"/>
<path d="M899 262h24M916 255l7 7-7 7" fill="none" stroke="{accent}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
{nodes}
<g class="live">{packets}</g>
<g class="still">{parked}</g>
</svg>"""


def pull_ticket(pull: dict, theme: dict) -> str:
    """One pull request as a ticket, rubber-stamped with where it stands."""
    ink, accent = theme["ink"], theme["accent"]
    merged = pull["stamp"] == "MERGED"
    colour = f'stroke="{accent}"' if merged else f'stroke="{ink}" stroke-opacity=".5"'
    fill = f'fill="{accent}"' if merged else f'fill="{ink}" fill-opacity=".62"'
    half = 80 if merged else 60
    when = f' · {pull["when"]}' if pull["when"] else ""
    return f"""
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 128" role="img" aria-label="Pull request #{pull['number']}, {pull['stamp'].lower()}: {escape(pull['title'])}">
<style>{FONTS}</style>
<path d="M0 .5H1200" stroke="{ink}" stroke-opacity=".18"/>
<g transform="translate(92 70) rotate(-7)"><rect x="{-half}" y="-25" width="{half * 2}" height="50" rx="8" fill="none" {colour} stroke-width="2.5"/>
<rect x="{-half + 6}" y="-19" width="{half * 2 - 12}" height="38" rx="4" fill="none" {colour} stroke-width="1"/>
<text class="sans" x="3" y="8" font-size="22" letter-spacing="5" text-anchor="middle" {fill}>{pull['stamp']}</text></g>
<text class="mono" x="212" y="48" font-size="17" letter-spacing="2" fill="{accent}">#{pull['number']}<tspan fill="{ink}" fill-opacity=".5">{escape(when)}</tspan></text>
<text class="sans" x="210" y="100" font-size="44" letter-spacing="-1.2" fill="{ink}">{escape(pull['title'])}</text>
<text class="mono" x="1128" y="77" font-size="14" letter-spacing="2" text-anchor="end" fill="{ink}" fill-opacity=".5">{escape(pull['tags'])}</text>
{arrow(1174, 72, theme)}
</svg>"""


# --- selected work ----------------------------------------------------------


def coach(theme: dict) -> tuple[str, str]:
    """Vision Agent: a squat seen from the side, and what the coach reads off it."""
    ink, accent = theme["ink"], theme["accent"]
    # ankle, knee, hip, shoulder, then the arm; the head is its own circle.
    stand = "M704 258L704 212L704 166L704 110M704 110L716 160"
    squat = "M704 258L732 214L684 208L700 154M700 154L750 150"
    look = f'fill="none" stroke="{accent}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"'
    head = f'r="12" fill="none" stroke="{accent}" stroke-width="5"'

    def stat(x: int, name: str, value: str) -> str:
        return (
            f'<text class="mono" x="{x}" y="128" font-size="14" letter-spacing="2" fill="{ink}" fill-opacity=".5">{name}</text>'
            f'{value}'
        )

    def figure(x: int, text: str, show: str = "") -> str:
        return f'<text class="mono" x="{x - 2}" y="178" font-size="46" letter-spacing="-1" fill="{ink}">{text}{show}</text>'

    knee_times = "0;.25;.4;.76;.9;1"
    voice = (
        f'<rect x="800" y="204" width="282" height="42" rx="21" fill="none" stroke="{ink}" stroke-opacity=".28"/>'
        + "".join(
            f'<rect class="bar b{i}" x="{820 + i * 8}" y="{225 - h / 2}" width="4" height="{h}" rx="2" fill="{accent}"/>'
            for i, h in enumerate((10, 20, 14, 24, 12))
        )
        + f'<text class="mono" x="872" y="231" font-size="16" fill="{ink}">voice · “good depth”</text>'
    )
    live = (
        f'<path d="{stand}" {look}>{swing("d", stand, squat)}</path>'
        f'<circle cx="704" cy="88" {head}>{swing("cx", 704, 706)}{swing("cy", 88, 132)}</circle>'
        + figure(800, "172°", steps(knee_times, "1;0;0;0;1;1"))
        + figure(800, "131°", steps(knee_times, "0;1;0;1;0;0"))
        + figure(800, "92°", steps(knee_times, "0;0;1;0;0;0"))
        + "".join(
            figure(952, f"{7 + i:02d}", steps("0;.3333;.6667;1", ";".join("1" if j == i else "0" for j in (0, 1, 2, 0)), 10.2))
            for i in range(3)
        )
        + f'<g opacity="0">{voice}<animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="0;.44;.5;.76;.84;1" dur="3.4s" repeatCount="indefinite"/></g>'
    )
    still = (
        f'<path d="{squat}" {look}/><circle cx="706" cy="132" {head}/>'
        + figure(800, "92°") + figure(952, "07") + voice
    )
    bars = "".join(f".b{i}{{animation:talk {0.5 + i * 0.07:.2f}s ease-in-out -{i * 0.13:.2f}s infinite alternate}}" for i in range(5))
    style = "@keyframes talk{from{transform:scaleY(.35)}to{transform:scaleY(1)}}.bar{transform-box:fill-box;transform-origin:center}" + bars
    art = (
        f'<path d="M660 264H760" stroke="{ink}" stroke-opacity=".3" stroke-width="2" stroke-linecap="round"/>'
        + stat(800, "KNEE", "") + stat(952, "REPS", "") + stat(1060, "KEYPOINTS", figure(1060, "17"))
        + f'<g class="live">{live}</g><g class="still">{still}</g>'
    )
    return style, art


def relay(theme: dict) -> tuple[str, str]:
    """Motion Relay: its measured latency, played back along a one-second track."""
    ink, accent = theme["ink"], theme["accent"]
    left, per_ms = 664, 0.47
    sweep = 55  # percent of the loop the playhead takes to cross the track
    total = LATENCY[-1][1]
    end = left + total * per_ms
    marks, rules = "", ""
    for i, (name, ms) in enumerate(LATENCY):
        x = left + ms * per_ms
        above = i != 1
        anchor, tx = ("end", left + 1000 * per_ms) if i == 2 else ("middle", x)
        stem = f"M{x:.1f} 188V{150 if above else 224}"
        name_y, value_y = (112, 140) if above else (268, 248)
        at = sweep * ms / total
        rules += f"@keyframes m{i}{{0%,{at - 0.1:.1f}%{{opacity:.45}}{at:.1f}%,94%{{opacity:1}}100%{{opacity:.45}}}}.m{i}{{animation:m{i} 4s linear infinite}}"
        marks += (
            f'<g class="m{i}"><path d="{stem}" stroke="{ink}" stroke-opacity=".5" stroke-width="1.5"/>'
            f'<circle cx="{x:.1f}" cy="188" r="5.5" fill="{accent}"/>'
            f'<text class="mono" x="{tx:.1f}" y="{name_y}" font-size="13" letter-spacing="2" text-anchor="{anchor}" fill="{ink}" fill-opacity=".55">{name}</text>'
            f'<text class="mono" x="{tx:.1f}" y="{value_y}" font-size="23" text-anchor="{anchor}" fill="{ink}">{ms} ms</text></g>'
        )
    audio_at = sweep * LATENCY[1][1] / total
    bars = "".join(
        f'<rect class="bar b{i}" x="{1066 + i * 9}" y="{242 - h / 2}" width="4" height="{h}" rx="2" fill="{accent}"/>'
        for i, h in enumerate((12, 24, 16, 28, 14, 22))
    )
    style = (
        "@keyframes talk{from{transform:scaleY(.35)}to{transform:scaleY(1)}}.bar{transform-box:fill-box;transform-origin:center}"
        + "".join(f".b{i}{{animation:talk {0.45 + i * 0.06:.2f}s ease-in-out -{i * 0.11:.2f}s infinite alternate}}" for i in range(6))
        + f"@keyframes play{{0%{{stroke-dashoffset:1}}{sweep}%,94%{{stroke-dashoffset:0}}100%{{stroke-dashoffset:1}}}}.play{{animation:play 4s linear infinite}}"
        + f"@keyframes sound{{0%,{audio_at - 0.1:.1f}%{{opacity:.3}}{audio_at:.1f}%,94%{{opacity:1}}100%{{opacity:.3}}}}.sound{{animation:sound 4s linear infinite}}"
        + rules
    )
    art = (
        f'<path d="M{left} 188H{left + 1000 * per_ms}M{left} 179v18M{left + 1000 * per_ms} 179v18" stroke="{ink}" stroke-opacity=".25" stroke-width="2" stroke-linecap="round"/>'
        f'<path class="play" d="M{left} 188H{end:.1f}" pathLength="1" stroke-dasharray="1" stroke="{accent}" stroke-width="3.5" stroke-linecap="round"/>'
        f'<text class="mono" x="{left}" y="248" font-size="13" letter-spacing="2" fill="{ink}" fill-opacity=".55">{LATENCY_NOTE[0]}</text>'
        f'<text class="mono" x="{left}" y="268" font-size="13" letter-spacing="2" fill="{ink}" fill-opacity=".55">{LATENCY_NOTE[1]}</text>'
        f'{marks}<g class="sound">{bars}</g>'
    )
    return style, art


def chapters(theme: dict) -> tuple[str, str]:
    """TXT to EPUB: a scan runs down the text and each heading it meets becomes a chapter."""
    ink, accent, paper = theme["ink"], theme["accent"], theme["paper"]
    headings = (0, 3, 6)
    widths = (74, 120, 108, 66, 124, 100, 82, 116, 96)
    lines = "".join(
        f'<path d="M680 {138 + i * 15}h{w}" stroke="{accent if i in headings else ink}" '
        f'stroke-opacity="{1 if i in headings else .3}" stroke-width="{4 if i in headings else 3}" stroke-linecap="round"/>'
        for i, w in enumerate(widths)
    )
    cards, rules = "", ""
    for n, i in enumerate(headings):
        y = 104 + n * 56
        at = 60 * i / (len(widths) - 1)  # the scan reaches line i this far into the loop
        rules += f"@keyframes c{n}{{0%,{at:.1f}%{{opacity:.22}}{at + 4:.1f}%,92%{{opacity:1}}100%{{opacity:.22}}}}.c{n}{{animation:c{n} 5s ease-out infinite}}"
        cards += (
            f'<g class="c{n}"><rect x="930" y="{y}" width="204" height="44" rx="8" fill="{paper}" stroke="{ink}" stroke-opacity=".34" stroke-width="1.5"/>'
            f'<text class="mono" x="946" y="{y + 28}" font-size="15" letter-spacing="1" fill="{accent}">CH.{n + 1:02d}</text>'
            f'<path d="M1012 {y + 17}h106M1012 {y + 29}h74" stroke="{ink}" stroke-opacity=".34" stroke-width="3" stroke-linecap="round"/></g>'
        )
    style = (
        "@keyframes scan{0%{transform:translateY(0);opacity:0}4%{opacity:1}60%{transform:translateY(120px);opacity:1}66%,100%{transform:translateY(120px);opacity:0}}"
        ".scan{animation:scan 5s linear infinite}"
        "@keyframes flow{to{stroke-dashoffset:-14}}.flow{animation:flow .7s linear infinite}"
        + rules
    )
    art = (
        f'<rect x="664" y="100" width="152" height="170" rx="8" fill="{paper}" stroke="{ink}" stroke-opacity=".34" stroke-width="1.5"/>'
        f'<text class="mono" x="680" y="122" font-size="13" letter-spacing="1" fill="{ink}" fill-opacity=".55">.txt</text>'
        f'<rect class="scan" x="670" y="129" width="140" height="18" rx="4" fill="{accent}" fill-opacity=".2" opacity="0"/>'
        f'{lines}'
        f'<path class="flow" d="M834 187H902" stroke="{ink}" stroke-opacity=".55" stroke-width="2" stroke-dasharray="7 7" stroke-linecap="round"/>'
        f'<path d="M896 180l8 7-8 7" fill="none" stroke="{ink}" stroke-opacity=".55" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>'
        f'<text class="mono" x="1134" y="92" font-size="13" letter-spacing="1" text-anchor="end" fill="{ink}" fill-opacity=".55">.epub</text>'
        f'{cards}'
    )
    return style, art


ART = {"vision-agent": coach, "motion-relay": relay, "txt-epub": chapters}


def work_card(index: int, item: dict, theme: dict) -> str:
    ink, accent = theme["ink"], theme["accent"]
    style, art = ART[item["slug"]](theme)
    return f"""
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 300" role="img" aria-label="{index:02d} {escape(item['name'])}: {escape(item['role'])}">
<style>{FONTS}{style}{STILL}</style>
{panel(300, theme)}
<text class="mono" x="48" y="62" font-size="15" letter-spacing="2" fill="{accent}">{index:02d}<tspan fill="{ink}" fill-opacity=".5"> / {escape(item['kind'])}</tspan></text>
<text class="sans" x="44" y="158" font-size="80" letter-spacing="-2.5" fill="{ink}">{escape(item['name'])}</text>
<text class="serif" x="48" y="206" font-size="30" fill="{ink}" fill-opacity=".76">{escape(item['role'])}</text>
<text class="mono" x="48" y="258" font-size="14" letter-spacing="2" fill="{ink}" fill-opacity=".5">{escape(item['tags'])}</text>
{arrow(1146, 54, theme)}
{art}
</svg>"""


# --- labels, marquee, sign-off ----------------------------------------------


def label(left: str, right: str, theme: dict) -> str:
    ink = theme["ink"]
    count = (
        f'<text class="mono" x="1198" y="33" font-size="15" letter-spacing="2" text-anchor="end" fill="{ink}" fill-opacity=".5">{escape(right)}</text>'
        if right
        else ""
    )
    return f"""
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 48" role="img" aria-label="{escape(left)}">
<style>{FONTS}</style>
<circle cx="6" cy="27" r="5" fill="{theme['accent']}"/>
<text class="sans" x="24" y="33" font-size="16" letter-spacing="5" fill="{ink}">{escape(left)}</text>
{count}
</svg>"""


def marquee(theme: dict) -> str:
    ink, accent = theme["ink"], theme["accent"]
    # The gaps are no-break spaces, not dx: browsers disagree on whether dx
    # counts toward textLength, and squeeze the letters when it does not.
    gap = "  "
    spans = "".join(
        f'<tspan class="{"line" if i % 2 else "fill"}">{escape(word)}</tspan><tspan class="dot">{gap}•{gap}</tspan>'
        for i, word in enumerate(STACK)
    )
    fixed = f' textLength="{STACK_LENGTH}" lengthAdjust="spacing"' if STACK_LENGTH else ""
    run = f'<text class="sans" y="67" font-size="46" letter-spacing="1"{fixed}>{spans}</text>'
    style = (
        FONTS
        + f".fill{{fill:{ink}}}.line{{fill:none;stroke:{ink};stroke-width:1.3}}.dot{{fill:{accent}}}"
        f"@keyframes run{{to{{transform:translateX(-{STACK_LENGTH}px)}}}}"
        ".run{animation:run 40s linear infinite}" + REDUCED_MOTION
    )
    return f"""
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 100" role="img" aria-label="{escape(', '.join(STACK))}">
<defs>
<linearGradient id="edges"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".09" stop-color="#fff"/>
<stop offset=".91" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<mask id="fade"><rect width="1200" height="100" fill="url(#edges)"/></mask>
</defs>
<style>{style}</style>
<path d="M0 .5H1200M0 99.5H1200" stroke="{ink}" stroke-opacity=".18"/>
<g mask="url(#fade)"><g class="run">{run}<g transform="translate({STACK_LENGTH} 0)">{run}</g></g></g>
</svg>"""


def care_label(paper: str, ink: str, motto_fill: str) -> str:
    """The sign-off: a garment care label. Its colours are the page's, inverted."""
    spoken = f"{NAME.lower()}. {' '.join(CARE_MOTTO)}"
    return f"""
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 560 264" role="img" aria-label="Care label: {escape(spoken)}">
<defs><linearGradient id="ember" x1="0" y1="1" x2="1" y2="0">{stops(EMBER)}</linearGradient></defs>
<style>{FONTS}</style>
<rect width="560" height="264" rx="12" fill="{paper}"/>
<rect x="13" y="13" width="534" height="238" rx="5" fill="none" stroke="{ink}" stroke-opacity=".5" stroke-width="1.4" stroke-dasharray="7 5"/>
<text class="sans" x="284" y="62" font-size="20" letter-spacing="8" text-anchor="middle" fill="{ink}">{NAME}</text>
<text class="serif" x="280" y="104" font-size="30" text-anchor="middle" fill="{motto_fill}">{escape(CARE_MOTTO[0])}</text>
<text class="serif" x="280" y="140" font-size="30" text-anchor="middle" fill="{motto_fill}">{escape(CARE_MOTTO[1])}</text>
<path d="M200 162H360" stroke="{ink}" stroke-opacity=".35"/>
<g transform="translate(0 16)">
<g fill="none" stroke="{ink}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
<g transform="translate(172 194)"><path d="M-22-11-16 16H16L22-11M-22-11q5.5-6 11 0t11 0 11 0 11 0"/></g>
<g transform="translate(244 194)"><path d="M0-18 20 16H-20ZM-18-16 18 16M18-16-18 16"/></g>
<g transform="translate(316 194)"><rect x="-18" y="-18" width="36" height="36"/><circle r="12"/></g>
<g transform="translate(388 194)"><path d="M-22 16-13-4H13q9 0 9 10v10ZM-7-4q2-12 13-12h9"/></g>
</g>
<g fill="{ink}"><circle cx="311" cy="194" r="2"/><circle cx="321" cy="194" r="2"/>
<circle cx="381" cy="203" r="1.8"/><circle cx="388" cy="203" r="1.8"/><circle cx="395" cy="203" r="1.8"/></g>
</g>
</svg>"""


def main() -> None:
    made = [write("hero.svg", hero())]
    for name, theme in THEMES.items():
        made.append(write(f"label-open-source-{name}.svg", label("OPEN SOURCE", "", theme)))
        made.append(write(f"label-work-{name}.svg", label("SELECTED WORK", f"01 — {len(WORK):02d}", theme)))
        made.append(write(f"router-{name}.svg", router_card(theme)))
        for pull in PULLS:
            made.append(write(f"pull-{pull['number']}-{name}.svg", pull_ticket(pull, theme)))
        for index, item in enumerate(WORK, start=1):
            made.append(write(f"work-{item['slug']}-{name}.svg", work_card(index, item, theme)))
        made.append(write(f"marquee-{name}.svg", marquee(theme)))
    # A black label on GitHub's light page, a cream one on its dark page.
    made.append(write("care-label-light.svg", care_label("#12100e", "#efe7dc", "url(#ember)")))
    made.append(write("care-label-dark.svg", care_label("#f1eadf", "#191512", "#d63d0a")))
    # Whatever an earlier run left behind and this one no longer makes.
    for stale in set(OUT.glob("*.svg")) - {OUT / name for name in made}:
        stale.unlink()
    print(f"wrote {len(made)} files to {OUT}")


if __name__ == "__main__":
    main()
