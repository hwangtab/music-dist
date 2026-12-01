# -*- coding: utf-8 -*-
"""docx/xlsx -> PDF 미리보기 (Microsoft Word/Excel COM).

산출물 폴더(out/)를 부산물로 더럽히지 않도록 저장소 루트의 .preview/ 에 만든다.
.preview/ 는 .gitignore 대상이다.
"""
import os
import sys
from pathlib import Path

import win32com.client as win32

ROOT = Path(__file__).resolve().parent.parent
PREVIEW = ROOT / ".preview"

WD_PDF = 17
XL_PDF = 0


def to_pdf(path):
    path = os.path.abspath(path)
    PREVIEW.mkdir(parents=True, exist_ok=True)
    dst = str(PREVIEW / (Path(path).stem + ".pdf"))
    if path.lower().endswith((".docx", ".doc")):
        app = win32.Dispatch("Word.Application")
        app.Visible = False
        doc = app.Documents.Open(path, ReadOnly=True)
        doc.SaveAs(dst, FileFormat=WD_PDF)
        doc.Close(False)
        app.Quit()
    elif path.lower().endswith((".xlsx", ".xls")):
        app = win32.Dispatch("Excel.Application")
        app.Visible = False
        app.DisplayAlerts = False
        wb = app.Workbooks.Open(path, ReadOnly=True)
        wb.ExportAsFixedFormat(XL_PDF, dst)
        wb.Close(False)
        app.Quit()
    else:
        raise ValueError(path)
    return dst


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    for p in sys.argv[1:]:
        print("pdf:", to_pdf(p))
