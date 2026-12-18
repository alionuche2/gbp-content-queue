"""Render branded 1200x900 images for Google Business Profile posts.
Usage: python3 render.py posts.json outdir [ids...]
"""
import json, sys, base64, html, pathlib, asyncio
from playwright.async_api import async_playwright

ROOT = pathlib.Path(__file__).parent
F = ROOT / "node_modules/@fontsource/archivo/files"
def b64(p): return base64.b64encode(pathlib.Path(p).read_bytes()).decode()
FONTS = "".join(
    f"@font-face{{font-family:Archivo;font-weight:{w};src:url(data:font/woff2;base64,{b64(F/f'archivo-latin-{w}-normal.woff2')}) format('woff2')}}"
    for w in (700, 800, 900))
PHOTO = "data:image/jpeg;base64," + b64(ROOT / "photo.jpg")
e = lambda s: html.escape(str(s))

BASE = f"""<style>{FONTS}
*{{box-sizing:border-box;margin:0;padding:0}}
:root{{--b:#1338be;--r:#e3170a;--y:#ffcc00;--k:#0a0a0a;--w:#fff}}
html,body{{width:1200px;height:900px;overflow:hidden}}
body{{font-family:Inter,sans-serif;color:var(--k);-webkit-font-smoothing:antialiased}}
h1,h2,h3,.d{{font-family:Archivo,sans-serif;letter-spacing:-.02em}}
.foot{{position:absolute;left:0;right:0;bottom:0;height:92px;background:var(--k);color:var(--w);display:flex;align-items:center;justify-content:space-between;padding:0 48px;font-weight:600;font-size:22px}}
.foot b{{font-family:Archivo;font-weight:800;font-size:28px;display:flex;align-items:center;gap:14px}}
.foot .lg{{display:flex;gap:4px}}.foot .lg i{{width:18px;height:18px;display:block}}
.foot span{{opacity:.9}}
</style>"""

def foot():
    return ('<div class="foot"><b><span class="lg"><i style="background:var(--b);border-radius:50%"></i>'
            '<i style="background:var(--y)"></i><i style="background:var(--r)"></i></span>Ali Onuche John</b>'
            '<span>AI · Data · Digital Governance &nbsp;|&nbsp; Lagos · Abuja · Nigeria</span></div>')

PAL = ["var(--b)", "var(--r)", "var(--y)"]
GROUNDS = {"yellow": ("var(--y)", "var(--k)"), "white": ("var(--w)", "var(--k)"), "blue": ("var(--b)", "var(--w)")}

def infographic(p):
    g, fg = GROUNDS[p.get("ground", "yellow")]
    items = p["items"]; n = len(items)
    cols = 2 if n >= 4 else 1
    fs = 34 if cols == 1 else (28 if n <= 4 else 25)
    cards = "".join(
        f'<div class="c"><div class="n" style="background:{PAL[i%3]};color:{"var(--k)" if PAL[i%3]=="var(--y)" else "var(--w)"}">{i+1}</div>'
        f'<div><h3>{e(it[0])}</h3><p>{e(it[1])}</p></div></div>' for i, it in enumerate(items))
    return BASE + f"""<style>
body{{background:{g};color:{fg}}}
.top{{padding:52px 56px 0}}
.tag{{display:inline-block;background:var(--k);color:var(--w);font-weight:700;font-size:20px;padding:6px 14px;margin-bottom:18px}}
h1{{font-size:{56 if len(p['title'])<48 else 48}px;font-weight:900;line-height:1.02;max-width:1060px}}
.page{{position:absolute;inset:0 0 92px 0;display:flex;flex-direction:column;padding-bottom:40px}}
.grid{{flex:1;display:grid;grid-template-columns:repeat({cols},1fr);grid-auto-rows:1fr;gap:20px;padding:30px 56px 0}}
.grid .c:last-child:nth-child(odd){{grid-column:{'1/-1' if cols==2 else 'auto'}}}
.c{{display:flex;gap:18px;align-items:{'flex-start' if cols==3 else 'center'};{'flex-direction:column;' if cols==3 else ''}background:var(--w);color:var(--k);border:4px solid var(--k);box-shadow:7px 7px 0 var(--k);padding:{20 if n>4 else 26}px}}
.c .n{{flex:none;width:52px;height:52px;border:4px solid var(--k);display:grid;place-items:center;font:900 26px Archivo}}
.c h3{{font-size:{fs+(10 if cols==3 else 4 if n<=4 else 0)}px;font-weight:800;line-height:1.08;margin-bottom:6px}}
.c p{{font-size:{24 if cols==3 else 21 if n>4 else 23}px;line-height:1.3;font-weight:500}}
</style><div class="page"><div class="top"><span class="tag">{e(p.get('tag','Framework'))}</span><h1>{e(p['title'])}</h1></div>
<div class="grid">{cards}</div></div>{foot()}"""

