"""한음이 노래 트리 v2 — 검증 스크립트
- 콘솔/페이지 에러 0
- 가로·세로 오버플로 없음 (390×844 · 360×780 · 430×932 × 시안 2종)
- 9곡 순차 탭 → 실(seal) 9개, 카운터, 가사 카드 문구가 공식 가사와 일치
- 시안 전환 후 상태 유지
- 엽서 캔버스 1080×1440 · 배경색 · PNG 생성
- UI 텍스트가 영문 (공식 가사 인용만 한국어)
실행:
  LD_LIBRARY_PATH=/workspace/tmp/pwlibs/root/usr/lib/x86_64-linux-gnu \
    python3 haneum-tree/v2/check.py
"""
import asyncio, json, os, sys
from playwright.async_api import async_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PAGE = "file://" + os.path.join(ROOT, "haneum-tree", "v2", "index.html")
VIEWPORTS = [(390, 844), (360, 780), (430, 932)]
CONCEPTS = ["reverie", "noel"]

LYRICS = {
    "01": ["I still Imagine", "My love just Imagine"],
    "02": ["하늘과 땅 경계에 있을게"],
    "03": ["길이 조금 아프다면 조금 쉬어도 되니까", "너의 내일을 바라봐"],
    "04": ["답은 네 안에 있어", "네 맘은 네가 지켜"],
    "05": ["What do we live for?", "Why do we live?"],
    "06": ["숨겨진 길을 찾아 함께 우린 light the way"],
    "07": ["잠시 눈을 감고 내일의 널 그려봐"],
    "08": ["너가 있어 세상은 빛나는 거야", "너는 너의 이유를 아니까"],
    "09": ["한여름 밤에 꿈을 꿨어", "이루지 못할 나의 백일몽", "그대들의 음소리가 꿈을 현실로"],
}
LYRICS["09"][2] = "그대들의 웃음소리가 꿈을 현실로"


