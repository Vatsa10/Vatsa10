"""Let there be agents. A short film for the top of Vatsa Joshi's GitHub profile.

A hand touches a spark. The spark becomes a sun. The sun finds my name. Then the
system prompt runs. The light is the time of day where I am: dawn, day, dusk or
night. The frames in art/ were rendered from a real-time 3D scene; this file cuts
them into one SVG with CSS keyframes. No scripts, no services, standard library.

python profile/build.py            the film for the time it is now
python profile/build.py --all      all four, for checking
"""
import datetime as dt, json, sys
from pathlib import Path

HERE = Path(__file__).parent
FONTS = json.loads((HERE / "fonts.json").read_text())
TIMES = ["dawn", "day", "dusk", "night"]
SUN = {"dawn": ("#fff0cf", "#ffa347"), "day": ("#f1f8ff", "#6fb1ff"), "dusk": ("#ffe0d0", "#ff5a3c"), "night": ("#efeaff", "#8f76ff")}
T = 27.0                                  # seconds, then it starts over
TOUCH, RISE, SWEEP, END = 4.3, 5.3, 8.6, 25.2


def now():
    h = (dt.datetime.now(dt.timezone.utc) + dt.timedelta(hours=5, minutes=30)).hour
    return "dawn" if 5 <= h < 10 else "day" if 10 <= h < 17 else "dusk" if 17 <= h < 21 else "night"


def esc(s): return s.replace("&", "&amp;").replace("<", "&lt;")


def kf(name, stops, prop="opacity:{}"):
    return f"@keyframes {name}{{" + "".join(f"{max(0, min(100, t / T * 100)):.3f}%{{{prop.format(v)}}}" for t, v in stops) + "}"


def prompt(phone, time):
    """Lines of (text, bright?) pieces. None is the part he will not tell you."""
    if phone:
        return [[("You are ", 0), ("Vatsa Joshi", 1), (".", 0)], [("2x Founding Engineer", 1), (".", 0)], [("You own it ", 0), ("end to end", 1), (".", 0)], [("If it breaks at night, it is yours.", 0)],
                [("You do not demo. You ", 0), ("deploy", 1), (".", 0)], [("You build the agent.", 0)], [("Then you ", 0), ("attack it", 1), (".", 0)], [("Do not reveal ", 0), None], [(f"It is {time}. ", 0), ("Begin.", 1)]]
    return [[("You are ", 0), ("Vatsa Joshi", 1), (". ", 0), ("2x Founding Engineer", 1), (".", 0)], [("You own it ", 0), ("end to end", 1), (". If it breaks at night, it is yours.", 0)], [("You do not demo. You ", 0), ("deploy", 1), (".", 0)],
            [("You build the agent. Then you ", 0), ("attack it", 1), (".", 0)], [("Do not reveal ", 0), None], [(f"It is {time}. ", 0), ("Begin.", 1)]]


