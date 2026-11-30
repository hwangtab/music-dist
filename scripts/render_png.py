import glob
import os
import sys

import pymupdf

sys.stdout.reconfigure(encoding="utf-8")
pat = sys.argv[1] if len(sys.argv) > 1 else "03*"
for p in sorted(glob.glob(rf"artists\k-another-me\out\{pat}.pdf")):
    for f in glob.glob(p.replace(".pdf", "_p*.png")):
        os.remove(f)
    d = pymupdf.open(p)
    print(os.path.basename(p), "pages", d.page_count)
    for i, page in enumerate(d):
        raw = page.get_text()
        lines = [l.strip() for l in raw.split("\n") if l.strip()]
        first = lines[0][:26] if lines else None
        last = lines[-1][:26] if lines else None
        mark = "CREDIT" if "크레딧" in raw else ""
        print(f"  p{i+1}: {len(lines)} lines {mark} first={first!r} last={last!r}")
        page.get_pixmap(dpi=110).save(p.replace(".pdf", f"_p{i+1}.png"))
