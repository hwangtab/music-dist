# -*- coding: utf-8 -*-
"""release.json -> 유통 제출 문서 생성.

사용: python scripts/build.py <slug>
생성물은 artists/<slug>/out/ 에 쓴다.
"""
import json
import shutil
import sys
from copy import deepcopy
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Pt, Cm, RGBColor

ROOT = Path(__file__).resolve().parent.parent
FONT = "맑은 고딕"


def load(slug):
    p = ROOT / "artists" / slug / "release.json"
    return json.loads(p.read_text(encoding="utf-8"))


def set_run_font(run, size=None, bold=None, color=None):
    run.font.name = FONT
    rpr = run._element.get_or_add_rPr()
    rf = rpr.find(qn("w:rFonts"))
    if rf is None:
        rf = rpr.makeelement(qn("w:rFonts"), {})
        rpr.append(rf)
    for attr in ("w:eastAsia", "w:ascii", "w:hAnsi"):
        rf.set(qn(attr), FONT)
    if size:
        run.font.size = Pt(size)
    if bold is not None:
        run.font.bold = bold
    if color:
        run.font.color.rgb = RGBColor(*color)


def append_to_cell(cell, text, size=None):
    """셀의 마지막 문단 끝에 서식을 물려받아 덧붙인다."""
    para = cell.paragraphs[-1]
    base = para.runs[0] if para.runs else None
    # 라벨이 ':' 뒤에 공백을 남겼으면 중복되지 않게 한다
    if para.runs and para.runs[-1].text.endswith(" "):
        text = text.lstrip()
    elif para.runs and para.runs[-1].text.rstrip().endswith(":"):
        text = " " + text.lstrip()
    run = para.add_run(text)
    if base is not None:
        run.font.size = base.font.size
        run.font.bold = base.font.bold
        run.font.name = base.font.name
        rpr = base._element.find(qn("w:rPr"))
        if rpr is not None:
            run._element.insert(0, deepcopy(rpr))
    if size:
        run.font.size = Pt(size)
    return run


def set_cell_lines(cell, lines, size=10):
    """셀 내용을 비우고 여러 줄을 채운다(첫 문단 서식 유지)."""
    first = cell.paragraphs[0]
    for p in cell.paragraphs[1:]:
        p._element.getparent().remove(p._element)
    for r in list(first.runs):
        first._element.remove(r._element)
    for i, line in enumerate(lines):
        p = first if i == 0 else cell.add_paragraph()
        run = p.add_run(line)
        set_run_font(run, size=size)


def fmt_date(iso):
    y, m, d = iso.split("-")
    return f"{y}년 {int(m)}월 {int(d)}일"


def build_request_doc(rel, out_dir):
    doc = Document(str(ROOT / "templates" / "바른음원협동조합_유통요청자료.docx"))
    t = doc.tables[0]
    a, r, c = rel["artist"], rel["release"], rel["contact"]

    append_to_cell(t.rows[1].cells[1], rel["cooperative"]["member"])
    # 계약자는 바음협 조합원 = 스튜디오 놀 대표 황경하(아티스트가 아니다)
    append_to_cell(t.rows[2].cells[1], rel["cooperative"]["name"])
    append_to_cell(t.rows[3].cells[1], f" {a['nameKo']}")
    append_to_cell(t.rows[4].cells[1], f" {a['nameEn']}")
    set_cell_lines(t.rows[5].cells[1], [f"{a['typeKo']} ({a['type']})"])
    set_cell_lines(t.rows[6].cells[1], [f"{a['genderKo']} ({a['gender']})"])
    append_to_cell(t.rows[7].cells[1], f" {r['titleKo']}")
    append_to_cell(t.rows[8].cells[1], f" {r['titleEn']}")
    set_cell_lines(t.rows[9].cells[1], [r["typeKo"]])
    set_cell_lines(t.rows[10].cells[1], [f"{r['genreKo']} ({r['genre']})"])
    set_cell_lines(t.rows[11].cells[1], [r["titleTrack"]])
    set_cell_lines(t.rows[12].cells[1], [f"{r['labelKo']} ({r['label']})"])
    append_to_cell(t.rows[13].cells[1], f" {c['phone']}")
    append_to_cell(t.rows[14].cells[1], f" {c['email']}")
    append_to_cell(t.rows[15].cells[1], f" {c['phone']}")
    append_to_cell(t.rows[16].cells[1], f" {c['email']}")
    set_cell_lines(t.rows[17].cells[1], [r["territory"]])

    sched = [f"1안 : {fmt_date(r['releaseDate'])}"]
    for i, d in enumerate(r.get("altDates") or [], start=2):
        sched.append(f"{i}안 : {fmt_date(d) if d != '무관' else '발매일 무관'}")
    set_cell_lines(t.rows[18].cells[1], sched)

    set_cell_lines(
        t.rows[27].cells[1],
        ["정산서류는 최초 제출분으로 갈음 (재제출 불필요)"],
    )
    doc.save(str(out_dir / "01_유통요청자료.docx"))


