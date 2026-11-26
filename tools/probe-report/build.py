#!/usr/bin/env python3
"""Build the self-contained probing-guide report from steps.json.

Usage (from the repo root): python3 tools/probe-report/build.py [out.html]
Default output: report-<today>-mainboard-probing.html in the repo root (gitignored).
Images are downscaled with ImageMagick if `magick` is on PATH, else embedded as-is.
Marks use percent coordinates (x, y, r) of the image, so any resolution works.
"""
import base64, datetime, html, json, os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))


def img_data(path):
    src = os.path.join(ROOT, path)
    magick = shutil.which("magick")
    if magick:
        with tempfile.NamedTemporaryFile(suffix=".jpg") as t:
            subprocess.run([magick, src, "-auto-orient", "-resize", "1600x1600>",
                            "-quality", "80", t.name], check=True)
            raw = open(t.name, "rb").read()
    else:
        raw = open(src, "rb").read()
    return "data:image/jpeg;base64," + base64.b64encode(raw).decode()


def figure(img, marks, w=4, h=3):
    # viewBox 100 x (100*h/w); marks in percent of width/height
    vh = 100 * h / w
    out = [f'<svg viewBox="0 0 100 {vh:.2f}" class="fig"><image href="{img["data"]}" width="100" height="{vh:.2f}"/>']
    for m in marks:
        cx, cy, r = m["x"], m["y"] * vh / 100, m.get("r", 3)
        out.append(f'<circle cx="{cx}" cy="{cy:.2f}" r="{r}" class="mk"/>')
        out.append(f'<text x="{cx + r + 0.8}" y="{cy + 1:.2f}" class="lb">{html.escape(m["label"])}</text>')
    out.append("</svg>")
    return "".join(out)


def main():
    d = json.load(open(os.path.join(HERE, "steps.json")))
    imgs = {}
    for k, v in d["images"].items():
        imgs[k] = dict(v, data=img_data(v["src"]))
        # portrait photos are 3:4
        imgs[k]["ratio"] = (3, 4) if "closeup" in v["src"] else (4, 3)
    parts = []
    for s in d["steps"]:
        body = [f'<section id="{s["id"]}"><h2><label><input type="checkbox" data-k="{s["id"]}:done"> {html.escape(s["title"])}</label></h2>',
                f'<p>{html.escape(s["text"])}</p>']
        if s.get("image"):
            im = imgs[s["image"]]
            body.append(figure(im, s.get("marks", []), *im["ratio"]))
            body.append(f'<p class="cap">{html.escape(im["caption"])} — {html.escape(im["src"])}</p>')
        for i, f in enumerate(s.get("fields", [])):
            body.append(f'<div class="fld"><span>{html.escape(f)}</span><input type="text" data-k="{s["id"]}:{i}"></div>')
        body.append("</section>")
        parts.append("".join(body))
    today = datetime.date.today().isoformat()
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, f"report-{today}-mainboard-probing.html")
    page = f"""<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Main board probing</title><style>
:root{{--bg:#fff;--fg:#1a1a1a;--mut:#666;--card:#f4f4f4;--acc:#e0301e}}
@media (prefers-color-scheme:dark){{:root{{--bg:#141414;--fg:#eee;--mut:#999;--card:#222;--acc:#ff5a47}}}}
body{{background:var(--bg);color:var(--fg);font:16px/1.5 system-ui,sans-serif;margin:0 auto;max-width:960px;padding:16px}}
section{{background:var(--card);border-radius:8px;padding:12px 16px;margin:16px 0}}
h2{{font-size:1.1em;margin:4px 0}} .cap{{color:var(--mut);font-size:.85em}}
.fig{{width:100%;height:auto;display:block;border-radius:6px}}
.mk{{fill:none;stroke:var(--acc);stroke-width:.6}} .lb{{fill:#fff;stroke:#000;stroke-width:.25;paint-order:stroke;font:bold 2.4px sans-serif}}
.fld{{display:flex;gap:8px;align-items:center;margin:6px 0}} .fld span{{min-width:14em}} .fld input{{flex:1;padding:4px;background:var(--bg);color:var(--fg);border:1px solid var(--mut);border-radius:4px}}
button{{padding:6px 12px}} pre{{white-space:pre-wrap;background:var(--card);padding:8px}}
</style></head><body><h1>{html.escape(d["title"])}</h1><p>{html.escape(d["intro"])}</p>
{''.join(parts)}
<section><button id="cp">Copy all readings</button><pre id="out"></pre></section>
<script>
const K='probe-report:';
document.querySelectorAll('[data-k]').forEach(e=>{{let v=null;try{{v=localStorage.getItem(K+e.dataset.k)}}catch(_){{}}
if(v!==null){{if(e.type==='checkbox')e.checked=v==='1';else e.value=v}}
e.addEventListener('input',()=>{{try{{localStorage.setItem(K+e.dataset.k,e.type==='checkbox'?(e.checked?'1':'0'):e.value)}}catch(_){{}}}})}});
document.getElementById('cp').onclick=()=>{{let t=[];document.querySelectorAll('section').forEach(s=>{{const h=s.querySelector('h2');if(!h)return;
const c=s.querySelector('input[type=checkbox]');t.push((c&&c.checked?'[x] ':'[ ] ')+h.textContent.trim());
s.querySelectorAll('.fld').forEach(f=>t.push('  '+f.querySelector('span').textContent+': '+f.querySelector('input').value))}});
const s=t.join('\\n');document.getElementById('out').textContent=s;try{{navigator.clipboard.writeText(s)}}catch(_){{}}}};
</script></body></html>"""
    open(out, "w").write(page)
    print(out)


if __name__ == "__main__":
    main()