async def main():
    results, fails = [], []

    def check(name, cond, detail=""):
        results.append((name, bool(cond), detail))
        if not cond:
            fails.append(f"{name} :: {detail}")

    async with async_playwright() as p:
        browser = await p.chromium.launch(args=["--autoplay-policy=no-user-gesture-required"])

        # ---------- 레이아웃 · 콘솔 ----------
        for (w, h) in VIEWPORTS:
            ctx = await browser.new_context(viewport={"width": w, "height": h}, device_scale_factor=2)
            pg = await ctx.new_page()
            errs = []
            pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
            pg.on("pageerror", lambda e: errs.append(str(e)))
            await pg.goto(PAGE, wait_until="load")
            await pg.evaluate("document.fonts.ready")
            await pg.wait_for_timeout(500)
            for c in CONCEPTS:
                await pg.evaluate(f"window.__tree.setConcept('{c}')")
                for no in ["01", "05", "09"]:
                    await pg.evaluate(f"window.__tree.select('{no}')")
                await pg.wait_for_timeout(220)
                m = await pg.evaluate("""() => ({
                    sw: document.documentElement.scrollWidth, sh: document.documentElement.scrollHeight,
                    bsw: document.body.scrollWidth, bsh: document.body.scrollHeight,
                    iw: innerWidth, ih: innerHeight,
                    appH: document.getElementById('app').getBoundingClientRect().height,
                    poster: !!document.querySelector('.poster:not(.off)'),
                    posterOverflow: (() => {
                        const el = document.querySelector('.poster:not(.off)');
                        const r = el.getBoundingClientRect();
                        return [Math.round(r.left), Math.round(r.right), Math.round(r.top), Math.round(r.bottom)];
                    })()
                })""")
                check(f"{w}x{h} {c} 가로 오버플로 없음",
                      m["sw"] <= w and m["bsw"] <= w, json.dumps(m))
                check(f"{w}x{h} {c} 세로 스크롤 없음",
                      m["sh"] <= h + 1 and m["bsh"] <= h + 1, json.dumps(m))
                check(f"{w}x{h} {c} 시안 표시", m["poster"] is True, json.dumps(m["posterOverflow"]))
            check(f"{w}x{h} 콘솔 에러 0", len(errs) == 0, "; ".join(errs[:4]))
            await ctx.close()

        # ---------- 인터랙션 ----------
        ctx = await browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
        pg = await ctx.new_page()
        errs = []
        pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        pg.on("pageerror", lambda e: errs.append(str(e)))
        await pg.goto(PAGE, wait_until="load")
        await pg.evaluate("document.fonts.ready")
        await pg.wait_for_timeout(500)

        init = await pg.evaluate("""() => ({
            count: document.getElementById('count').textContent.trim(),
            disabled: document.getElementById('saveBtn').disabled,
            seals: document.querySelectorAll('.seal').length,
            hint: !document.getElementById('hint').classList.contains('off'),
            mast: document.querySelector('.mast').textContent.trim(),
            tabs: [...document.querySelectorAll('.switch button')].map(b=>b.textContent.trim()),
            kicker: document.querySelector('.pa-kicker').textContent.trim()
        })""")
        check("초기 카운터 0/9", init["count"] == "0 / 9", init["count"])
        check("초기 SAVE POSTCARD 비활성", init["disabled"] is True)
        check("초기 실 0개", init["seals"] == 0)
        check("초기 안내 문구", init["hint"] is True)
        check("마스트 = DAYDREAM : CHRISTMAS SEAL", init["mast"].upper() == "DAYDREAM : CHRISTMAS SEAL", init["mast"])
        check("전환 탭 I·Daydream / II·Noel",
              init["tabs"] == ["I · Daydream", "II · Noel"], json.dumps(init["tabs"], ensure_ascii=False))
        check("시안 1 앨범 표기 = THE 2ND EP", "2ND EP" in init["kicker"].upper(), init["kicker"])

        for i, no in enumerate(sorted(LYRICS)):
            await pg.click(f'.chip[data-no="{no}"]')
            await pg.wait_for_timeout(280)
            st = await pg.evaluate("""() => ({
                seals: document.querySelectorAll('.seal').length,
                count: document.getElementById('count').textContent.trim(),
                lno: document.getElementById('lno').textContent.trim(),
                quote: document.getElementById('lquote').innerText.replace(/\\n/g,'|'),
                pressed: document.querySelectorAll('.chip[aria-pressed="true"]').length,
                visible: document.getElementById('lyric').classList.contains('show'),
                placed: document.querySelectorAll('.seal.in').length
            })""")
            expect = "|".join(LYRICS[no])
            check(f"곡 {no} 실 부착", st["seals"] == i + 1, str(st["seals"]))
            check(f"곡 {no} 카운터", st["count"] == f"{i+1} / 9", st["count"])
            check(f"곡 {no} 가사 카드", st["visible"] and st["lno"].startswith("TRACK " + no), st["lno"])
            check(f"곡 {no} 공식 가사 일치", st["quote"] == expect, repr(st["quote"]))

        fin = await pg.evaluate("""() => ({
            disabled: document.getElementById('saveBtn').disabled,
            done: document.getElementById('posterA').classList.contains('done'),
            msg: document.getElementById('msgTop').textContent.trim()
        })""")
        check("9곡 후 SAVE POSTCARD 활성", fin["disabled"] is False)
        check("9곡 후 완성 상태", fin["done"] is True, fin["msg"])

        # ---------- 나무 위 실 스티커 직접 탭 ----------
        await pg.evaluate("window.__tree.hideLyric()")
        await pg.wait_for_timeout(200)
        hit = await pg.evaluate("""() => {
            const s = document.querySelector('#sealsA .seal[data-no="03"]');
            const cs = getComputedStyle(s);
            const host = getComputedStyle(document.querySelector('#sealsA'));
            return {tag: s.tagName, pe: cs.pointerEvents, cur: cs.cursor, hostPe: host.pointerEvents,
                    w: Math.round(s.getBoundingClientRect().width)};
        }""")
        check("나무 실 스티커 탭 가능(pointer-events/cursor)",
              hit["pe"] == "auto" and hit["cur"] == "pointer", json.dumps(hit))
        await pg.click('#sealsA .seal[data-no="03"]')
        await pg.wait_for_timeout(350)
        tap = await pg.evaluate("""() => ({
            show: document.getElementById('lyric').classList.contains('show'),
            lno: document.getElementById('lno').textContent.trim(),
            quote: document.getElementById('lquote').innerText.replace(/\\n/g,'|'),
            playing: !!window.__tree.state.playing
        })""")
        check("실 스티커 클릭 → 가사 카드", tap["show"] and tap["lno"].startswith("TRACK 03"), json.dumps(tap))
        check("실 스티커 클릭 → 공식 가사", tap["quote"] == "|".join(LYRICS["03"]), repr(tap["quote"]))
        check("실 스티커 클릭 → 오르골 재생", tap["playing"] is True, json.dumps(tap))
        await pg.evaluate("window.__tree.hideLyric()")

        # 시안 전환
        await pg.evaluate("window.__tree.setConcept('noel')")
        await pg.wait_for_timeout(400)
        sw = await pg.evaluate("""() => ({
            seals: document.querySelectorAll('#sealsB .seal').length,
            count: document.getElementById('count').textContent.trim(),
            aOff: document.getElementById('posterA').classList.contains('off'),
            done: document.getElementById('posterB').classList.contains('done')
        })""")
        check("시안 전환 후 실 9개 유지", sw["seals"] == 9, str(sw["seals"]))
        check("시안 전환 후 카운터 유지", sw["count"] == "9 / 9", sw["count"])
        check("시안 전환 표시", sw["aOff"] is True and sw["done"] is True)

        # 시안 2의 나무 실도 탭 가능
        await pg.click('#sealsB .seal[data-no="08"]')
        await pg.wait_for_timeout(350)
        tap2 = await pg.evaluate("""() => ({
            show: document.getElementById('lyric').classList.contains('show'),
            lno: document.getElementById('lno').textContent.trim(),
            quote: document.getElementById('lquote').innerText.replace(/\\n/g,'|')
        })""")
        check("시안 2 실 스티커 클릭 → 가사 카드",
              tap2["show"] and tap2["lno"].startswith("TRACK 08"), json.dumps(tap2))
        check("시안 2 실 스티커 클릭 → 공식 가사", tap2["quote"] == "|".join(LYRICS["08"]), repr(tap2["quote"]))
        await pg.evaluate("window.__tree.hideLyric()")

        # 엽서
        await pg.evaluate("window.__tree.setLyric('08')")
        await pg.wait_for_timeout(200)
        pc = await pg.evaluate("""() => {
            const c = document.getElementById('postcard');
            const cx = c.getContext('2d');
            const p = cx.getImageData(6, 6, 1, 1).data;
            return {w: c.width, h: c.height, px: [...p], url: c.toDataURL('image/png').length};
        }""")
        check("엽서 캔버스 1080×1440", pc["w"] == 1080 and pc["h"] == 1440, f'{pc["w"]}x{pc["h"]}')
        check("엽서 PNG 생성", pc["url"] > 150000, str(pc["url"]))
        check("엽서 배경(noel 딥크림슨)", pc["px"][0] > 60 and pc["px"][1] < 45, str(pc["px"]))

        await pg.evaluate("window.__tree.setConcept('reverie')")
        await pg.wait_for_timeout(300)
        await pg.evaluate("window.__tree.generate()")
        await pg.wait_for_timeout(300)
        pc2 = await pg.evaluate("""() => {
            const c = document.getElementById('postcard');
            const cx = c.getContext('2d');
            return {px: [...cx.getImageData(6, 6, 1, 1).data]};
        }""")
        check("엽서 배경(reverie 크림)", pc2["px"][0] > 215 and pc2["px"][1] > 200, str(pc2["px"]))

        # 모달
        await pg.evaluate("window.__tree.openModal()")
        await pg.wait_for_timeout(700)
        md = await pg.evaluate("""() => ({
            open: !document.getElementById('modal').hidden,
            picker: document.querySelectorAll('.pchip').length
        })""")
        check("엽서 모달 열림", md["open"] is True and md["picker"] == 9, json.dumps(md))
        await pg.evaluate("document.getElementById('modalX').click()")
        await pg.wait_for_timeout(500)

        # 영문 UI 검사 (공식 가사 인용 제외)
        eng = await pg.evaluate("""() => {
            const sel = ['.mast','.switch','.phead','.bar .msg','.hint','#fillBtn','#saveBtn',
                         '.pa .edge','.pa-kicker','.pa-script','.pa-serif','.pa-side','.pa-line','.pa-foot',
                         '.pb-top','.pb-script','.pb-serif','.pb-bottom','.shead','.sfoot .note',
                         '.lyric .lno','.lyric .ltitle','.lyric .lfoot','.picker .plabel','.pchip'];
            const txt = sel.map(s => [...document.querySelectorAll(s)].map(e => e.textContent).join(' ')).join(' ');
            return {hasHangul: /[ㄱ-ㆎ가-힣]/.test(txt), sample: txt.replace(/\\s+/g,' ').slice(0,240)};
        }""")
        check("UI 텍스트 영문", eng["hasHangul"] is False, eng["sample"])

        # 초기화
        await pg.evaluate("window.__tree.clear()")
        await pg.wait_for_timeout(300)
        cl = await pg.evaluate("""() => ({
            seals: document.querySelectorAll('.seal').length,
            count: document.getElementById('count').textContent.trim()
        })""")
        check("초기화 동작", cl["seals"] == 0 and cl["count"] == "0 / 9", json.dumps(cl))
        check("인터랙션 콘솔 에러 0", len(errs) == 0, "; ".join(errs[:5]))
        await ctx.close()
        await browser.close()

    ok = sum(1 for _, c, _ in results if c)
    print(f"\n=== {ok}/{len(results)} PASS ===")
    for name, cond, detail in results:
        if not cond:
            print("FAIL", name, "|", detail)
    print(json.dumps({"pass": ok, "total": len(results), "fail": fails}, ensure_ascii=False))
    return 0 if not fails else 1


sys.exit(asyncio.run(main()))
