"""Draws the top of Vatsa Joshi's GitHub profile.

A chrome hand steals the dot off the i in Joshi, plays with it, flicks it down
my name, and it lands back where it belongs. Below it the same spark does the
day job: it acts, it finds, it survives. The frames in art/ come from a real-time
3D scene; this file cuts them into SVGs that CSS plays, one for dark GitHub and
one for light. The colour follows the time of day where I am, and what the hand
says depends on how much I have been shipping. Standard library only.

python profile/build.py            draw it for now
python profile/build.py --time dusk --mood busy
"""
import datetime as dt, json, os, sys, urllib.request
from pathlib import Path

HERE = Path(__file__).parent
USER = "Vatsa10"
F = json.loads((HERE / "font.json").read_text())
T = 9.0
INK = {"dark": dict(card="#000", fg="#f0f6fc", soft="#9198a1", edge="#3d444d", chip="#12161c", say="#f0f6fc", sayink="#0d1117"),
       "light": dict(card="#fff", fg="#1f2328", soft="#59636e", edge="#d1d9e0", chip="#f6f8fa", say="#1f2328", sayink="#fff")}
# the frames are lit in ember; every other hour is that one colour, turned
ACCENT = {"dark": {"dusk": (1, .35, .24), "dawn": (1, .64, .28), "day": (.42, .68, 1), "night": (.62, .5, 1)},
          "light": {"dusk": (.85, .17, .09), "dawn": (.80, .42, .02), "day": (.03, .41, .85), "night": (.43, .25, .79)}}
SAYS = {"fresh": "just pushed. still warm.", "busy": "shipping. do not disturb.", "steady": "still shipping.", "quiet": "quiet day. suspicious."}
PANELS = [("It acts.", "Agents that call the tools, wait for a yes, and finish the job."),
          ("It finds.", "Retrieval that pulls the one page that matters, and cites it."),
          ("It survives.", "I attack my own agents before anyone else gets the chance.")]


def now():
    h = (dt.datetime.now(dt.timezone.utc) + dt.timedelta(hours=5, minutes=30)).hour
    return "dawn" if 5 <= h < 10 else "day" if 10 <= h < 17 else "dusk" if 17 <= h < 21 else "night"


