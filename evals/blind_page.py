#!/usr/bin/env python3
"""Build a blind reading test from finished voice_test.py runs: python3 evals/blind_page.py OUT.html DIR [DIR..]

12 randomly drawn pairs, plain prompt against draft.py with voice samples, in random order. The page runs offline.
"""
import json, random, sys
from pathlib import Path

R, pool = random.Random(7), []
for d in map(Path, sys.argv[2:]):
    plain, voice = (json.loads((d / f"{a}.json").read_text()) for a in ("plain", "voice"))
    pool += zip(plain, voice)
pairs = [[["plain", p], ["voice", v]] for p, v in R.sample(pool, 12)]
sides = [0, 1] * 6  # each version is on the left six times
R.shuffle(sides)
for p, swap in zip(pairs, sides):
    if swap:
        p.reverse()
data = json.dumps(pairs, ensure_ascii=False).replace("<", "\\u003c")
Path(sys.argv[1]).write_text("""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Which would you rather read?</title><style>
:root{color-scheme:light dark}body{font:17px/1.6 system-ui;max-width:1000px;margin:0 auto;padding:24px}
#p{display:grid;grid-template-columns:repeat(auto-fit,minmax(290px,1fr));gap:20px}
.c{border:1px solid #8888;border-radius:8px;padding:18px;display:flex;flex-direction:column}.t{white-space:pre-wrap;flex:1}
button{font:inherit;padding:10px 16px;margin-top:16px;border-radius:6px;border:1px solid #888;cursor:pointer}
button:focus-visible{outline:3px solid #48f}</style>
<h1>Which would you rather read?</h1><p id="n" aria-live="polite"></p><main id="p"></main><button id="s">Can't choose</button>
<script>const D=""" + data + """;let i=0,w={plain:0,voice:0,tie:0};const $=x=>document.getElementById(x);
function pick(k){w[k]++;i++;draw()}
function draw(){$("p").replaceChildren();if(i==D.length){$("s").hidden=true;
$("n").textContent=`With the tool: ${w.voice}. Plain prompt: ${w.plain}. No choice: ${w.tie}. With 12 pairs, 10 or more one way is unlikely to be luck.`;return}
$("n").textContent=`Pair ${i+1} of ${D.length}. Both were written from the same notes, as forum comments.`;
D[i].forEach(([k,t],j)=>{const c=document.createElement("div"),x=document.createElement("div"),b=document.createElement("button");
c.className="c";x.className="t";x.textContent=t;b.textContent="I'd rather read "+"AB"[j];b.onclick=()=>pick(k);c.append(x,b);$("p").append(c)});scrollTo(0,0)}
$("s").onclick=()=>pick("tie");draw()</script></html>""", encoding="utf-8")
