#!/usr/bin/env python3
"""Write the work page's cards from its one data file, or check that the page still matches it.

    python3 -I work/write-work.py            # writes the cards into work/index.html
    python3 -I work/write-work.py --check    # changes nothing; exits 1 if anything is out of step

The words are in work.json, beside this script; the page is index.html, beside it too. Everything between the two
marks is written here.

THE LIGHT SWITCH is one value in work.json: "photographs". It is false until the shop says yes.

    false   every card shows a drawing, made here from plain shapes: no maker's vehicle, no customer's design.
    true    a job that has photographs shows them; a job that has none keeps its drawing.

To turn it on, the shop's yes is written down first, in "yes": who said it, how, and the day. Then each picture goes in
work/photos/, gets a line in work/PROVENANCE.md, and an entry in its job's "photos":

    {"file": "photos/name.jpg", "thumb": "photos/name-small.jpg", "width": 1600, "height": 1200,
     "alt": "what the picture shows, said plainly", "credit": "Photo: who took it",
     "page": "https://taylordwraps.com/pages/portfolio", "day": "1 January 2027", "sha256": "..."}

"thumb" and "credit" may be left out. "page" is where the shop publishes the picture, or "sent by the shop"; "day" is
when it was read there or sent. A job may hold several; the card shows the first, the viewer shows them all.

To turn it off again, set the value back to false and run this: every card is a drawing again. The files are then still
in the repository, and the script says so, until they are taken out too.

It refuses:
  - any photograph at all, even an unused file, before the shop's yes is written down;
  - the switch on with no yes, or with no photograph;
  - a photograph without its page and day, or its line in PROVENANCE.md, or whose file is missing, over 700 KB, or not
    the file the sha256 names;
  - a photograph at another address: nothing here is fetched from anywhere else;
  - a kind the shop's own label for the job does not say;
  - words read on a page that is not the shop's, or with no day.
It uses only Python's standard library and never goes online: reading the shop's page is a person's job.
"""
import hashlib
import html
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlsplit

HERE = Path(__file__).resolve().parent
START = "<!-- work:start (written from work.json by write-work.py) -->"
END = "<!-- work:end -->"
CARD, CARD_END = "<!-- work-card (written from work/work.json by write-work.py) -->", "<!-- /work-card -->"
DAY = re.compile(r"^\d{1,2} [A-Z][a-z]+ \d{4}$")
problems = []
esc = lambda s: html.escape(s, quote=False)
att = lambda s: html.escape(s, quote=True)

