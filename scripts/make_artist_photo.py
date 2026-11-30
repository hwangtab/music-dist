# -*- coding: utf-8 -*-
"""아티스트 프로필 사진을 유통 규격(정사각형, 3000x3000, 300dpi)으로 만든다.

사용: python scripts/make_artist_photo.py <slug> <원본경로> [--top 0]
원본은 세로 사진이므로 위쪽 기준으로 정사각형을 자른다(얼굴이 상단에 있어
중앙 크롭하면 턱이 잘린다).
"""
import sys
from pathlib import Path

from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
SIZE = 3000


def make(src: Path, dst: Path, top_ratio: float = 0.0):
    im = Image.open(src).convert("RGB")
    w, h = im.size
    side = min(w, h)
    left = (w - side) // 2
    top = int((h - side) * top_ratio)
    im = im.crop((left, top, left + side, top + side))
    if im.size[0] != SIZE:
        im = im.resize((SIZE, SIZE), Image.LANCZOS)
        im = im.filter(ImageFilter.UnsharpMask(radius=1.2, percent=45, threshold=3))
    dst.parent.mkdir(parents=True, exist_ok=True)
    im.save(dst, "JPEG", quality=95, dpi=(300, 300), subsampling=0)
    return dst


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    slug = sys.argv[1]
    src = Path(sys.argv[2])
    top_ratio = 0.0
    if "--top" in sys.argv:
        top_ratio = float(sys.argv[sys.argv.index("--top") + 1])
    dst = ROOT / "artists" / slug / "assets" / "artist.jpg"
    out = make(src, dst, top_ratio)
    im = Image.open(out)
    print(f"{out}  {im.size[0]}x{im.size[1]}  dpi={im.info.get('dpi')}")