def mood():
    """Did I push in the last hour? If not, how do the last two days compare with my usual? Falls back to steady."""
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        return "steady"
    q = "query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{weeks{contributionDays{contributionCount}}}}}}"
    try:
        req = urllib.request.Request(f"https://api.github.com/users/{USER}/events/public", headers={"Authorization": "Bearer " + token, "User-Agent": USER})
        pushed = [dt.datetime.fromisoformat(e["created_at"].replace("Z", "+00:00")) for e in json.load(urllib.request.urlopen(req, timeout=30)) if e["type"] == "PushEvent"]
        if pushed and dt.datetime.now(dt.timezone.utc) - max(pushed) < dt.timedelta(hours=1):
            return "fresh"
        req = urllib.request.Request("https://api.github.com/graphql", json.dumps({"query": q, "variables": {"u": USER}}).encode(), {"Authorization": "Bearer " + token, "User-Agent": USER})
        cal = json.load(urllib.request.urlopen(req, timeout=30))["data"]["user"]["contributionsCollection"]["contributionCalendar"]
        days = [d["contributionCount"] for w in cal["weeks"] for d in w["contributionDays"]]
        recent, usual = max(days[-2:]), sorted(days)[len(days) // 2]
        return "quiet" if recent == 0 else "busy" if recent > usual else "steady"
    except Exception as e:                # a bad reply should not blank the profile
        print("no mood today:", type(e).__name__)
        return "steady"


def esc(s): return s.replace("&", "&amp;").replace("<", "&lt;")
def wide(s, size, w=400): return sum(F["w"][str(w)].get(c, .55) for c in s) * size
def hexc(c): return "#" + "".join(f"{round(v * 255):02x}" for v in c)


def wrap(s, size, room):
    out, line = [], ""
    for word in s.split():
        if line and wide(line + " " + word, size) > room: out.append(line); line = word
        else: line = (line + " " + word).strip()
    return out + [line]


def turn(mode, time):
    """A colour matrix that keeps greys grey and carries ember to the hour's accent."""
    if time == "dusk": return "", ""
    def basis(a):
        w = (1, 1, 1); c = (a[2] - a[1], a[0] - a[2], a[1] - a[0]); return [[w[i], a[i], c[i]] for i in range(3)]
    A, B = basis(ACCENT[mode]["dusk"]), basis(ACCENT[mode][time])
    d = sum(A[0][i] * (A[1][(i + 1) % 3] * A[2][(i + 2) % 3] - A[1][(i + 2) % 3] * A[2][(i + 1) % 3]) for i in range(3))
    I = [[(A[(j + 1) % 3][(i + 1) % 3] * A[(j + 2) % 3][(i + 2) % 3] - A[(j + 1) % 3][(i + 2) % 3] * A[(j + 2) % 3][(i + 1) % 3]) / d for j in range(3)] for i in range(3)]
    M = [[sum(B[i][k] * I[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
    v = " ".join(" ".join(f"{x:.4f}" for x in r) + " 0 0" for r in M) + " 0 0 0 1 0"
    return f'<filter id="hue" x="0" y="0" width="1" height="1" color-interpolation-filters="sRGB"><feColorMatrix values="{v}"/></filter>', ' filter="url(#hue)"'


def reel(name, mode, key, times, period, w, h, x, y, still, hue):
    """A strip of frames behind a window, stepped by one animation."""
    art = json.loads((HERE / "art" / f"{mode}-{key}.json").read_text())
    steps = "".join(f"{t / period * 100:.3f}%{{transform:translateY({-i * (h + 12)}px)}}" for i, t in enumerate(times))
    css = f".{name}{{transform:translateY({-still * (h + 12)}px);animation:{name} {period}s step-end infinite}}@keyframes {name}{{{steps}}}"
    imgs = "".join(f'<image y="{i * (h + 12)}" width="{w}" height="{h}" href="data:image/webp;base64,{a}"/>' for i, a in enumerate(art))
    return css, f'<svg x="{x}" y="{y}" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><g{hue}><g class="{name}">{imgs}</g></g></svg>'


def shell(W, H, mode, title, desc, css, defs, body):
    c = INK[mode]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="t d"><title id="t">{esc(title)}</title><desc id="d">{esc(desc)}</desc><style>@font-face{{font-family:G;src:url(data:font/woff2;base64,{F["font"]}) format("woff2");font-weight:100 900}}text{{font-family:G,-apple-system,"Segoe UI",Helvetica,Arial,sans-serif;fill:{c["fg"]}}}.s{{fill:{c["soft"]}}}{css}@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style><defs>{defs}</defs>{body}</svg>'''


def hero(mode, phone, time, feel):
    c, times = INK[mode], json.loads((HERE / "art" / f"time-{'p' if phone else 'd'}.json").read_text())
    W, H, fh = (720, 740, 452) if phone else (1280, 486, 336)
    defs, hue = turn(mode, time)
    css, film = reel("f", mode, "p" if phone else "d", times, T, W, fh, 0, 0, len(times) - 6, hue)
    defs += f'<clipPath id="r"><rect width="{W}" height="{H}" rx="{26 if phone else 20}"/></clipPath>'
    out = [f'<g clip-path="url(#r)"><rect width="{W}" height="{H}" fill="{c["card"]}"/>{film}</g>']
    x, y, size, cs = (40, 526, 40, 27) if phone else (58, 392, 30, 22)
    role = "2x Founding Engineer"
    out.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="600">{role}</text>')
    if phone: cx, cy = x, y + 26
    else:
        cx = x + wide(role, size, 600) + 12; out.append(f'<text x="{cx:.1f}" y="{y}" class="s" font-size="24">at</text>'); cx += wide("at", 24) + 13; cy = y - 29
    for name in ("Optivus Technologies", "Starborn"):
        w = wide(name, cs, 500) + cs * 1.5; h = cs * 1.86
        out.append(f'<rect x="{cx:.1f}" y="{cy}" width="{w:.1f}" height="{h:.1f}" rx="{h/2:.1f}" fill="{c["chip"]}" stroke="{c["edge"]}"/><text x="{cx + cs*.75:.1f}" y="{cy + h*.67:.1f}" font-size="{cs}" font-weight="500">{name}</text>'); cx += w + 10
    fields = "agents, retrieval, document AI, and the evals that try to break them"
    for i, l in enumerate(wrap(fields, 29, W - 80) if phone else [fields]):
        out.append(f'<text x="{x}" y="{(y + 122 + i * 38) if phone else y + 48}" class="s" font-size="{29 if phone else 23}">{l}</text>')
    # what the hand has to say: one line a loop, from the landing to the next flick
    says = [SAYS[feel], "it works. i checked.", "go ahead. break it.", "it broke at night? that's mine.", "let there be agents."]
    n, P, fs = len(says), T * len(says), 29 if phone else 23
    for i, s in enumerate(says):
        w, h = wide(s, fs, 500) + fs * 1.5, fs * 2; a, z = (i * T + (0 if i == 0 else -1.75)), i * T + 4.55
        if phone: bx, by, ox, oy, tail = 40, 96, 40 + w, 96 + h / 2, f"M{40+w-3:.1f} {96+h/2-9:.1f}l17 9l-17 9z"
        else: bx, by, ox, oy, tail = 1226 - w, 356, 1150, 344, "M1138 358l12 -14l12 14z"
        k = [(0, 1 if i == 0 else 0)] + ([] if i == 0 else [(a, 0), (a + .22, 1.06), (a + .34, 1)]) + [(z, 1), (z + .16, 0)] + ([(P - 1.75, 0), (P - 1.53, 1.06), (P - 1.41, 1)] if i == 0 else [])
        css += f".b{i}{{transform-origin:{ox:.1f}px {oy:.1f}px;transform:scale({int(i == 0)});animation:b{i} {P}s ease-out infinite}}@keyframes b{i}{{" + "".join(f"{t/P*100:.3f}%{{transform:scale({v})}}" for t, v in k) + f"100%{{transform:scale({k[-1][1]})}}}}"
        out.append(f'<g class="b{i}"><rect x="{bx:.1f}" y="{by}" width="{w:.1f}" height="{h}" rx="{h/2}" fill="{c["say"]}"/><path d="{tail}" fill="{c["say"]}"/><text x="{bx + fs*.75:.1f}" y="{by + h*.645:.1f}" font-size="{fs}" font-weight="500" style="fill:{c["sayink"]}">{esc(s)}</text></g>')
    out.append(f'<rect x=".75" y=".75" width="{W-1.5}" height="{H-1.5}" rx="{25 if phone else 19}" fill="none" stroke="{c["edge"]}" stroke-width="1.5"/>')
    return shell(W, H, mode, "Vatsa Joshi. 2x Founding Engineer.", f"A chrome hand steals the dot off the i in Joshi, spins it on a finger, flicks it across the name, and it lands back in place. 2x Founding Engineer at Optivus Technologies and Starborn: {fields}.", css, defs, "".join(out))


def job(mode, phone, time):
    c, times = INK[mode], json.loads((HERE / "art" / "time-t.json").read_text())
    defs, hue = turn(mode, time); css, out = "", []
    W, H = (720, 846) if phone else (1280, 416)
    for i, (title, line) in enumerate(PANELS):
        if phone: x, y, w, h, fw, fh, fx, fy, tx, ty, ts, bs = 0, i * 287, 720, 272, 384, 240, 8, 16, 404, 0, 38, 27
        else: x, y, w, h, fw, fh, fx, fy, tx, ty, ts, bs = i * 433, 0, 414, 416, 400, 250, 7, 14, 28, 306, 30, 22
        st, film = reel(f"p{i}", mode, f"t{i}", times, 5, fw, fh, x + fx, y + fy, (52, 44, 14)[i], hue)
        css += st; rows = wrap(line, bs, (w - tx - 24)); lh = bs * 1.36
        if phone: ty = (h - (ts + len(rows) * lh)) / 2 + ts * .8
        defs += f'<clipPath id="c{i}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{26 if phone else 20}"/></clipPath>'
        out.append(f'<g clip-path="url(#c{i})"><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c["card"]}"/>{film}</g><rect x="{x+.75}" y="{y+.75}" width="{w-1.5}" height="{h-1.5}" rx="{25 if phone else 19}" fill="none" stroke="{c["edge"]}" stroke-width="1.5"/><text x="{x+tx}" y="{y+ty:.1f}" font-size="{ts}" font-weight="600">{title}</text>' + "".join(f'<text x="{x+tx}" y="{y+ty+ts*.35+(j+1)*lh:.1f}" class="s" font-size="{bs}">{esc(r)}</text>' for j, r in enumerate(rows)))
    return shell(W, H, mode, "What I build", " ".join(f"{a} {b}" for a, b in PANELS), css, defs, "".join(out))


if __name__ == "__main__":
    arg = lambda k, d: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d()
    time, feel = arg("--time", now), arg("--mood", mood)
    for mode in INK:
        for ph, tag in ((False, ""), (True, "-phone")):
            (HERE / f"hero-{mode}{tag}.svg").write_text(hero(mode, ph, time, feel))
            (HERE / f"job-{mode}{tag}.svg").write_text(job(mode, ph, time))
    print(time, feel)
