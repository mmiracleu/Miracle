# -*- coding: utf-8 -*-
import html, subprocess, os, sys
from content import DAYS
OUT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
h = html.escape

CSS = """
@page { size: 297mm 210mm; margin: 0 }
* { box-sizing: border-box; margin:0; padding:0 }
body { font-family: 'NanumSquareRound','Noto Sans CJK KR',sans-serif; color:#2b2f3a; }
.spread { width:297mm; height:210mm; display:flex; page-break-after:always; overflow:hidden }
.pg { width:148.5mm; height:210mm; padding:11mm 13mm 9mm; position:relative; display:flex; flex-direction:column }
.L { background:#ffffff; border-right:0.3mm solid #dcd8e8 }
.R { background:#fff5ef }
.top { display:flex; justify-content:space-between; align-items:baseline; border-bottom:0.5mm solid #7a5ea8; padding-bottom:2mm; margin-bottom:3mm }
.R .top { border-color:#e0795b }
.day { font-weight:800; font-size:13pt; color:#5b3f8c; letter-spacing:.5pt }
.R .day { color:#c4573a }
.sub { font-size:8.5pt; color:#8a8798 }
.item { flex:1; display:flex; flex-direction:column; padding-top:1mm }
.item + .item { border-top:0.3mm dashed #cfcadd; margin-top:2mm; padding-top:3mm }
.R .item + .item { border-color:#e6c9bd }
.tag { font-size:8pt; color:#fff; background:#7a5ea8; border-radius:3mm; padding:0.6mm 3mm; align-self:flex-start; margin-bottom:2mm }
.R .tag { background:#e0795b }
.big { font-weight:800; font-size:14.5pt; line-height:1.35; margin-bottom:1.5mm }
.R .big { font-size:13.5pt; line-height:1.3 }
.big.sm { font-size:12pt; line-height:1.35 }
.R .big.sm { font-size:11.5pt }
.mean { font-size:9.5pt; color:#555a6b; line-height:1.4; margin-bottom:2.5mm }
.words { font-size:8.5pt; color:#7a5ea8; background:#f3effa; border-radius:2mm; padding:1.2mm 2.5mm; margin-bottom:2.5mm }
.pill { display:inline-block; font-size:8pt; font-weight:700; color:#fff; border-radius:3mm; padding:0.5mm 3mm; margin:1mm 0 0 }
.p1 { background:#2f4f9e } .p2 { background:#e0546b }
.q { font-size:9pt; color:#444; margin:1mm 0 0 1mm; display:inline }
.line { height:8.6mm; border-bottom:0.35mm dotted #8a8798 }
.R .line { border-color:#b79a8d }
.foot { position:absolute; bottom:4mm; left:0; right:0; text-align:center; font-size:7pt; letter-spacing:2pt; color:#a8a3b8 }
.hint { font-size:8.5pt; color:#8a8798; margin:1mm 0 0 1mm }
/* cover & extra pages */
.cover { background:#5b3f8c; color:#fff; justify-content:center; align-items:center; text-align:center }
.cover h1 { font-size:26pt; line-height:1.35; font-weight:800; margin:6mm 0 4mm }
.cover .en { font-size:12pt; letter-spacing:1pt; opacity:.9 }
.cover .nm { margin-top:22mm; font-size:11pt }
.cover .nm span { display:inline-block; width:60mm; border-bottom:0.4mm solid #fff; margin-left:3mm }
h2 { font-size:15pt; color:#5b3f8c; margin-bottom:4mm }
.how p { font-size:10.5pt; line-height:1.7; margin-bottom:3mm }
.how .box { background:#f3effa; border-radius:3mm; padding:4mm; margin:4mm 0; font-size:10pt; line-height:1.8 }
.how .starter { font-size:11pt; line-height:2 }
table.idx { width:100%; border-collapse:collapse; font-size:7.6pt }
table.idx td { border-bottom:0.2mm solid #e5e1ef; padding:1.6mm 1mm; vertical-align:top; line-height:1.45 }
table.idx td.d { color:#7a5ea8; font-weight:800; width:9mm; white-space:nowrap }
.ck { display:inline-block; width:3mm; height:3mm; border:0.3mm solid #8a8798; margin-right:1.5mm; vertical-align:middle }
.fav { margin-bottom:5mm }
.fav b { font-size:10.5pt }
"""

def lines(n): return "".join('<div class="line"></div>' for _ in range(n))

def left_item(i, it):
    tag, ko, mean, en, enko, words, ap = it
    return f'''<div class="item"><span class="tag">{h(tag)} {i}</span>
<div class="big{' sm' if len(ko)>34 else ''}">{h(ko)}</div><div class="mean">{h(mean)}</div>
<div><span class="pill p1">따라쓰기</span> <span class="q">위 문장을 또박또박 써 봐요.</span></div>{lines(2)}
<div style="margin-top:2.5mm"><span class="pill p2">적용하기</span> <span class="q">{h(ap)}</span></div>{lines(3)}</div>'''

def right_item(i, it):
    tag, ko, mean, en, enko, words, ap = it
    return f'''<div class="item"><span class="tag">English {i}</span>
<div class="big{' sm' if len(en)>60 else ''}">{h(en)}</div><div class="mean">{h(enko)}</div>
<div class="words">{h(words)}</div>
<div><span class="pill p1">따라쓰기</span> <span class="q">영어 문장을 그대로 써 봐요.</span></div>{lines(2)}
<div style="margin-top:2.5mm"><span class="pill p2">적용하기</span> <span class="q">왼쪽에 쓴 내 이야기를 영어로 써 봐요.</span></div>{lines(2)}</div>'''