def new_doc(title=None):
    doc = Document()
    st = doc.styles["Normal"]
    st.font.name = FONT
    st.font.size = Pt(10)
    st.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
    for s in doc.sections:
        s.page_width = Cm(21.0)
        s.page_height = Cm(29.7)
        s.top_margin = Cm(2.2)
        s.bottom_margin = Cm(2.2)
        s.left_margin = Cm(2.4)
        s.right_margin = Cm(2.4)
    if title:
        p = doc.add_paragraph()
        run = p.add_run(title)
        set_run_font(run, size=16, bold=True)
        p.paragraph_format.space_after = Pt(14)
    return doc


def add_heading(doc, text, size=12, space_before=14):
    p = doc.add_paragraph()
    run = p.add_run(text)
    set_run_font(run, size=size, bold=True)
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.keep_with_next = True
    return p


def add_body(doc, text, size=10, after=4):
    p = doc.add_paragraph()
    run = p.add_run(text)
    set_run_font(run, size=size)
    p.paragraph_format.space_after = Pt(after)
    p.paragraph_format.line_spacing = 1.45
    return p


def build_lyrics_doc(rel, slug, out_dir):
    a, r = rel["artist"], rel["release"]
    track = rel["tracks"][0]
    en = (ROOT / "artists" / slug / "lyrics" / "en.txt").read_text(encoding="utf-8").strip()
    ko_path = ROOT / "artists" / slug / "lyrics" / "ko.txt"
    ko = ko_path.read_text(encoding="utf-8").strip() if ko_path.exists() else None

    doc = new_doc("가사")
    p = doc.add_paragraph()
    run = p.add_run(f"{track['titleKo']}  |  {a['nameKo']}")
    set_run_font(run, size=11, bold=True)
    p.paragraph_format.space_after = Pt(2)

    add_heading(doc, "Lyrics (English)", space_before=4)
    def lyric_line(text, height):
        q = doc.add_paragraph()
        run = q.add_run(text)
        set_run_font(run, size=10)
        q.paragraph_format.space_after = Pt(0)
        q.paragraph_format.space_before = Pt(0)
        q.paragraph_format.line_spacing = Pt(height)
        return q

    for line in en.split("\n"):
        if line.strip():
            lyric_line(line, 12)
        else:
            lyric_line("", 10)

    if ko:
        h = add_heading(doc, "국문 해석 (참고)", space_before=0)
        h.paragraph_format.page_break_before = True
        for line in ko.rstrip("\n").split("\n"):
            if line.strip():
                lyric_line(line, 12)
            else:
                lyric_line("", 10)

    add_heading(doc, "크레딧", space_before=12)
    for label, key_ko, key_en in (
        ("작사", "lyrics", "lyricsEn"),
        ("작곡", "composer", "composerEn"),
        ("편곡", "arranger", "arrangerEn"),
    ):
        p = doc.add_paragraph()
        run = p.add_run(f"{label}  {track[key_ko]} ({track[key_en]})")
        set_run_font(run, size=9.5)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = Pt(12)

    doc.save(str(out_dir / "03_가사.docx"))
    return en


def add_runs_md(paragraph, text, size=10, bold_all=False):
    """**강조** 를 굵게 처리하며 문단에 run을 넣는다."""
    import re as _re

    for i, chunk in enumerate(_re.split(r"\*\*(.+?)\*\*", text)):
        if not chunk:
            continue
        run = paragraph.add_run(chunk)
        set_run_font(run, size=size, bold=(bold_all or i % 2 == 1))


def md_to_doc(doc, md_text, base_size=10):
    prev_blank = False
    for raw in md_text.rstrip("\n").split("\n"):
        line = raw.rstrip()
        if not line:
            if not prev_blank:
                p = doc.add_paragraph()
                p.paragraph_format.space_after = Pt(0)
                p.paragraph_format.space_before = Pt(0)
                p.paragraph_format.line_spacing = Pt(8)
            prev_blank = True
            continue
        prev_blank = False
        if line.startswith("### "):
            add_heading(doc, line[4:], size=10, space_before=10)
        elif line.startswith("## "):
            add_heading(doc, line[3:], size=11, space_before=12)
        elif line.startswith("# "):
            add_heading(doc, line[2:], size=14, space_before=0)
        elif line.startswith("- "):
            p = doc.add_paragraph(style="List Bullet")
            add_runs_md(p, line[2:], size=base_size)
            p.paragraph_format.space_after = Pt(1)
            p.paragraph_format.line_spacing = Pt(15)
        else:
            p = doc.add_paragraph()
            add_runs_md(p, line, size=base_size)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.5