# Plain bodies on a 640 by 300 stage, facing right. b: body, g: glass, w: wheels (x, y, radius), x: anything extra.
SHAPES = {
    "van": dict(
        b="M52 238Q44 238 44 228L44 96Q44 70 70 68L410 64Q438 64 452 80L520 150Q586 160 598 182L604 222Q606 238 590 238Z",
        g="M418 82H446Q452 82 456 88L506 148H418Z", w=[(150, 244, 36), (496, 244, 36)],
        x='<path d="M412 76V224M262 70V224" class="seam"/>'),
    "foodtruck": dict(
        b="M50 238Q38 238 38 226V62Q38 48 52 48H470Q486 48 492 62L516 142L574 152Q592 156 594 174L598 224Q598 238 586 238Z",
        g="M428 76H474Q482 76 485 84L504 142H428Z", w=[(146, 244, 36), (500, 244, 36)],
        x='<path d="M120 86H330V152H120Z" class="hatch"/><path d="M106 86L344 86L330 66H120Z" class="awning"/><path d="M412 60V224" class="seam"/>'),
    "suv": dict(
        b="M56 236Q44 236 44 222V146Q48 92 88 86H336Q356 86 368 100L408 148L556 160Q592 166 596 190L598 222Q598 236 584 236Z",
        g="M96 104H214V148H76Q78 112 96 104ZM228 104H332Q346 104 354 114L382 148H228Z", w=[(146, 240, 40), (494, 240, 40)],
        x='<path d="M221 100V226M392 152V226" class="seam"/>'),
    "pickup": dict(
        b="M50 236Q38 236 38 224V160Q38 150 48 150H238L252 98Q256 84 272 84H388Q402 84 410 94L450 146L566 158Q592 162 596 184L600 224Q600 236 588 236Z",
        g="M270 102H324V146H258ZM338 102H384Q392 102 398 110L424 146H338Z", w=[(140, 240, 40), (500, 240, 40)],
        x='<path d="M238 152V226M331 100V226M434 150V226" class="seam"/>'),
    "bigrig": dict(
        b="M34 208Q26 208 26 200V54Q26 46 34 46H352Q360 46 360 54V200Q360 208 352 208ZM384 236V72Q384 60 396 60H464Q476 60 482 70L506 136L588 148Q606 152 608 170L612 224Q612 236 600 236Z",
        g="M424 82H458Q465 82 468 89L486 136H424Z", w=[(92, 250, 28), (156, 250, 28), (400, 248, 32), (556, 248, 32)],
        x='<path d="M40 208H384V224H40Z" class="hitch"/><path d="M414 74V224" class="seam"/>'),
    "boat": dict(
        b="M44 140L330 134Q360 104 404 108L432 134Q540 134 618 116Q584 184 494 206H104Q58 200 44 140Z",
        g="M344 132Q366 114 398 116L416 133Z", w=[(204, 256, 20), (256, 256, 20), (308, 256, 20)],
        x='<path d="M80 226H560L590 240M150 206V228M400 206V228" class="rail"/>'),
    "coupe": dict(
        b="M50 230Q34 230 34 212Q34 176 62 166L132 156Q196 104 276 100H346Q402 104 452 152L560 166Q602 174 606 210Q608 230 590 230Z",
        g="M160 156Q214 118 272 116V154ZM286 116H342Q386 120 424 154H286Z", w=[(148, 238, 38), (498, 238, 38)],
        x='<path d="M279 114V220M430 156V218" class="seam"/>'),
    "artboard": dict(
        b="M320 46L339 64L363 56L372 80L398 84L396 110L417 124L404 146L417 168L396 182L398 208L372 212L363 236L339 228L320 246L301 228L277 236L268 212L242 208L244 182L223 168L236 146L223 124L244 110L242 84L268 80L277 56L301 64Z",
        g="", w=[], x='<path d="M120 40V66M107 53H133M520 40V66M507 53H533M120 234V260M107 247H133M520 234V260M507 247H533" class="crop"/>'),
}
# The films: the shop's three tones, cut in a plain way. None is a customer's design.
FILMS = {"plain", "dots", "strips", "bands", "chevrons", "waves", "grid"}

DEFS = """<svg class="work-defs" width="0" height="0" aria-hidden="true" focusable="false"><defs>
  <linearGradient id="film" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#a855f7"/><stop offset=".55" stop-color="#ec4899"/><stop offset="1" stop-color="#be185d"/></linearGradient>
  <linearGradient id="gloss" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".42"/><stop offset=".38" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".26"/></linearGradient>
  <pattern id="cut-dots" width="26" height="26" patternUnits="userSpaceOnUse"><circle cx="7" cy="7" r="5" fill="#2dd4bf"/><circle cx="20" cy="20" r="3" fill="#fce7f3"/></pattern>
  <pattern id="cut-strips" width="110" height="40" patternUnits="userSpaceOnUse" patternTransform="skewX(-28)"><path d="M0 0H22V40H0Z" fill="#2dd4bf"/><path d="M30 0H36V40H30Z" fill="#fce7f3"/></pattern>
  <pattern id="cut-bands" width="640" height="300" patternUnits="userSpaceOnUse"><path d="M0 206Q240 214 380 160T640 120V150Q520 168 420 204T0 232Z" fill="#2dd4bf"/><path d="M0 194Q240 200 372 148T640 108V113Q520 128 392 156T0 201Z" fill="#fce7f3"/></pattern>
  <pattern id="cut-chevrons" width="84" height="80" patternUnits="userSpaceOnUse"><path d="M0 0H20L48 40L20 80H0L28 40Z" fill="#2dd4bf"/></pattern>
  <pattern id="cut-waves" width="160" height="60" patternUnits="userSpaceOnUse"><path d="M0 30Q40 0 80 30T160 30V44Q120 74 80 44T0 44Z" fill="#2dd4bf"/></pattern>
  <pattern id="cut-grid" width="28" height="28" patternUnits="userSpaceOnUse"><path d="M0 0H28M0 0V28" stroke="#fce7f3" stroke-width="2" fill="none"/></pattern>
</defs></svg>"""


