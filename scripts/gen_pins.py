#!/usr/bin/env python3
"""Render the first CI Media Marketing pin batch.

Writes one HTML file per pin into _pins/ , which must be served from the site
root so the self-hosted fonts and grain resolve. Layout archetypes rotate so no
two pins share a structure (CONTENT-STANDARDS §3).
"""
from __future__ import annotations

import html
import pathlib

OUT = pathlib.Path(__file__).resolve().parent.parent / "_pins"
OUT.mkdir(exist_ok=True)

PINS = [
    dict(slug="01-one-session", arch=True, board="Brand Photography Ideas", kicker="Brand photography",
         type="editorial", theme="stone", size=118,
         head="One session.<br><em>Nine crops.</em>",
         body="Shoot once for the pin, the feed, the product page, and the ad. Plan the crops before the shutter opens."),
    dict(slug="02-seven-frames", board="Brand Photography Ideas", kicker="Shot list",
         type="listicle", theme="ink", size=78,
         head="The seven frames<br>every product page needs",
         items=["Hero, shot wide", "Three-quarter angle", "One detail macro", "Scale, in the hand",
                "In use, unstyled", "Packaging, flat", "Texture, close"]),
    dict(slug="03-old-photos", board="Small Business Marketing Tips", kicker="Fix first",
         type="quote", theme="stone", size=104,
         head="New ads will not fix <em>old photographs.</em>",
         body="The cheapest conversion gain is usually a reshoot, not a bigger media budget."),
    dict(slug="04-before-ads", board="Small Business Marketing Tips", kicker="Before you spend",
         type="listicle", theme="paper", size=76,
         head="Five things to fix<br>before you buy ads",
         items=["One clear offer", "A page loading under two seconds", "Photographs from this year",
                "A form with four fields", "A way to measure it"]),
    dict(slug="05-cadence", board="Pinterest Marketing", kicker="Cadence",
         type="steps", theme="ink", size=84,
         head="Three to five pins a day.<br><em>One idea each.</em>",
         items=["One idea, never two", "Rotate the layout", "No design twice in a week"]),
    dict(slug="06-search", board="Pinterest Marketing", kicker="Search",
         type="quote", theme="paper", size=92,
         head="Pinterest is a search engine that happens to look like a scrapbook.",
         body="Write the titles people type, not the titles that sound clever."),
    dict(slug="07-above-fold", board="Website and Landing Pages", kicker="Above the fold",
         type="index", theme="stone", size=82,
         head="What belongs in<br>the first screen",
         items=["What it is", "Who it is for", "One action", "Proof that it works"]),
    dict(slug="08-speed", arch=True, board="Website and Landing Pages", kicker="Speed",
         type="editorial", theme="ink", size=112,
         head="The ad arrives<br><em>faster than the page.</em>",
         body="Every second of load time spends money you already paid to acquire."),
    dict(slug="09-shoot-day", board="Behind the Lens", kicker="Shoot day",
         type="steps", theme="paper", size=80,
         head="What a shoot day<br>actually looks like",
         items=["Brief and shot list", "Lighting test", "Hero frames", "Crop variants", "Contact sheet"]),
    dict(slug="10-outlasts", arch=True, board="Behind the Lens", kicker="Position",
         type="quote", theme="stone", size=96,
         head="The photograph outlasts the campaign it was made for.",
         body="Brand photography, content, advertising, and websites for small businesses."),
]

THEME = {
    "stone": ("#E9E3D8", "#111319", "rgba(17,19,25,.16)", "rgba(245,241,232,.86)"),
    "ink": ("#111319", "#F5F1E8", "rgba(245,241,232,.22)", "rgba(17,19,25,.86)"),
    "paper": ("#F5F1E8", "#111319", "rgba(17,19,25,.16)", "rgba(245,241,232,.86)"),
}

