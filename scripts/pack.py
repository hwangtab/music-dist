# -*- coding: utf-8 -*-
"""제출용 zip 하나로 묶는다.

사용: python scripts/pack.py <slug>
유통사 요구: "파일은 압축파일 하나로 보내주시기 바랍니다"
"""
import json
import shutil
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main():
    slug = sys.argv[1] if len(sys.argv) > 1 else "k-another-me"
    base = ROOT / "artists" / slug
    rel = json.loads((base / "release.json").read_text(encoding="utf-8"))
    out = base / "out"

    name = f"{rel['artist']['nameEn']}_{rel['release']['titleEn']}".replace(" ", "_")
    zip_path = out / f"{name}_유통자료.zip"

    entries = [
        ("01_유통요청자료.docx", "01_유통요청자료.docx"),
        ("02_트랙리스트.xlsx", "02_트랙리스트.xlsx"),
        ("03_가사.docx", "03_가사.docx"),
        ("04_아티스트소개_앨범소개.docx", "04_아티스트소개_앨범소개.docx"),
        ("05_커버.jpg", "05_앨범커버.jpg"),
        ("06_아티스트사진.jpg", "06_아티스트사진.jpg"),
    ]

    missing = []
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
        for src_name, arc_name in entries:
            src = out / src_name
            if src.exists():
                z.write(src, arc_name)
            else:
                missing.append(src_name)
        audio = out / "audio"
        if audio.exists():
            for f in sorted(audio.iterdir()):
                if f.is_file():
                    z.write(f, f"07_음원/{f.name}")
        else:
            missing.append("07_음원/")
        # 08_정산서류는 최초 1회만 제출한다(2026-12-01 대표 확인).
        # 이후 건은 첨부하지 않으므로 없어도 실패로 보지 않는다.
        private = base / "private"
        if private.exists():
            for f in sorted(private.iterdir()):
                if f.is_file():
                    z.write(f, f"08_정산서류/{f.name}")

    print(f"zip: {zip_path}")
    if missing:
        print("빠진 항목:", ", ".join(missing))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