def poster(p):
    photo = p.get("photo", True)
    return BASE + f"""<style>
body{{background:var(--b);color:var(--w)}}
.wrap{{position:absolute;left:56px;top:56px;width:660px}}
.tag{{display:inline-block;background:var(--y);color:var(--k);font-weight:800;font-size:22px;padding:6px 14px;border:4px solid var(--k)}}
h1{{font-size:{p.get('size',74)}px;font-weight:900;line-height:1;margin:26px 0 22px}}
h1 mark{{background:var(--y);color:var(--k);padding:0 .1em}}
.sub{{font-size:27px;line-height:1.35;font-weight:500;max-width:620px}}
.cta{{display:inline-block;margin-top:30px;background:var(--r);color:var(--w);font:800 28px Archivo;padding:16px 26px;border:4px solid var(--k);box-shadow:7px 7px 0 var(--k)}}
.art{{position:absolute;right:0;top:0;width:470px;height:808px}}
.ci{{position:absolute;right:120px;top:40px;width:300px;height:300px;border-radius:50%;background:var(--y);border:5px solid var(--k)}}
.sq{{position:absolute;right:30px;top:470px;width:250px;height:250px;background:var(--r);border:5px solid var(--k)}}
.ph{{position:absolute;right:70px;top:110px;width:330px;height:420px;object-fit:cover;object-position:50% 18%;border:5px solid var(--k);box-shadow:12px 12px 0 var(--k)}}
.tri{{position:absolute;right:{"360" if photo else "60"}px;bottom:92px;width:0;height:0;border-left:120px solid transparent;border-right:120px solid transparent;border-bottom:200px solid var(--w)}}
</style>
<div class="art"><div class="ci"></div><div class="sq"></div>{f'<img class="ph" src="{PHOTO}">' if photo else ''}</div>
{'' if photo else '<div class="tri"></div>'}
<div class="wrap"><span class="tag">{e(p.get('tag','Ali Onuche John'))}</span><h1>{p['title_html']}</h1><p class="sub">{e(p['sub'])}</p><span class="cta">{e(p.get('cta','Call +234 903 194 2499'))}</span></div>{foot()}"""

def tip(p):
    i = p["n"]; c = PAL[i % 3]
    return BASE + f"""<style>
body{{background:var(--w)}}
.side{{position:absolute;left:0;top:0;bottom:92px;width:300px;background:{c};border-right:5px solid var(--k);display:flex;flex-direction:column;justify-content:center;align-items:center;color:{"var(--k)" if c=="var(--y)" else "var(--w)"}}}
.side small{{font:800 30px Archivo}}.side b{{font:900 150px/1 Archivo}}
.main{{position:absolute;left:360px;right:60px;top:0;bottom:92px;display:flex;flex-direction:column;justify-content:center}}
.k{{font-weight:800;font-size:22px;color:var(--r);margin-bottom:16px}}
h1{{font-size:{58 if len(p['title'])<70 else 50}px;font-weight:900;line-height:1.04;margin-bottom:22px}}
p{{font-size:28px;line-height:1.35;font-weight:500;border-left:8px solid var(--y);padding-left:20px}}
</style><div class="side"><small>QUICK TIP</small><b>{i:02d}</b></div>
<div class="main"><div class="k">{e(p.get('topic','Data & AI'))}</div><h1>{e(p['title'])}</h1><p>{e(p['line'])}</p></div>{foot()}"""

def article(p):
    return BASE + f"""<style>
body{{background:var(--r);color:var(--w)}}
.tag{{position:absolute;left:56px;top:56px;background:var(--w);color:var(--k);font-weight:800;font-size:22px;padding:6px 14px;border:4px solid var(--k)}}
h1{{position:absolute;left:56px;top:130px;width:700px;font-size:{64 if len(p['title'])<60 else 54}px;font-weight:900;line-height:1.02}}
.dek{{position:absolute;left:56px;top:{'440' if len(p['title'])>=40 else '370'}px;width:660px;font-size:28px;line-height:1.38;font-weight:500;border-left:8px solid var(--y);padding-left:20px}}
.k{{position:absolute;left:56px;bottom:130px;font-weight:700;font-size:24px;background:var(--k);padding:10px 16px}}
.ph{{position:absolute;right:70px;top:90px;width:300px;height:300px;border-radius:50%;object-fit:cover;object-position:50% 15%;border:6px solid var(--k);box-shadow:10px 10px 0 var(--k)}}
.y{{position:absolute;right:40px;top:440px;width:360px;height:250px;background:var(--y);border:5px solid var(--k)}}
.b{{position:absolute;right:230px;top:540px;width:180px;height:180px;background:var(--b);border:5px solid var(--k)}}
</style><span class="tag">ARTICLE · {e(p.get('topic','Insight'))}</span><h1>{e(p['title'])}</h1><p class="dek">{e(p.get('dek',''))}</p>
<div class="y"></div><div class="b"></div><img class="ph" src="{PHOTO}"><span class="k">Read the full article below ↓</span>{foot()}"""

T = {"infographic": infographic, "poster": poster, "tip": tip, "article": article}

async def main():
    posts = json.load(open(sys.argv[1])); out = pathlib.Path(sys.argv[2]); out.mkdir(exist_ok=True)
    only = set(sys.argv[3:])
    async with async_playwright() as pw:
        import shutil
        exe = shutil.which("google-chrome") or shutil.which("chromium") or shutil.which("chromium-browser")
        br = await pw.chromium.launch(executable_path=exe, args=["--no-sandbox"]) if exe else await pw.chromium.launch(args=["--no-sandbox"])
        pg = await br.new_page(viewport={"width": 1200, "height": 900})
        for p in posts:
            if only and p["id"] not in only: continue
            await pg.set_content(T[p["type"]](p["img"]), wait_until="load")
            await pg.evaluate("document.fonts.ready")
            await pg.screenshot(path=str(out / f"{p['id']}.jpg"), type="jpeg", quality=88)
        await br.close()

if __name__ == "__main__":
    asyncio.run(main())
