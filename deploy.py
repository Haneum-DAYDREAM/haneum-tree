"""한음이 노래 트리 v2 — GitHub Pages 배포
`haneum-tree/v2/` 내용을 **index.html 루트 구조**로 `Haneum-DAYDREAM/haneum-tree` 에 푸시한다.

- 배포용 `index.html` 은 폰트 경로를 `../assets/fonts/` → `assets/fonts/` 로 바꿔 쓴다(사이트 루트 기준).
  로컬 소스(`haneum-tree/v2/index.html`)는 그대로 두므로 `file://` 실행도 계속 동작한다.
- 이미지 생성 원본(`assets/*_raw.jpg`)·이전 시안 백업(`_prev/`)은 올리지 않는다.
- `haneum-tree/assets/fonts/` 를 `assets/fonts/` 로 함께 올린다.

실행:
  python3 haneum-tree/v2/build.py     # 먼저 빌드
  python3 haneum-tree/v2/deploy.py    # 푸시 (커밋 메시지는 인자로)
"""
import os, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
REPO = "Haneum-DAYDREAM/haneum-tree"
WORK = os.path.join(ROOT, "tmp", "deploy", "haneum-tree")
FONTS = os.path.join(ROOT, "haneum-tree", "assets", "fonts")

FILES = ["index.html", "index.src.html", "build.py", "build_assets.py", "check.py", "shoot.py",
         "deploy.py", "README.md"]
ASSETS = ["tree_cream_cut.webp", "tree_crimson_cut.webp", "bg_cream_plate.jpg", "bg_crimson_plate.jpg", "meta.json"]


def run(*args, cwd=WORK):
    print("$", " ".join(args))
    subprocess.run(args, cwd=cwd, check=True)


def main():
    msg = " ".join(sys.argv[1:]) or "update haneum-tree v2"
    os.makedirs(os.path.dirname(WORK), exist_ok=True)
    if not os.path.isdir(os.path.join(WORK, ".git")):
        if os.path.isdir(WORK):
            shutil.rmtree(WORK)
        run("git", "clone", "--quiet", f"https://github.com/{REPO}.git", WORK, cwd=ROOT)
        run("git", "config", "user.name", "Haneum-DAYDREAM")
        run("git", "config", "user.email", "361012168+Haneum-DAYDREAM@users.noreply.github.com")

    # 최신 원격 상태로 맞춘 뒤 작업 트리 비우기
    run("git", "fetch", "--quiet", "origin")
    if subprocess.run(["git", "rev-parse", "--verify", "--quiet", "origin/main"], cwd=WORK).returncode == 0:
        run("git", "reset", "--hard", "--quiet", "origin/main")
    for name in os.listdir(WORK):
        if name == ".git":
            continue
        path = os.path.join(WORK, name)
        shutil.rmtree(path) if os.path.isdir(path) else os.remove(path)

    # 배포 파일 복사
    for name in FILES:
        shutil.copy2(os.path.join(HERE, name), os.path.join(WORK, name))
    os.makedirs(os.path.join(WORK, "assets", "fonts"), exist_ok=True)
    os.makedirs(os.path.join(WORK, "preview"), exist_ok=True)
    for name in ASSETS:
        shutil.copy2(os.path.join(HERE, "assets", name), os.path.join(WORK, "assets", name))
    for name in os.listdir(FONTS):
        shutil.copy2(os.path.join(FONTS, name), os.path.join(WORK, "assets", "fonts", name))
    for name in os.listdir(os.path.join(HERE, "preview")):
        shutil.copy2(os.path.join(HERE, "preview", name), os.path.join(WORK, "preview", name))

    # 사이트 루트 기준 폰트 경로
    target = os.path.join(WORK, "index.html")
    html = open(target, encoding="utf-8").read()
    html = html.replace("url('../assets/fonts/", "url('assets/fonts/")
    open(target, "w", encoding="utf-8").write(html)
    open(os.path.join(WORK, ".nojekyll"), "w").close()

    run("git", "add", "-A")
    if subprocess.run(["git", "diff", "--cached", "--quiet"], cwd=WORK).returncode != 0:
        run("git", "commit", "--quiet", "-m", msg)
        run("git", "push", "--quiet", "origin", "HEAD:main")
        print("pushed")
    else:
        print("no changes to push")


main()