def drawing(job):
    s = SHAPES[job["shape"]]
    wheels = "".join(f'<circle cx="{x}" cy="{y}" r="{r}" class="tyre"/><circle cx="{x}" cy="{y}" r="{round(r * .54)}" class="rim"/>' for x, y, r in s["w"])
    over = s["x"] + (f'<path d="{s["g"]}" class="glass"/>' if s["g"] else "") + wheels
    cut = "" if job["film"] == "plain" else f'<path d="{s["b"]}" fill="url(#cut-{job["film"]})"/>'
    tag = 'viewBox="0 0 640 300" aria-hidden="true" focusable="false"'
    return (f'<span class="rig"><svg class="bare" {tag}><path d="M0 252H640V300H0Z" class="ground"/><path d="{s["b"]}" class="primer"/>{over}</svg>'
            f'<svg class="laid" {tag}><path d="{s["b"]}" fill="url(#film)"/>{cut}<path d="{s["b"]}" fill="url(#gloss)"/>{over}</svg></span>')


PROVENANCE = (HERE / "PROVENANCE.md").read_text(encoding="utf-8")


def check_switch(d):
    """The switch, the shop's yes, and what is in the folder must agree."""
    on, yes = d["photographs"], d["yes"]
    said = bool(yes.get("who") and yes.get("how") and DAY.match(yes.get("day", "")))
    files = [f.name for f in (HERE / "photos").glob("*")] if (HERE / "photos").is_dir() else []
    listed = sum(len(j["photos"]) for j in d["jobs"])
    if on is not True and on is not False:
        problems.append('photographs: the switch is true or false, nothing else.')
    if (files or listed) and not said:
        problems.append("photographs: a picture of the shop's is here, and the shop's yes is not written down (yes: who, how, day).")
    if on and not said:
        problems.append("photographs: the switch is on, and the shop's yes is not written down (yes: who, how, day).")
    if on and not listed:
        problems.append("photographs: the switch is on, and no job has a photograph.")
    if files and not on:
        print(f"write-work: NOTE. The switch is off, and {len(files)} files are still in work/photos/. Anyone can still open them there.")


def check_photo(p, where):
    if not p.get("page") or not DAY.match(p.get("day", "")):
        problems.append(f"{where}: does not say where the shop publishes it, or that the shop sent it, and the day (page, day).")
    if p.get("file") and p["file"] not in PROVENANCE:
        problems.append(f"{where}: {p['file']} has no line in work/PROVENANCE.md.")
    for key in ("file", "alt", "width", "height", "sha256"):
        if not p.get(key):
            problems.append(f"{where}: {key} is missing.")
    for key in ("file", "thumb"):
        name = p.get(key)
        if not name:
            continue
        f = HERE / name
        if "//" in name or not name.startswith("photos/") or ".." in name:
            problems.append(f"{where}: {name} is not a file in work/photos/.")
        elif not f.is_file():
            problems.append(f"{where}: {name} is not there.")
        elif f.stat().st_size > 700_000:
            problems.append(f"{where}: {name} is over 700 KB. Make it web size first.")
        elif key == "file" and hashlib.sha256(f.read_bytes()).hexdigest() != p.get("sha256"):
            problems.append(f"{where}: {name} is not the file the sha256 names.")


def photo(p, small):
    src = p.get("thumb", p.get("file", "")) if small else p.get("file", "")
    return (f'<img src="/work/{att(src)}" alt="{att(p.get("alt", ""))}" width="{int(p.get("width") or 0)}" height="{int(p.get("height") or 0)}" '
            f'loading="lazy" decoding="async">')


