# -*- coding: utf-8 -*-
import os
from content import DAYS, ORIG
OUT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
head = ["일차","번호","구분","한문 원문(채근담 전집)","우리말 문장","쉬운 풀이","영어 문장","영어의 우리말 뜻","단어","적용하기 질문","원장님 확인(O/수정)"]
rows = [[n, k+1, it[0], (ORIG.get(n, "") if k == 0 else ""), *it[1:], ""] for n, d in enumerate(DAYS, 1) for k, it in enumerate(d)]
try:
    from openpyxl import Workbook
    from openpyxl.styles import Font, Alignment, PatternFill
    wb = Workbook(); ws = wb.active; ws.title = "30일 문장표"
    ws.append(head)
    for r in rows: ws.append(r)
    for c in ws[1]:
        c.font = Font(bold=True, color="FFFFFF"); c.fill = PatternFill("solid", fgColor="5B3F8C")
    for col, w in zip("ABCDEFGHIJK", (6,6,12,40,34,40,40,34,40,40,16)): ws.column_dimensions[col].width = w
    for row in ws.iter_rows(min_row=1):
        for c in row: c.alignment = Alignment(wrap_text=True, vertical="top")
    ws.freeze_panes = "A2"
    p = os.path.join(OUT, "확인용_문장표.xlsx"); wb.save(p)
except ImportError:
    import csv
    p = os.path.join(OUT, "확인용_문장표.csv")
    with open(p, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f); w.writerow(head); w.writerows(rows)
print(p)
