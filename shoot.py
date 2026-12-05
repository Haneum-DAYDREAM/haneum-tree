"""한음이 노래 트리 v2 — 프리뷰 생성
산출물 (haneum-tree/v2/preview/):
  v2_concepts_2up.png   시안 2종 비교 (390×844 ×2)
  v2_play.png           대표 플레이 화면 (시안 1 · 6곡 + 가사 카드)
  v2_postcard.png       엽서 저장 결과 (1080×1440, 시안 1)
  v2_postcard_noel.png  (보너스) 시안 2 엽서
  v2_done.png           (보너스) 9곡 완성 + SEALED 스탬프
실행:
  LD_LIBRARY_PATH=/workspace/tmp/pwlibs/root/usr/lib/x86_64-linux-gnu \
    python3 haneum-tree/v2/shoot.py
"""
import asyncio, base64, io, json, os
from playwright.async_api import async_playwright
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PAGE = "file://" + os.path.join(ROOT, "haneum-tree", "v2", "index.html")
OUT = os.path.join(ROOT, "haneum-tree", "v2", "preview")
FONT_DIR = os.path.join(ROOT, "haneum-tree", "assets", "fonts")
MONO = os.path.join(FONT_DIR, "DMMono-Regular.ttf")
MONO_L = os.path.join(FONT_DIR, "DMMono-Light.ttf")
SERIF = os.path.join(FONT_DIR, "InstrumentSerif-Regular.ttf")
SERIF_I = os.path.join(FONT_DIR, "InstrumentSerif-Italic.ttf")

ALL = ["01", "02", "03", "04", "05", "06", "07", "08", "09"]


async def settle(pg, ms=600):
    await pg.evaluate("document.fonts.ready")
    await pg.wait_for_timeout(ms)


async def fill(pg, nos):
    for no in nos:
        await pg.evaluate(f"window.__tree.select('{no}')")
        await pg.wait_for_timeout(90)


async def quiet(pg):
    await pg.evaluate("""() => {
        const t = document.getElementById('toast'); t.classList.remove('on'); t.style.display='none';
        document.getElementById('hint').classList.add('off');
        window.__tree.hideLyric();
    }""")
    await pg.wait_for_timeout(500)


async def main():
    os.makedirs(OUT, exist_ok=True)
    panels = []
    async with async_playwright() as p:
        browser = await p.chromium.launch(args=["--autoplay-policy=no-user-gesture-required"])

        # ---------- 두 시안 (완성 상태) ----------
        for key, letter, name, desc, accent in [
            ("reverie", "I", "DAYDREAM : CHRISTMAS SEAL",
             "ivory gallery · script Day over condensed DREAM · floating fir", "#163C1B"),
            ("noel", "II", "NOEL DE DAYDREAM : SEAL 2026",
             "deep fir full-bleed · satin ribbon · layered script + didone", "#8F0E1C"),
        ]:
            ctx = await browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
            pg = await ctx.new_page()
            await pg.goto(PAGE, wait_until="load")
            await settle(pg, 700)
            await pg.evaluate(f"window.__tree.setConcept('{key}')")
            await fill(pg, ALL)
            await pg.wait_for_timeout(900)
            await quiet(pg)
            buf = await pg.screenshot()
            panels.append((letter, name, desc, accent, Image.open(io.BytesIO(buf)).convert("RGB")))
            if key == "reverie":
                await pg.screenshot(path=os.path.join(OUT, "v2_done.png"))
            await ctx.close()

        # ---------- 플레이 화면 ----------
        ctx = await browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=3)
        pg = await ctx.new_page()
        errs = []
        pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        pg.on("pageerror", lambda e: errs.append(str(e)))
        await pg.goto(PAGE, wait_until="load")
        await settle(pg, 700)
        await fill(pg, ["01", "02", "03", "04", "05", "06"])
        await pg.evaluate("window.__tree.select('06')")   # 가사 카드 다시 열기
        await pg.wait_for_timeout(800)
        await pg.screenshot(path=os.path.join(OUT, "v2_play.png"))
        check = await pg.evaluate("""() => ({
            seals: document.querySelectorAll('.seal').length,
            count: document.getElementById('count').textContent.trim(),
            lyric: document.getElementById('lquote').innerText,
            visible: document.getElementById('lyric').classList.contains('show')
        })""")
        await ctx.close()

        # ---------- 엽서 ----------
        cards = {}
        for key in ["reverie", "noel"]:
            ctx = await browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
            pg = await ctx.new_page()
            await pg.goto(PAGE, wait_until="load")
            await settle(pg, 700)
            await pg.evaluate(f"window.__tree.setConcept('{key}')")
            await fill(pg, ALL)
            await pg.wait_for_timeout(900)
            await quiet(pg)
            await pg.evaluate("window.__tree.setLyric('08')")
            await pg.wait_for_timeout(200)
            data = await pg.evaluate("window.__tree.generate()")
            cards[key] = Image.open(io.BytesIO(base64.b64decode(data.split(",")[1]))).convert("RGB")
            await ctx.close()
        await browser.close()

    cards["reverie"].save(os.path.join(OUT, "v2_postcard.png"), optimize=True)
    cards["noel"].save(os.path.join(OUT, "v2_postcard_noel.png"), optimize=True)

    # ---------- 2up ----------
    W, H = panels[0][4].size
    gap, margin, header, footer = 48, 64, 196, 150
    total_w = margin * 2 + W * 2 + gap
    total_h = header + H + footer
    canvas = Image.new("RGB", (total_w, total_h), (12, 12, 14))
    d = ImageDraw.Draw(canvas)
    f_title = ImageFont.truetype(SERIF_I, 62)
    f_sub = ImageFont.truetype(MONO_L, 21)
    f_label = ImageFont.truetype(MONO, 22)
    f_desc = ImageFont.truetype(SERIF_I, 24)
    f_meta = ImageFont.truetype(MONO_L, 17)

    t1 = "Daydream"
    d.text((margin, 44), t1, font=f_title, fill=(243, 235, 219))
    d.text((margin + d.textlength(t1, font=f_title) + 30, 62), "·  Noel de Daydream",
           font=f_title, fill=(200, 120, 130))
    d.text((margin + 4, 128), "DAYDREAM : Christmas Seal 2026 — two poster concepts", font=f_desc, fill=(168, 164, 160))
    meta = "390 × 844  ·  INTERACTIVE HTML  ·  2026.12"
    tw = d.textlength(meta, font=f_meta)
    d.text((total_w - margin - tw, 60), meta, font=f_meta, fill=(126, 126, 132))
    d.line([(margin, 166), (total_w - margin, 166)], fill=(50, 50, 56), width=2)

    for i, (letter, name, desc, accent, img) in enumerate(panels):
        x = margin + i * (W + gap)
        y = header
        canvas.paste(img, (x, y))
        d.rectangle([x - 1, y - 1, x + W, y + H], outline=(46, 46, 52), width=2)
        d.text((x, y + H + 34), f"{letter} — {name}", font=f_label, fill=(236, 230, 218))
        d.text((x, y + H + 68), desc, font=f_desc, fill=(152, 148, 146))
        d.rectangle([x, y + H + 24, x + 30, y + H + 27], fill=accent)

    canvas.save(os.path.join(OUT, "v2_concepts_2up.png"), optimize=True)
    print(json.dumps({
        "2up": [total_w, total_h],
        "play": check,
        "cards": {k: list(v.size) for k, v in cards.items()},
        "errors": errs,
    }, ensure_ascii=False, indent=2))


asyncio.run(main())