def day_spread(n, items):
    L = "".join(left_item(f"{n}-{k+1}", it) for k, it in enumerate(items))
    R = "".join(right_item(f"{n}-{k+1}", it) for k, it in enumerate(items))
    return f'''<div class="spread">
<div class="pg L"><div class="top"><span class="day">DAY {n:02d}</span><span class="sub">오늘의 문장</span></div>{L}<div class="foot">MIRACLE</div></div>
<div class="pg R"><div class="top"><span class="day">DAY {n:02d}</span><span class="sub">In English</span></div>{R}<div class="foot">MIRACLE</div></div></div>'''

def cover():
    return '''<div class="spread"><div class="pg cover" style="width:297mm"><div>
<div class="en">MIRACLE SUMMER SPECIAL</div><h1>속담과 채근담으로 배우는<br>영어 표현 30일</h1>
<div class="en">30 Days of Wise Words in Korean and English</div>
<div class="nm">이름 <span></span></div></div></div></div>'''

def how():
    left = '''<div class="pg L how"><h2>이렇게 공부해요</h2>
<p>하루에 문장 2개를 만나요. 왼쪽은 우리말, 오른쪽은 영어예요. 하루 10~15분이면 충분해요.</p>
<div class="box"><b>1. 읽기</b> 문장과 풀이를 소리 내어 읽어요.<br><b>2. 따라쓰기</b> 천천히, 또박또박 써요.<br><b>3. 적용하기</b> 내 경험이나 생각으로 바꿔 써요.<br><b>4. 영어로 써 보기</b> 왼쪽에 쓴 내 이야기를 오른쪽에 영어로 써 봐요.</div>
<p>정답은 없어요. 어제보다 조금 더 쓰면 충분해요. 영어가 어려우면 한글로 먼저 쓰고, 아는 단어부터 영어로 바꿔 보세요.</p>
<div class="foot">MIRACLE</div></div>'''
    right = '''<div class="pg R how"><h2>영어 문장 만들기 도우미</h2>
<div class="box starter">I like ______ because ______.<br>I will ______ today.<br>When I ______, I feel ______.<br>I learned that ______.<br>My friend and I ______ together.</div>
<p>위 틀에 내 이야기를 넣으면 한 문장이 완성돼요. 단어는 각 문장 아래 단어 칸을 참고하세요.</p>
<p style="font-size:8.5pt;color:#8a8798;margin-top:8mm">안내: '채근담'은 400여 년 전 중국의 홍자성(홍응명)이 쓴 책이에요. 16~30일의 첫 문장은 그 책의 진짜 문장을 쉬운 우리말로 옮긴 것이고, 영어는 3~4학년이 읽기 쉽게 풀어 쓴 것이라 글자 그대로의 번역과는 조금 다를 수 있어요. 속담의 영어는 뜻이 비슷한 영어 표현이에요.</p>
<div class="foot">MIRACLE</div></div>'''
    return f'<div class="spread">{left}{right}</div>'

def index():
    def tbl(part):
        out = '<table class="idx">'
        for n, d in part:
            out += (f'<tr><td class="d"><span class="ck"></span>{n}</td><td>'
                    f'<b>{h(d[0][1])}</b> <span style="color:#8a8798">{h(d[0][3])}</span><br>'
                    f'<b>{h(d[1][1])}</b> <span style="color:#8a8798">{h(d[1][3])}</span></td></tr>')
        return out + '</table>'
    days = list(enumerate(DAYS, 1))
    return (f'<div class="spread"><div class="pg L"><div class="top"><span class="day">차례 1</span><span class="sub">1~15일 · 속담</span></div>{tbl(days[:15])}<div class="foot">MIRACLE</div></div>'
            f'<div class="pg R"><div class="top"><span class="day">차례 2</span><span class="sub">16~30일 · 채근담과 영어 속담</span></div>{tbl(days[15:])}<div class="foot">MIRACLE</div></div></div>')

def final():
    favs = "".join(f'<div class="fav"><b>마음에 남은 문장 {k}</b>{lines(4)}</div>' for k in (1,2,3))
    r = f'<div class="pg R"><div class="top"><span class="day">30일 돌아보기</span><span class="sub">Looking Back</span></div>' + \
        '<div class="fav"><b>영어로 한 문장 써 보기: 30일 동안 내가 배운 것</b>' + lines(3) + '</div>' + \
        '<div class="fav"><b>앞으로 매일 해 보고 싶은 것 (영어 또는 한글)</b>' + lines(3) + '</div>' + \
        '<div class="fav"><b>나에게 한마디</b>' + lines(2) + '</div><div class="foot">MIRACLE</div></div>'
    l = f'<div class="pg L"><div class="top"><span class="day">30일 돌아보기</span><span class="sub">나의 기록</span></div>{favs}<div class="foot">MIRACLE</div></div>'
    return f'<div class="spread">{l}{r}</div>'

def build():
    body = cover() + how() + index() + "".join(day_spread(n+1, d) for n, d in enumerate(DAYS)) + final()
    doc = f'<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><title>미라클 영어 표현 30일</title><style>{CSS}</style></head><body>{body}</body></html>'
    hp = os.path.join(OUT, "book_print.html")
    open(hp, "w", encoding="utf-8").write(doc)
    pdf = os.path.join(OUT, "미라클_속담채근담_영어30일.pdf")
    subprocess.run(["/opt/pw-browsers/chromium","--headless","--no-sandbox","--disable-gpu","--no-pdf-header-footer",
                    f"--print-to-pdf={pdf}", hp], check=True, capture_output=True)
    os.remove(hp)
    print(pdf)

if __name__ == "__main__": build()