def build_intro_doc(rel, slug, out_dir):
    base = ROOT / "artists" / slug / "content"
    doc = new_doc("아티스트 소개 · 앨범 소개 · 보도자료")
    a, r = rel["artist"], rel["release"]

    def section(title, space_before=0, size=13):
        p = add_heading(doc, title, size=size, space_before=space_before)
        p.paragraph_format.page_break_before = True
        return p

    add_heading(doc, "1. 아티스트 소개 (국문)", size=13, space_before=6)
    md_to_doc(doc, (base / "artist-ko.md").read_text(encoding="utf-8"))

    section("2. Artist Introduction (English)")
    md_to_doc(doc, (base / "artist-en.md").read_text(encoding="utf-8"))

    section("3. 앨범 소개 (국문)")
    md_to_doc(doc, (base / "album-ko.md").read_text(encoding="utf-8"))

    h4 = add_heading(doc, "4. Album Description (English)", size=13)
    h4.paragraph_format.page_break_before = True
    md_to_doc(doc, (base / "album-en.md").read_text(encoding="utf-8"))

    p = section("5. 보도자료")
    p.paragraph_format.space_after = Pt(8)
    add_body(doc, "배포용 아티스트 소개 · 앨범 소개 · 수록곡 · 문의", size=9, after=12)
    md_to_doc(doc, (base / "press-ko.md").read_text(encoding="utf-8"))

    section("6. 기본 정보")
    info = [
        ("아티스트명", f"{a['nameKo']} / {a['nameEn']}"),
        ("앨범명", f"{r['titleKo']} / {r['titleEn']}"),
        ("앨범종류", f"{r['typeKo']} ({r['type']})"),
        ("장르", f"{r['genreKo']} ({r['genre']})"),
        ("발매일", fmt_date(r["releaseDate"])),
        ("제작", f"{r['labelKo']} ({r['label']})"),
        ("유통", "바른음원협동조합"),
        ("문의", f"{rel['contact']['managerName']} / {rel['contact']['phone']} / {rel['contact']['email']}"),
    ]
    track = rel["tracks"][0]
    credits = [
        ("작사", f"{track['lyrics']} ({track['lyricsEn']})"),
        ("작곡", f"{track['composer']} ({track['composerEn']})"),
        ("편곡", f"{track['arranger']} ({track['arrangerEn']})"),
        ("재생시간", track.get("durationExact") and f"{track['duration']} ({track['durationExact']}초)" or track["duration"]),
        ("ISRC", track.get("isrc", "")),
        ("앨범코드", rel.get("mims", {}).get("albumCode", "")),
        ("곡코드", rel.get("mims", {}).get("trackCode", "")),
        ("음원 규격", "WAV 1,411kbps (44.1kHz/16bit/2ch) · MP3 320kbps"),
        ("AI 사용여부", "미사용 (N)"),
    ]
    for k, v in info:
        p = doc.add_paragraph()
        run = p.add_run(f"{k}  ")
        set_run_font(run, size=10, bold=True)
        run2 = p.add_run(v)
        set_run_font(run2, size=10)
        p.paragraph_format.space_after = Pt(3)

    add_heading(doc, "크레딧 · 식별정보", size=11, space_before=14)
    for k, v in credits:
        if not v:
            continue
        p = doc.add_paragraph()
        run = p.add_run(f"{k}  ")
        set_run_font(run, size=10, bold=True)
        run2 = p.add_run(v)
        set_run_font(run2, size=10)
        p.paragraph_format.space_after = Pt(3)

    doc.save(str(out_dir / "04_아티스트소개_앨범소개.docx"))


