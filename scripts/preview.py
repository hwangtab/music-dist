# -*- coding: utf-8 -*-
"""docx/xlsx -> PDF 미리보기 (Microsoft Word/Excel COM)."""
import os
import sys
import win32com.client as win32

WD_PDF = 17
XL_PDF = 0


def to_pdf(path):
    path = os.path.abspath(path)
    base, _ = os.path.splitext(path)
    dst = base + ".pdf"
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