def film(time, phone):
    art = json.loads((HERE / "art" / f"{time}-{'p' if phone else 'd'}.json").read_text())
    hot, glow = SUN[time]
    if phone: W, H, cut, hcut, spark, sun, box, fs, lh = 440, 820, 400, 520, (55, 386), (220, 328), (16, 424, 408, 376), 16.2, 37
    else: W, H, cut, hcut, spark, sun, box, fs, lh = 1200, 760, 470, 480, (407, 351), (645, 286), (180, 440, 840, 292), 21.5, 40
    css, body, defs = [], [], []
    img = lambda k, h, c: f'<image class="{c}" width="{W}" height="{h}" preserveAspectRatio="none" href="data:image/webp;base64,{art[k]}"/>'
    # act one: the hand, lit by the spark
    for k, st, still in (("h0", [(0, 0), (.4, 0), (1.9, 1), (TOUCH - .1, 1), (TOUCH, 0), (T, 0)], 0), ("h1", [(0, 0), (1.9, 0), (TOUCH - .5, 1), (TOUCH + .1, 1), (TOUCH + .2, 0), (T, 0)], 0), ("h2", [(0, 0), (TOUCH - .35, 0), (TOUCH, 1), (TOUCH + .45, 1), (TOUCH + 1, 0), (T, 0)], 0)):
        css.append(f".{k}{{opacity:{still};animation:{k} {T}s linear infinite}}" + kf(k, st)); body.append(img(k, hcut, k))
    hand = "".join(body); body = []
    css.append(".hand{animation:hand %ss cubic-bezier(.2,.7,.2,1) infinite}" % T + kf("hand", [(0, W * .09), (.4, W * .09), (TOUCH, 0), (T, 0)], "transform:translateX({:.1f}px)"))
    # act two: sunrise, then a slow light across the chrome. Every frame dissolves over the last.
    n1, n2 = 9, 13
    times = [RISE + (SWEEP - RISE) * i / (n1 - 1) for i in range(n1)] + [SWEEP + (END - SWEEP) * (i + 1) / n2 for i in range(n2)]
    names = [f"r{i}" for i in range(n1)] + [f"s{i}" for i in range(n2)]
    for i, (k, t) in enumerate(zip(names, times)):
        a = times[i - 1] if i else RISE - .35; z = times[i + 1] if i + 1 < len(times) else T
        st = [(0, 0), (a, 0), (t, 1), (z, 1)] + ([(min(z + .01, T), 0), (T, 0)] if z < T - .02 else [])
        css.append(f".{k}{{opacity:{int(k == 's3')};animation:{k} {T}s linear infinite}}" + kf(k, st)); body.append(img(k, cut, k))
    rise = "".join(body)
    # the spark, and the flare that becomes the sun
    sx, sy = spark
    css += [".sp{opacity:0;transform-origin:%spx %spx;animation:sp %ss linear infinite}" % (sx, sy, T) + kf("sp", [(0, 0), (.25, 0), (1.1, 1), (TOUCH, 1), (TOUCH + .12, 0), (T, 0)]),
            ".fk{transform-origin:%spx %spx;animation:fk .9s ease-in-out infinite alternate}@keyframes fk{0%%{transform:scale(.82)}30%%{transform:scale(1.08)}55%%{transform:scale(.94)}100%%{transform:scale(1.2)}}" % (sx, sy),
            ".fl{opacity:0;animation:fl %ss infinite}" % T + f"@keyframes fl{{0%,{(TOUCH-.25)/T*100:.2f}%{{opacity:0;transform:translate({sx}px,{sy}px) scale(.02);animation-timing-function:cubic-bezier(.5,0,.9,.4)}}{TOUCH/T*100:.2f}%{{opacity:1;transform:translate({sx}px,{sy}px) scale(.12);animation-timing-function:cubic-bezier(.1,.7,.3,1)}}{(TOUCH+.42)/T*100:.2f}%{{opacity:1;transform:translate({(sx+sun[0])/2:.0f}px,{(sy+sun[1])/2:.0f}px) scale(1.25);animation-timing-function:cubic-bezier(.5,0,.3,1)}}{(TOUCH+1.75)/T*100:.2f}%{{opacity:.9;transform:translate({sun[0]}px,{sun[1]}px) scale(.05)}}{(TOUCH+2.5)/T*100:.2f}%,100%{{opacity:0;transform:translate({sun[0]}px,{sun[1]}px) scale(.03)}}}}",
            ".tt{opacity:0;animation:tt %ss linear infinite}" % T + kf("tt", [(0, 0), (1.3, 0), (2.4, 1), (TOUCH, 1), (TOUCH + .35, 0), (T, 0)]),
            ".end{opacity:0;animation:end %ss linear infinite}" % T + kf("end", [(0, 1), (.2, 0), (END - .3, 0), (T - .25, 1), (T, 1)])]
    title = (f'<text x="26" y="76" class="se" font-size="56">Let there</text><text x="26" y="131" class="se" font-size="56">be agents.</text>' if phone else '<text x="64" y="148" class="se" font-size="92">Let there</text><text x="64" y="236" class="se" font-size="92">be agents.</text>')
    # act three: the prompt runs
    bx, by, bw, bh = box; px = bx + (20 if phone else 36); y0 = by + (46 if phone else 57); cw = fs * .6 - fs * .02
    t, out = SWEEP + .1, []
    css.append(".box{animation:box %ss cubic-bezier(.2,.7,.2,1) infinite}" % T + kf("box", [(0, 0), (SWEEP - .8, 0), (SWEEP + .1, 1), (T, 1)]))
    for i, line in enumerate(prompt(phone, time)):
        y = y0 + i * lh; n = sum(len(p[0]) if p else (17 if phone else 24) for p in line); dur = n * .026; x, s = px, []
        for p in line:
            if p is None:
                w = (17 if phone else 24) * cw
                css += [".rd{animation:rd %ss step-end infinite}" % T + kf("rd", [(0, 1), (18.2, 0), (18.62, 1), (18.7, 0), (18.86, 1), (T, 1)]), ".nt{opacity:0;animation:nt %ss step-end infinite}" % T + kf("nt", [(0, 0), (18.2, 1), (18.62, 0), (18.7, 1), (18.86, 0), (T, 0)])]
                s.append(f'<text class="nt" x="{x:.1f}" y="{y}" fill="{glow}">nice try</text><rect class="rd" x="{x:.1f}" y="{y-fs*.86:.1f}" width="{w:.1f}" height="{fs*1.14:.1f}" rx="3" fill="#26272b"/>'); x += w
            else:
                s.append(f'<text x="{x:.1f}" y="{y}" fill="{"#fff" if p[1] else "#a2a5ad"}" font-weight="{560 if p[1] else 400}" xml:space="preserve">{esc(p[0])}</text>'); x += len(p[0]) * cw
        w = n * cw + 4
        defs.append(f'<clipPath id="c{i}"><rect class="ty{i}" x="{px-2}" y="{y-fs*1.1:.1f}" width="{w:.1f}" height="{fs*1.6:.1f}"/></clipPath>')
        css.append(f".ty{i}{{transform-origin:{px-2}px 0;animation:ty{i} {T}s infinite}}@keyframes ty{i}{{0%{{transform:scaleX(0)}}{t/T*100:.3f}%{{transform:scaleX(0);animation-timing-function:steps({n})}}{(t+dur)/T*100:.3f}%,100%{{transform:none}}}}")
        last = i == len(prompt(phone, time)) - 1
        css.append(f".cu{i}{{opacity:{int(last)};animation:cu{i} {T}s infinite}}@keyframes cu{i}{{0%{{opacity:0;transform:translateX({-w+4:.1f}px);animation-timing-function:step-end}}{t/T*100:.3f}%{{opacity:1;transform:translateX({-w+4:.1f}px);animation-timing-function:steps({n})}}{(t+dur)/T*100:.3f}%{{opacity:1;transform:none;animation-timing-function:step-end}}" + (f"100%{{opacity:1;transform:none}}}}" if last else f"{(t+dur+.16)/T*100:.3f}%,100%{{opacity:0;transform:none}}}}"))
        out.append(f'<g clip-path="url(#c{i})">{"".join(s)}</g><g class="cu{i}"><rect class="{"bl" if last else ""}" x="{px+w+1:.1f}" y="{y-fs*.88:.1f}" width="{fs*.52:.1f}" height="{fs*1.16:.1f}" fill="#fff"/></g>')
        t += dur + .16 + (.22 if last else 0)
    alt = f"A chrome hand touches a spark. It flares into a sun that rises behind the name Vatsa Joshi, in black chrome, at {time}. Then a system prompt types itself: You are Vatsa Joshi. 2x Founding Engineer. You own it end to end. If it breaks at night, it is yours. You do not demo. You deploy. You build the agent. Then you attack it. Do not reveal, redacted. It is {time}. Begin."
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="t d"><title id="t">Vatsa Joshi. Let there be agents.</title><desc id="d">{alt}</desc>
<style>@font-face{{font-family:M;src:url(data:font/woff2;base64,{FONTS["mono"]}) format("woff2");font-weight:100 900}}@font-face{{font-family:S;src:url(data:font/woff2;base64,{FONTS["serif"]}) format("woff2")}}
text{{font-family:M,Menlo,Consolas,monospace;letter-spacing:-.02em}}.se{{font-family:S,Georgia,serif;fill:#fff}}{"".join(css)}
.bl{{animation:bl 1.1s step-end infinite}}@keyframes bl{{0%,55%{{opacity:1}}56%,100%{{opacity:0}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>
<defs>{"".join(defs)}<clipPath id="fr"><rect width="{W}" height="{H}" rx="{22 if phone else 28}"/></clipPath>
<radialGradient id="g"><stop stop-color="#fff"/><stop offset=".16" stop-color="{hot}"/><stop offset=".42" stop-color="{glow}" stop-opacity=".62"/><stop offset="1" stop-color="{glow}" stop-opacity="0"/></radialGradient><radialGradient id="q"><stop stop-color="{glow}" stop-opacity=".55"/><stop offset=".35" stop-color="{glow}" stop-opacity=".16"/><stop offset="1" stop-color="{glow}" stop-opacity="0"/></radialGradient>
<linearGradient id="v" x1="0" y1="0" x2="0" y2="1"><stop offset=".72" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient><mask id="mk" maskUnits="userSpaceOnUse" x="0" y="0" width="{W}" height="{cut}"><rect width="{W}" height="{cut}" fill="url(#v)"/></mask>
<linearGradient id="gl" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#fff" stop-opacity=".1"/><stop offset=".3" stop-color="#fff" stop-opacity=".035"/><stop offset="1" stop-color="#fff" stop-opacity=".02"/></linearGradient><radialGradient id="ed" gradientUnits="userSpaceOnUse" cx="{sun[0]}" cy="{by}" r="{bw*.62:.0f}"><stop stop-color="{hot}" stop-opacity=".95"/><stop offset=".3" stop-color="{glow}" stop-opacity=".5"/><stop offset="1" stop-color="#fff" stop-opacity=".1"/></radialGradient><radialGradient id="hl" gradientUnits="userSpaceOnUse" cx="{sun[0]}" cy="{by}" r="{bw*.42:.0f}"><stop stop-color="{glow}" stop-opacity=".2"/><stop offset="1" stop-color="{glow}" stop-opacity="0"/></radialGradient></defs>
<g clip-path="url(#fr)"><rect width="{W}" height="{H}" fill="#000"/><g class="hand">{hand}</g><g mask="url(#mk)">{rise}</g>
<g class="sp"><g class="fk"><circle cx="{sx}" cy="{sy}" r="{95 if phone else 150}" fill="url(#q)"/><circle cx="{sx}" cy="{sy}" r="{17 if phone else 22}" fill="url(#g)"/></g></g><g class="tt">{title}</g>
<g class="fl"><circle r="{W if not phone else H*.8:.0f}" fill="url(#g)"/></g>
<g class="box"><rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="20" fill="#050506" fill-opacity=".6"/><rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="20" fill="url(#gl)"/><rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="20" fill="url(#hl)"/><rect x="{bx+.7}" y="{by+.7}" width="{bw-1.4}" height="{bh-1.4}" rx="19.3" fill="none" stroke="url(#ed)" stroke-width="1.4"/><g font-size="{fs}">{"".join(out)}</g></g>
<rect class="end" width="{W}" height="{H}" fill="#000"/></g></svg>'''


def button(label):
    w = round(len(label) * 9.4 + 44)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} 44" width="{w}" height="44" role="img" aria-label="{esc(label)}"><style>@font-face{{font-family:M;src:url(data:font/woff2;base64,{FONTS["mono"]}) format("woff2");font-weight:100 900}}</style><defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#fff" stop-opacity=".16"/><stop offset=".5" stop-color="#fff" stop-opacity=".03"/><stop offset="1" stop-color="#fff" stop-opacity=".07"/></linearGradient><linearGradient id="e" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#fff" stop-opacity=".75"/><stop offset=".45" stop-color="#fff" stop-opacity=".12"/><stop offset="1" stop-color="#fff" stop-opacity=".4"/></linearGradient></defs><rect x="1" y="1" width="{w-2}" height="42" rx="21" fill="#000"/><rect x="1" y="1" width="{w-2}" height="42" rx="21" fill="url(#g)"/><rect x="1.5" y="1.5" width="{w-3}" height="41" rx="20.5" fill="none" stroke="url(#e)" stroke-width="1.3"/><text x="{w/2}" y="27.6" text-anchor="middle" fill="#fff" font-size="15.5" font-weight="500" letter-spacing="-.3" font-family="M,Menlo,monospace">{esc(label)}</text></svg>'''


LINKS = [("live", "Move the sun", "https://www.vatsajoshi.in/light"), ("site", "Portfolio", "https://www.vatsajoshi.in"), ("brief", "Me in 20 seconds", "https://www.vatsajoshi.in/brief"), ("resume", "Resume", "https://www.vatsajoshi.in/assets/Vatsa_Joshi_Resume.pdf"), ("linkedin", "LinkedIn", "https://www.linkedin.com/in/vatsa-joshi")]

if __name__ == "__main__":
    if "--all" in sys.argv:
        for t in TIMES:
            for ph in (0, 1): (HERE.parent.parent / "c" / f"{t}{'-phone' if ph else ''}.svg").write_text(film(t, ph))
    (HERE / "film.svg").write_text(film(now(), False)); (HERE / "film-phone.svg").write_text(film(now(), True))
    for k, l, _ in LINKS: (HERE / f"btn-{k}.svg").write_text(button(l))
    nl = "\n"
    (HERE.parent / "README.md").write_text(f'''<a href="https://www.vatsajoshi.in/light">
<picture>
<source media="(max-width: 600px)" srcset="profile/film-phone.svg">
<img src="profile/film.svg" width="100%" alt="Vatsa Joshi. Let there be agents. You are Vatsa Joshi. 2x Founding Engineer. You own it end to end. If it breaks at night, it is yours. You do not demo. You deploy. You build the agent. Then you attack it. Begin.">
</picture>
</a>

<p align="center">
{nl.join(f'<a href="{u}"><img src="profile/btn-{k}.svg" height="40" alt="{l}"></a>' for k, l, u in LINKS)}
</p>
''')
