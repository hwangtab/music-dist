# -*- coding: utf-8 -*-
"""PDF를 페이지 PNG로 렌더해 눈으로 확인한다.

PDF는 .preview/ 에서 찾고, PNG도 같은 폴더에 만든다(산출물 폴더를 더럽히지 않는다).

사용: python scripts/render_png.py 03
"""
import glob
import os
import sys

import pymupdf

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PREVIEW = os.path.join(ROOT, ".preview")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    pat = sys.argv[1] if len(sys.argv) > 1 else "*"
    files = sorted(glob.glob(os.path.join(PREVIEW, f"{pat}*.pdf")))
    if not files:
        print(f" .preview/ 에 {pat}*.pdf 가 없다. 먼저 preview.py 로 PDF를 만든다.")
        return 1
    for p in files:
        for f in glob.glob(p.replace(".pdf", "_p*.png")):
            os.remove(f)
        d = pymupdf.open(p)
        print(os.path.basename(p), "pages", d.page_count)
        for i, page in enumerate(d):
            raw = page.get_text()
            lines = [l.strip() for l in raw.split("\n") if l.strip()]
            first = lines[0][:26] if lines else None
            last = lines[-1][:26] if lines else None
            print(f"  p{i+1}: {len(lines)} lines first={first!r} last={last!r}")
            page.get_pixmap(dpi=110).save(p.replace(".pdf", f"_p{i+1}.png"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
