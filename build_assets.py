"""한음이 노래 트리 v2 — 에셋 후처리
raw 생성 이미지 → (1) 배경 플레이트(블러) (2) 알파 컷아웃 트리 (3) 오너먼트 앵커 좌표
실행: python3 haneum-tree/v2/build_assets.py
"""
import json, os
from PIL import Image, ImageFilter
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "assets")


def border_color(im, ring=18):
    a = np.asarray(im.convert("RGB")).astype(np.float32)
    h, w, _ = a.shape
    parts = [a[:ring].reshape(-1, 3), a[-ring:].reshape(-1, 3),
             a[:, :ring].reshape(-1, 3), a[:, -ring:].reshape(-1, 3)]
    px = np.concatenate(parts, 0)
    return np.median(px, 0)


def key_out(path, out_png, out_bg, lo, hi, name):
    im = Image.open(path).convert("RGB")
    a = np.asarray(im).astype(np.float32)
    bg = border_color(im)
    dist = np.sqrt(((a - bg) ** 2).sum(2))  # 0..441
    alpha = np.clip((dist - lo) / max(1e-6, (hi - lo)), 0, 1)

    # 거친 실루엣 게이트로 잔점 제거
    am = Image.fromarray((alpha * 255).astype(np.uint8), "L")
    gate = am.filter(ImageFilter.GaussianBlur(14)).point(lambda v: 255 if v > 26 else 0)
    gate = gate.filter(ImageFilter.GaussianBlur(6))
    alpha = alpha * (np.asarray(gate).astype(np.float32) / 255.0)

    # 하단 페더: 사진 프레임에 잘린 트리 밑동을 부드럽게 사라지게
    h = alpha.shape[0]
    y0 = int(h * 0.965)
    ramp = np.linspace(1.0, 0.0, h - y0)[:, None]
    alpha[y0:] *= ramp

    # 살짝 부드럽게 (바늘 끝 하이라이트)
    am = Image.fromarray((alpha * 255).astype(np.uint8), "L").filter(ImageFilter.GaussianBlur(0.7))
    alpha = np.asarray(am).astype(np.float32) / 255.0

    # 잔여 알파 바닥 제거: 평평한 배경의 JPEG 노이즈가 포스터 위에 옅은 사각 얼룩을 남기지 않도록
    floor = 0.10
    alpha = np.clip((alpha - floor) / (1.0 - floor), 0, 1)

    # 반투명 가장자리 색 오염 완화: 알파 낮은 픽셀은 배경색 쪽으로 밀어 헤일로 감소
    edge = ((alpha > 0.02) & (alpha < 0.9))[..., None]
    a_clean = np.where(edge, a * 0.55 + bg * 0.45 * (1 - alpha[..., None]) * 0 + a * 0.45, a)

    rgba = np.dstack([np.asarray(im).astype(np.uint8), (alpha * 255).astype(np.uint8)])
    cut = Image.fromarray(rgba, "RGBA")

    # 트리 바운딩박스 (알파 기준)
    ys, xs = np.where(alpha > 0.5)
    box = (int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max()))

    # 배경 플레이트: 아주 강하게 블러 → 같은 톤/비네트의 포스터 배경
    plate = im.filter(ImageFilter.GaussianBlur(64))
    plate = Image.blend(plate, Image.new("RGB", im.size, tuple(int(v) for v in bg)), 0.25)
    plate.save(out_bg, quality=80, optimize=True, progressive=True)

    # 알파 마스크 저장용
    W = 1100
    scale = W / cut.width
    cut_w = cut.resize((W, int(cut.height * scale)), Image.LANCZOS)
    cut_w.save(out_png, optimize=True)
    cut_w.save(out_png.replace("_cut.png", "_cut.webp"), "WEBP", quality=86, method=6)
    box_n = [box[0] / im.width, box[1] / im.height, box[2] / im.width, box[3] / im.height]

    # 오너먼트 앵커: 트리 실루엣 안쪽 9지점 (좌우 번갈아)
    anchors = []
    fr = [0.20, 0.29, 0.38, 0.47, 0.56, 0.65, 0.74, 0.83, 0.90]
    for i, f in enumerate(fr):
        y = int(box[1] + (box[3] - box[1]) * f)
        row = alpha[y]
        idx = np.where(row > 0.55)[0]
        if len(idx) < 5:
            anchors.append([0.5, y / im.height]); continue
        l, r = idx.min(), idx.max()
        side = -1 if i % 2 == 0 else 1
        cx = l + (r - l) * (0.30 if side < 0 else 0.70)
        # 살짝 안쪽으로
        anchors.append([round(float(cx / im.width), 4), round(float(y / im.height), 4)])
    print(name, "size", im.size, "bg", [int(v) for v in bg], "box", box_n, "anchors", anchors)
    return {"size": im.size, "bg": [int(v) for v in bg], "box": box_n, "anchors": anchors}


info = {}
info["cream"] = key_out(os.path.join(ASSETS, "tree_ivory_raw.jpg"),
                        os.path.join(ASSETS, "tree_cream_cut.png"),
                        os.path.join(ASSETS, "bg_cream_plate.jpg"),
                        14, 46, "cream")
info["crimson"] = key_out(os.path.join(ASSETS, "tree_ribbon_raw.jpg"),
                          os.path.join(ASSETS, "tree_crimson_cut.png"),
                          os.path.join(ASSETS, "bg_crimson_plate.jpg"),
                          20, 62, "crimson")
with open(os.path.join(ASSETS, "meta.json"), "w") as f:
    json.dump(info, f, indent=2)
