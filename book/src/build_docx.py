# -*- coding: utf-8 -*-
import os
from docx import Document
from docx.shared import Pt, Mm, RGBColor
from docx.enum.section import WD_ORIENT
from docx.enum.text import WD_BREAK, WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_ROW_HEIGHT_RULE
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from content import DAYS

OUT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
FONT = "Malgun Gothic"
PURPLE, CORAL, NAVY, ROSE, GRAY, DARK = "5B3F8C", "C4573A", "2F4F9E", "E0546B", "8A8798", "2B2F3A"

doc = Document()
sec = doc.sections[0]
sec.orientation = WD_ORIENT.LANDSCAPE
sec.page_width, sec.page_height = Mm(297), Mm(210)
for m in ("left_margin", "right_margin"): setattr(sec, m, Mm(8))
sec.top_margin = Mm(8); sec.bottom_margin = Mm(6)
st = doc.styles["Normal"]; st.font.name = FONT; st.font.size = Pt(10)
st.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
st.paragraph_format.space_after = Pt(0); st.paragraph_format.space_before = Pt(0)

def shade(el_pr, fill):
    shd = OxmlElement("w:shd"); shd.set(qn("w:val"), "clear"); shd.set(qn("w:color"), "auto"); shd.set(qn("w:fill"), fill)
    el_pr.append(shd)

def run(p, text, size=10, bold=False, color=DARK, fill=None):
    r = p.add_run(text); r.font.size = Pt(size); r.bold = bold; r.font.color.rgb = RGBColor.from_string(color)
    r.font.name = FONT; r._element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
    if fill: shade(r._element.rPr, fill)
    return r

def para(cell, text="", size=10, bold=False, color=DARK, before=0, after=0, first=False, fill=None):
    p = cell.paragraphs[0] if first else cell.add_paragraph()
    p.paragraph_format.space_before = Pt(before); p.paragraph_format.space_after = Pt(after)
    if text: run(p, text, size, bold, color, fill)
    return p

def border(p, side="bottom", color="8A8798", val="dotted", sz=6):
    pPr = p._p.get_or_add_pPr(); b = OxmlElement("w:pBdr")
    for sd in ((side, "between") if side == "bottom" else (side,)):
        e = OxmlElement(f"w:{sd}")
        e.set(qn("w:val"), val); e.set(qn("w:sz"), str(sz)); e.set(qn("w:space"), "1"); e.set(qn("w:color"), color)
        b.append(e)
    pPr.append(b)

def write_line(cell, color):
    p = cell.add_paragraph(); p.paragraph_format.space_before = Pt(0); p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = Pt(25); run(p, " ", 10); border(p, color=color); return p

def pill(cell, label, note, bg, before=3):
    p = cell.add_paragraph(); p.paragraph_format.space_before = Pt(before); p.paragraph_format.space_after = Pt(1)
    run(p, f" {label} ", 8, True, "FFFFFF", bg); run(p, "  " + note, 9, False, "444444")

def cell_fill(cell, fill):
    shade(cell._tc.get_or_add_tcPr(), fill)

def cell_margins(cell, l=380, r=380, t=260, b=100):
    tcPr = cell._tc.get_or_add_tcPr(); m = OxmlElement("w:tcMar")
    for k, v in (("top", t), ("left", l), ("bottom", b), ("right", r)):
        e = OxmlElement(f"w:{k}"); e.set(qn("w:w"), str(v)); e.set(qn("w:type"), "dxa"); m.append(e)
    tcPr.append(m)

def no_borders(tbl):
    tblPr = tbl._tbl.tblPr; b = OxmlElement("w:tblBorders")
    for k in ("top","left","bottom","right","insideH","insideV"):
        e = OxmlElement(f"w:{k}"); e.set(qn("w:val"), "nil"); b.append(e)
    tblPr.append(b)

