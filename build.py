"""한음이 노래 트리 v2 — 빌드
index.src.html 의 자리표시자에 트리 컷아웃(webp)·배경 플레이트(jpg)를 base64로 인라인하여
index.html 을 만든다. (file:// 에서도 canvas 저장이 되도록 이미지를 인라인)
실행: python3 haneum-tree/v2/build.py
"""
import base64, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, "assets")


def b64(path, mime):
    with open(path, "rb") as f:
        return f"data:{mime};base64," + base64.b64encode(f.read()).decode()


cream = b64(os.path.join(A, "tree_cream_cut.webp"), "image/webp")
noel = b64(os.path.join(A, "tree_crimson_cut.webp"), "image/webp")
plate_c = b64(os.path.join(A, "bg_cream_plate.jpg"), "image/jpeg")
plate_n = b64(os.path.join(A, "bg_crimson_plate.jpg"), "image/jpeg")

import json, re

meta = json.load(open(os.path.join(A, "meta.json"), encoding="utf-8"))


def anchors(key):
    a = meta[key]["anchors"]
    rows = ",".join(f"[{x:.4f},{y:.4f}]" for x, y in a)
    return "    " + rows.replace("],[", "],\n    [")


def inject_anchors(html):
    body = "const ANCHORS = {\n  reverie:[" + anchors("cream") + "],\n  noel:[" + anchors("crimson") + "]\n};"
    return re.sub(r"const ANCHORS = \{[\s\S]*?\n\};", body, html, count=1)


src = open(os.path.join(HERE, "index.src.html"), encoding="utf-8").read()
src = inject_anchors(src)
src = src.replace("__TREE_CREAM__", cream).replace("__TREE_NOEL__", noel)
src = src.replace("--plate-cream:none; --plate-noel:none;",
                  f'--plate-cream:url("{plate_c}"); --plate-noel:url("{plate_n}");')

out = os.path.join(HERE, "index.html")
open(out, "w", encoding="utf-8").write(src)
print("wrote", out, round(os.path.getsize(out) / 1024), "KB")