def build_tracklist_xlsx(rel, out_dir):
    from openpyxl import load_workbook

    src = ROOT / "templates" / "바른음원협동조합_트랙리스트양식.xlsx"
    wb = load_workbook(str(src))
    a, r = rel["artist"], rel["release"]
    track = rel["tracks"][0]

    dom = wb["트랙리스트(국내)"] if "트랙리스트(국내)" in wb.sheetnames else wb.worksheets[0]
    intl = wb["트랙리스트(해외)"] if "트랙리스트(해외)" in wb.sheetnames else wb.worksheets[1]

    cols = ["A", "B", "C", "D", "E", "F", "G", "H", "I", "J", "K"]

    def row_values(name, en=False):
        return [
            r["titleKo"],           # A 앨범명
            track["titleTrack"],    # B 타이틀곡 Y
            track["no"],            # C 트랙
            track["titleKo"],       # D 곡목
            name,                   # E 아티스트명
            track["lyricsEn"] if en else track["lyrics"],        # F 작사
            track["composerEn"] if en else track["composer"],    # G 작곡
            track["arrangerEn"] if en else track["arranger"],    # H 편곡
            r["label"] if en else r["labelKo"],                  # I 기획사명
            track["genre"],         # J 장르
            blank(track["duration"]),  # K 곡 길이
        ]

    def blank(v):
        return "" if not v or v == "TODO" else v

    ai = "Y" if rel["release"].get("aiUsed") else "N"

    # 양식에 남아 있는 예시값·빈 행을 먼저 비운다(2~13행은 곡 자리).
    for sheet in (dom, intl):
        for row in sheet.iter_rows(min_row=2, max_row=13, max_col=sheet.max_column):
            for cell in row:
                if cell.row != 14:
                    cell.value = None

    for sheet, name, en in ((dom, a["nameKo"], False), (intl, a["nameEn"] or a["nameKo"], True)):
        for col, val in zip(cols, row_values(name, en)):
            sheet[f"{col}2"] = val
        # ISRC는 해외 시트에만 있다(L열)
        if "ISRC코드" in [c.value for c in sheet[1]]:
            sheet["L2"] = blank(track["isrc"])
        # AI 사용여부 — 유통사가 요구한 필수 칸. 빈칸으로 두지 않는다.
        ai_col = ("M" if "ISRC코드" in [c.value for c in sheet[1]] else "L")
        header = sheet[f"{ai_col}1"]
        header.value = "AI 사용여부"
        header._style = sheet["A1"]._style
        sheet[f"{ai_col}2"] = ai
        sheet[f"{ai_col}2"]._style = sheet["A2"]._style
        # 영문 이름과 ISRC가 잘리지 않도록 열 폭을 넓힌다
        widths = {"A": 20, "B": 9, "C": 7, "D": 20, "E": 13, "F": 16,
                  "G": 16, "H": 17, "I": 15, "J": 10, "K": 9}
        for col, w in widths.items():
            sheet.column_dimensions[col].width = w
        if ai_col == "M":
            sheet.column_dimensions["L"].width = 20
        sheet.column_dimensions[ai_col].width = 12
        # 입력 안내(필수 체크)를 14행 안내문에 덧붙인다
        note = sheet["A14"]
        if note.value and "AI 사용여부 칸은" not in str(note.value):
            note.value = str(note.value) + "\n4. AI 사용여부 칸은 Y/N 중 하나를 반드시 기입(미사용도 N으로 표시)"
        # 안내문이 4줄이 되었으니 행 높이를 늘린다
        sheet.row_dimensions[14].height = 85
        # 인쇄 레이아웃: 가로 1페이지에 맞춘다
        sheet.page_setup.orientation = "landscape"
        sheet.page_setup.fitToWidth = 1
        sheet.page_setup.fitToHeight = 1
        sheet.sheet_properties.pageSetUpPr.fitToPage = True

    wb.save(str(out_dir / "02_트랙리스트.xlsx"))


def copy_assets(rel, slug, out_dir):
    adir = ROOT / "artists" / slug / "assets"
    cover = adir / "cover.jpg"
    if cover.exists():
        shutil.copy2(cover, out_dir / "05_커버.jpg")
    artist = adir / "artist.jpg"
    if artist.exists():
        shutil.copy2(artist, out_dir / "06_아티스트사진.jpg")


def main():
    slug = sys.argv[1] if len(sys.argv) > 1 else "k-another-me"
    rel = load(slug)
    out_dir = ROOT / "artists" / slug / "out"
    out_dir.mkdir(parents=True, exist_ok=True)

    build_request_doc(rel, out_dir)
    build_tracklist_xlsx(rel, out_dir)
    build_lyrics_doc(rel, slug, out_dir)
    build_intro_doc(rel, slug, out_dir)
    copy_assets(rel, slug, out_dir)

    print(f"built -> {out_dir}")
    for f in sorted(out_dir.iterdir()):
        print("  ", f.name)


if __name__ == "__main__":
    main()