def words(d):
    check_switch(d)
    on = d["photographs"] is True
    say = d["words"]["on" if on else "off"]
    owned = [urlsplit(p).netloc for p in d["owner_pages"]]
    r = d["read"]
    if urlsplit(r["page"]).netloc not in owned or not DAY.match(r["day"]):
        problems.append("read: the page is not the shop's own, or there is no day.")
    kinds = {k["id"]: k["name"] for k in d["kinds"]}
    used = {k for j in d["jobs"] for k in j["kinds"]}
    for k in kinds:
        if k not in used:
            problems.append(f"kinds: no job is {k}, so its button would show an empty page.")
    if len({j["id"] for j in d["jobs"]}) != len(d["jobs"]):
        problems.append("jobs: two share one id.")
    n = len(d["jobs"])
    out = [START, DEFS,
           f'  <p class="kicker">“{esc(d["quote"])}”</p>',
           f'  <h1>{esc(d["title"])}</h1>',
           f'  <p class="lede">{esc(say["lead"])}</p>',
           '  <div class="work-kinds" role="group" aria-label="Kinds of work" hidden>',
           f'    <button type="button" data-kind="" aria-pressed="true">Everything <span>{n}</span></button>']
    for k, name in kinds.items():
        c = sum(k in j["kinds"] for j in d["jobs"])
        out.append(f'    <button type="button" data-kind="{att(k)}" aria-pressed="false">{esc(name)} <span>{c}</span></button>')
    out += ["  </div>", '  <p class="sr" role="status" data-work-status></p>', '  <ul class="work-wall">']
    for j in d["jobs"]:
        where = f'jobs, {j["id"]}'
        if j["shape"] not in SHAPES or j["film"] not in FILMS:
            problems.append(f"{where}: no such shape or film.")
            continue
        for k in j["kinds"]:
            if kinds.get(k, "?").lower() not in j["label"].lower():
                problems.append(f'{where}: the shop\'s label ("{j["label"]}") does not say {k}.')
        photos = j["photos"] if on else []
        for i, p in enumerate(j["photos"]):
            check_photo(p, f"{where}, photograph {i + 1}")
        picture = photo(photos[0], True) if photos else drawing(j)
        out.append(f'    <li class="work-job" id="{att(j["id"])}" data-kinds="{att(" ".join(j["kinds"]))}">')
        out.append(f'      <button type="button" class="work-open" aria-label="Open the {"photographs" if photos else "drawing"}: {att(j["title"])}">{picture}</button>')
        out.append(f'      <h2 class="work-title">{esc(j["title"])}</h2>')
        out.append(f'      <p class="work-label">{esc(j["label"])}</p>')
        out.append(f'      <a class="work-go" href="{att(r["page"] + j["at"])}">See it on the shop\'s page<span class="sr">: {esc(j["title"])}</span></a>')
        if photos:
            figs = "".join(f'<figure>{photo(p, False)}<figcaption>{esc(p.get("credit") or "Photograph: Taylor'd Wraps")}</figcaption></figure>' for p in photos)
            out.append(f"      <template>{figs}</template>")
        out.append("    </li>")
    out += ["  </ul>",
            f'  <p class="work-kept">{esc(say["kept"])}</p>',
            f'  <p class="muted">Names and kinds read on <a href="{att(r["page"])}">{esc(r["name"])}</a>, {esc(r["day"])}. {esc(d["foot"])}</p>',
            "  " + END]
    return "\n".join(out)


def main():
    data = json.loads((HERE / "work.json").read_text(encoding="utf-8"))
    page = HERE / "index.html"
    old = page.read_text(encoding="utf-8")
    if old.count(START) != 1 or old.count(END) != 1:
        sys.exit("write-work: index.html does not hold the two marks, once each.")
    say = data["words"]["on" if data["photographs"] is True else "off"]
    new = old[: old.index(START)] + words(data) + old[old.index(END) + len(END):]
    new, n = re.subn(r'(<meta (?:name|property)="(?:og:)?description" content=")[^"]*', lambda m: m.group(1) + att(say["description"]).replace("&#x27;", "'"), new)
    if n != 2:
        problems.append("index.html does not hold its two descriptions.")
    front = HERE.parent / "index.html"
    old_front = front.read_text(encoding="utf-8")
    if old_front.count(CARD) != 1 or old_front.count(CARD_END) != 1:
        sys.exit("write-work: the home page does not hold the two card marks, once each.")
    new_front = old_front[: old_front.index(CARD)] + CARD + f'<p>{esc(say["card"])}</p>' + old_front[old_front.index(CARD_END):]
    if "--check" in sys.argv and (new != old or new_front != old_front):
        problems.append("work/index.html or the home page's card is out of step with work.json. Run: python3 -I work/write-work.py")
    if problems:
        sys.exit("write-work: nothing was written.\n  - " + "\n  - ".join(problems))
    if "--check" not in sys.argv:
        page.write_text(new, encoding="utf-8")
        front.write_text(new_front, encoding="utf-8")
    shown = sum(len(j["photos"]) for j in data["jobs"]) if data["photographs"] else 0
    print(f"write-work: ok. {len(data['jobs'])} jobs, {len(data['kinds'])} kinds. The switch is {'ON' if data['photographs'] else 'off'}: {shown} photographs shown.")


main()