def spread(left_title, left_sub, right_title, right_sub, left_fn, right_fn, rfill="FFF5EF", first=False):
    if not first:
        doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
        # remove the empty line height
        doc.paragraphs[-1].paragraph_format.line_spacing = Pt(1)
    t = doc.add_table(rows=1, cols=2); t.autofit = False; no_borders(t)
    row = t.rows[0]; row.height = Mm(193); row.height_rule = WD_ROW_HEIGHT_RULE.EXACTLY
    for c in row.cells: c.width = Mm(140.5); cell_margins(c)
    L, R = row.cells
    cell_fill(R, rfill)
    for cell, ttl, sub, col in ((L, left_title, left_sub, PURPLE), (R, right_title, right_sub, CORAL)):
        p = para(cell, ttl, 14, True, col, first=True); run(p, "     " + sub, 8.5, False, GRAY); border(p, color=col, val="single", sz=10)
    left_fn(L); right_fn(R)

def item_gap(cell, color):
    p = para(cell, "", 4, before=4); border(p, color=color, val="dashed", sz=4)

def left_items(n, items):
    def f(cell):
        for k, it in enumerate(items):
            tag, ko, mean, en, enko, words, ap = it
            if k: item_gap(cell, "CFCADD")
            para(cell, f" {tag} {n}-{k+1} ", 8, True, "FFFFFF", before=8, fill="7A5EA8")
            para(cell, ko, 12 if len(ko) > 34 else 14.5, True, before=4, after=2)
            para(cell, mean, 9.5, False, "555A6B", after=2)
            pill(cell, "따라쓰기", "위 문장을 또박또박 써 봐요.", NAVY)
            write_line(cell, "8A8798"); write_line(cell, "8A8798")
            pill(cell, "적용하기", ap, ROSE, before=5)
            for _ in range(3): write_line(cell, "8A8798")
    return f

def right_items(n, items):
    def f(cell):
        for k, it in enumerate(items):
            tag, ko, mean, en, enko, words, ap = it
            if k: item_gap(cell, "E6C9BD")
            para(cell, f" English {n}-{k+1} ", 8, True, "FFFFFF", before=8, fill="E0795B")
            para(cell, en, 11.5 if len(en) > 60 else 13.5, True, before=4, after=2)
            para(cell, enko, 9.5, False, "555A6B", after=2)
            para(cell, " " + words + " ", 8.5, False, "7A5EA8", after=2, fill="F3EFFA")
            pill(cell, "따라쓰기", "영어 문장을 그대로 써 봐요.", NAVY)
            write_line(cell, "B79A8D"); write_line(cell, "B79A8D")
            pill(cell, "적용하기", "왼쪽에 쓴 내 이야기를 영어로 써 봐요.", ROSE, before=5)
            write_line(cell, "B79A8D"); write_line(cell, "B79A8D")
    return f

# --- 표지 ---
t = doc.add_table(rows=1, cols=1); no_borders(t); r = t.rows[0]; r.height = Mm(193); r.height_rule = WD_ROW_HEIGHT_RULE.EXACTLY
c = r.cells[0]; c.width = Mm(281); cell_fill(c, PURPLE)
from docx.enum.table import WD_ALIGN_VERTICAL
c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
for txt, sz, b, bef in (("MIRACLE SUMMER SPECIAL", 12, False, 0), ("속담과 채근담으로 배우는", 26, True, 14), ("영어 표현 30일", 26, True, 0),
                        ("30 Days of Wise Words in Korean and English", 12, False, 10), ("이름  ____________________", 11, False, 50)):
    p = para(c, txt, sz, b, "FFFFFF", before=bef, first=(txt.startswith("MIRACLE"))); p.alignment = WD_ALIGN_PARAGRAPH.CENTER