CSS = """
*{box-sizing:border-box}
html,body{margin:0;width:1000px;height:1500px;overflow:hidden}
@font-face{font-family:"Fraunces";src:url("/assets/fonts/fraunces-var.woff2") format("woff2");font-weight:300 700}
@font-face{font-family:"Fraunces";src:url("/assets/fonts/fraunces-italic-var.woff2") format("woff2");font-weight:300 700;font-style:italic}
@font-face{font-family:"Newsreader";src:url("/assets/fonts/newsreader-var.woff2") format("woff2");font-weight:300 600}
.pin{
  position:relative;width:1000px;height:1500px;padding:80px;
  display:grid;grid-template-rows:auto 1fr auto;
  background:var(--bg);color:var(--fg);
  font-family:"Newsreader",Georgia,serif;
}
.pin::after{
  content:"";position:absolute;inset:0;pointer-events:none;
  background-image:url("/assets/img/grain.png");background-size:140px 140px;
  opacity:.42;mix-blend-mode:multiply;
}
.brand{display:flex;align-items:center;gap:20px;font-size:15px;letter-spacing:.32em;text-transform:uppercase;opacity:.72}
.brand::before{content:"";width:40px;height:1px;background:var(--accent);flex:none}
.mid{display:flex;flex-direction:column;justify-content:center;gap:var(--midgap,34px);min-height:0}
h1{
  font-family:"Fraunces",Georgia,serif;font-weight:440;margin:0;
  font-variation-settings:"opsz" 144,"wght" 440;
  line-height:.94;letter-spacing:-.042em;text-wrap:balance;
}
h1 em{font-style:italic;font-weight:340;font-variation-settings:"opsz" 144,"wght" 340}
.body{font-size:31px;line-height:1.42;max-width:640px;opacity:.82;margin:0}
.foot{
  display:flex;justify-content:space-between;align-items:baseline;
  border-top:1px solid var(--line);padding-top:24px;
  font-size:14px;letter-spacing:.18em;text-transform:uppercase;opacity:.62;
}
/* listicle */
ol{list-style:none;margin:0;padding:0;border-top:1px solid var(--line)}
ol li{
  display:grid;grid-template-columns:64px 1fr;gap:18px;align-items:baseline;
  padding:22px 0;border-bottom:1px solid var(--line);
  font-size:35px;line-height:1.24;letter-spacing:-.01em;
}
ol li .n{font-family:"Fraunces",serif;font-size:22px;font-variation-settings:"opsz" 40,"wght" 500;
  color:var(--accent);font-variant-numeric:tabular-nums;letter-spacing:.04em}
/* steps */
.steps{display:flex;flex-direction:column;gap:26px}
.step{display:grid;grid-template-columns:120px 1fr;align-items:baseline;gap:20px;
  border-top:1px solid var(--line);padding-top:22px}
.step .n{font-family:"Fraunces",serif;font-size:64px;line-height:1;
  font-variation-settings:"opsz" 144,"wght" 300;color:var(--accent);letter-spacing:-.04em}
.step span{font-size:34px;line-height:1.26}
/* index */
.idx{display:flex;flex-direction:column;border-left:2px solid var(--accent);padding-left:38px}
.idx .row{display:flex;justify-content:space-between;align-items:baseline;gap:24px;
  padding:20px 0;border-bottom:1px solid var(--line);font-size:35px;line-height:1.22}
.idx .row:last-child{border-bottom:0}
.idx .row .r{font-family:"Fraunces",serif;font-size:19px;letter-spacing:.1em;color:var(--accent)}
/* quote */
.quote h1{font-size:inherit}
.rule{width:72px;height:2px;background:var(--accent)}
/* decorative arch */
.arch{position:absolute;right:-90px;bottom:-40px;width:560px;opacity:.16;pointer-events:none}
.arch path{fill:none;stroke:currentColor;stroke-width:1.4}
"""


ARCH = ('<svg class="arch" viewBox="0 0 340 460" preserveAspectRatio="xMidYMax meet" aria-hidden="true">'
        '<path d="M20 460V228C20 140 78 76 146 44c68 32 126 96 126 184v232"/>'
        '<path d="M60 460V240c0-62 40-102 86-120 46 18 86 58 86 120v220"/></svg>')

def render(p: dict) -> str:
    bg, fg, line, _ = THEME[p["theme"]]
    size = p["size"]
    cls = f"pin t-{p['type']}"

    if p["type"] == "listicle":
        mid = f'<h1 style="font-size:{size}px">{p["head"]}</h1><ol>' + "".join(
            f'<li><span class="n">{i:02d}</span><span>{html.escape(t)}</span></li>'
            for i, t in enumerate(p["items"], 1)) + "</ol>"
    elif p["type"] == "steps":
        mid = f'<h1 style="font-size:{size}px">{p["head"]}</h1><div class="steps">' + "".join(
            f'<div class="step"><span class="n">{i:02d}</span><span>{html.escape(t)}</span></div>'
            for i, t in enumerate(p["items"], 1)) + "</div>"
    elif p["type"] == "index":
        mid = f'<h1 style="font-size:{size}px">{p["head"]}</h1><div class="idx">' + "".join(
            f'<div class="row"><span>{html.escape(t)}</span><span class="r">{i:02d}</span></div>'
            for i, t in enumerate(p["items"], 1)) + "</div>"
    elif p["type"] == "quote":
        mid = ('<div class="rule"></div>'
               f'<h1 style="font-size:{size}px">{p["head"]}</h1>'
               f'<p class="body">{html.escape(p["body"])}</p>')
    else:  # editorial
        mid = (f'<h1 style="font-size:{size}px">{p["head"]}</h1>'
               f'<p class="body">{html.escape(p["body"])}</p>')

    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<title>{p['slug']}</title><style>{CSS}
.pin{{--bg:{bg};--fg:{fg};--line:{line};--accent:#A2401D;--midgap:{'46px' if p['type'] in ('listicle','steps','index') else '34px'}}}
</style></head><body>
<div class="{cls}">
  {ARCH if p.get('arch') else ''}
  <div class="brand">CI Media Marketing</div>
  <div class="mid">{mid}</div>
  <div class="foot"><span>{p['kicker']}</span><span>cimediamarketing</span></div>
</div>
</body></html>"""


if __name__ == "__main__":
    for p in PINS:
        f = OUT / f"{p['slug']}.html"
        f.write_text(render(p), encoding="utf-8")
        print("wrote", f.name)