# --- 안내 ---
def how_left(cell):
    para(cell, "이렇게 공부해요", 15, True, PURPLE, before=10, after=8)
    para(cell, "하루에 문장 2개를 만나요. 왼쪽은 우리말, 오른쪽은 영어예요. 하루 10~15분이면 충분해요.", 10.5, after=10)
    for s in ("1. 읽기   문장과 풀이를 소리 내어 읽어요.", "2. 따라쓰기   천천히, 또박또박 써요.", "3. 적용하기   내 경험이나 생각으로 바꿔 써요.", "4. 영어로 써 보기   왼쪽에 쓴 내 이야기를 오른쪽에 영어로 써 봐요."):
        para(cell, s, 10.5, before=3, after=5, fill="F3EFFA")
    para(cell, "정답은 없어요. 어제보다 조금 더 쓰면 충분해요. 영어가 어려우면 한글로 먼저 쓰고, 아는 단어부터 영어로 바꿔 보세요.", 10.5, before=12)
def how_right(cell):
    para(cell, "영어 문장 만들기 도우미", 15, True, CORAL, before=10, after=8)
    for s in ("I like ______ because ______.", "I will ______ today.", "When I ______, I feel ______.", "I learned that ______.", "My friend and I ______ together."):
        para(cell, s, 12, before=4, after=8, fill="FFE9DF")
    para(cell, "위 틀에 내 이야기를 넣으면 한 문장이 완성돼요. 단어는 각 문장 아래 단어 칸을 참고하세요.", 10.5, before=6)
    para(cell, "안내: '채근담'은 400여 년 전 중국의 홍자성(홍응명)이 쓴 책이에요. 16~30일의 첫 문장은 그 책의 진짜 문장을 쉬운 우리말로 옮긴 것이고, 영어는 3~4학년이 읽기 쉽게 풀어 쓴 것이라 글자 그대로의 번역과는 조금 다를 수 있어요. 속담의 영어는 뜻이 비슷한 영어 표현이에요.", 8.5, False, GRAY, before=16)

def how_spread():
    # simple: two-cell table without title bars
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE); doc.paragraphs[-1].paragraph_format.line_spacing = Pt(1)
    t = doc.add_table(rows=1, cols=2); t.autofit = False; no_borders(t)
    row = t.rows[0]; row.height = Mm(193); row.height_rule = WD_ROW_HEIGHT_RULE.EXACTLY
    for c in row.cells: c.width = Mm(140.5); cell_margins(c)
    cell_fill(row.cells[1], "FFF5EF")
    how_left(row.cells[0]); how_right(row.cells[1])
how_spread()

# --- 차례 ---
def idx(part):
    def f(cell):
        for n, d in part:
            p = para(cell, f"☐ {n:>2}   ", 8.5, True, PURPLE, before=5)
            run(p, d[0][1], 8.5, True); run(p, "  " + d[0][3], 7.5, False, GRAY)
            p2 = para(cell, "", 8.5); run(p2, "          " + d[1][1], 8.5, True); run(p2, "  " + d[1][3], 7.5, False, GRAY)
            border(p2, color="E5E1EF", val="single", sz=4)
    return f
days = list(enumerate(DAYS, 1))
doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE); doc.paragraphs[-1].paragraph_format.line_spacing = Pt(1)
spread("차례 1", "1~15일 · 속담", "차례 2", "16~30일 · 채근담과 영어 속담", idx(days[:15]), idx(days[15:]), first=True)

# --- 30일 ---
for n, d in days:
    spread(f"DAY {n:02d}", "오늘의 문장", f"DAY {n:02d}", "In English", left_items(n, d), right_items(n, d))

# --- 돌아보기 ---
def fav_left(cell):
    for k in (1, 2, 3):
        para(cell, f"마음에 남은 문장 {k}", 10.5, True, before=10)
        for _ in range(4): write_line(cell, "8A8798")
def fav_right(cell):
    for ttl, nl in (("영어로 한 문장 써 보기: 30일 동안 내가 배운 것", 3), ("앞으로 매일 해 보고 싶은 것 (영어 또는 한글)", 3), ("나에게 한마디", 2)):
        para(cell, ttl, 10.5, True, before=10)
        for _ in range(nl): write_line(cell, "B79A8D")
spread("30일 돌아보기", "나의 기록", "30일 돌아보기", "Looking Back", fav_left, fav_right)

path = os.path.join(OUT, "미라클_속담채근담_영어30일.docx")
doc.save(path); print(path)
