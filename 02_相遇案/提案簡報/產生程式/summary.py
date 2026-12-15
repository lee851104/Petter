# 第 2 頁「提案摘要」：一張圖講完——人的特徵 × 牠的特徵 → AI 比對 → 合拍度
# 下方一排三個量化成效

from journey import PERSON, CAT

W, H = 1712, 384
CX, CY, CR = W / 2, 208, 120
ROWS = [138, 198, 258, 318]
PAIRS = [  # 人, 牠, 配對顏色
    ('每天常在家', '很黏人', '#E8602F'),
    ('第一次養', '好照顧', '#0E8A7E'),
    ('住公寓', '很安靜', '#5B6CC8'),
    ('家裡有小孩', '很親人', '#C2410C'),
]
CW = 460            # 左右卡片寬
CHIP_W, CHIP_H = 380, 52


def hero():
    g = []
    # 卡片
    for x0, fill, stroke in ((0, '#F3F5F9', '#DCE1EA'), (W - CW, '#FFF5EA', '#F8D4AE')):
        g.append(f'<rect x="{x0}" y="0" width="{CW}" height="{H}" rx="30" fill="{fill}" stroke="{stroke}" stroke-width="2"/>')
    g.append(f'<g transform="translate(70 66) scale(1.9)">{PERSON}</g>'
             f'<text x="118" y="78" class="sm-ct">你的特徵</text>')
    g.append(f'<g transform="translate({W-CW+74} 72) scale(1.9)">{CAT}</g>'
             f'<text x="{W-CW+124}" y="78" class="sm-ct" style="fill:#B8530A">牠的特徵</text>')
    # 連線（先畫，壓在晶片和圓下面）
    lx, rx = 40 + CHIP_W, W - 40 - CHIP_W
    for (h, p, c), y in zip(PAIRS, ROWS):
        ey = CY + (y - 228) * 0.42
        ax = CX - CR * (1 - ((ey - CY) / CR) ** 2) ** .5
        bx = 2 * CX - ax
        g.append(f'<path d="M{lx} {y} C{lx+150} {y}, {ax-120} {ey:.0f}, {ax:.0f} {ey:.0f}" stroke="{c}" stroke-width="6" fill="none" stroke-linecap="round" opacity=".75"/>'
                 f'<path d="M{rx} {y} C{rx-150} {y}, {bx+120} {ey:.0f}, {bx:.0f} {ey:.0f}" stroke="{c}" stroke-width="6" fill="none" stroke-linecap="round" opacity=".75"/>')
    # 特徵晶片
    for (h, p, c), y in zip(PAIRS, ROWS):
        for x0, t in ((40, h), (W - 40 - CHIP_W, p)):
            g.append(f'<rect x="{x0}" y="{y-CHIP_H/2}" width="{CHIP_W}" height="{CHIP_H}" rx="26" fill="#fff" stroke="{c}" stroke-width="3"/>'
                     f'<circle cx="{x0+34}" cy="{y}" r="11" fill="{c}"/>'
                     f'<text x="{x0+60}" y="{y+11}" class="sm-chip">{t}</text>')
    g.append(f'<text x="{CW/2}" y="{H-14}" text-anchor="middle" class="sm-more">… 共 8 項</text>'
             f'<text x="{W-CW/2}" y="{H-14}" text-anchor="middle" class="sm-more">… 共 6 項</text>')
    # 中間 AI
    g.append(f'<circle cx="{CX}" cy="{CY}" r="{CR+26}" fill="none" stroke="#F4B183" stroke-width="2" stroke-dasharray="4 10"/>'
             f'<circle cx="{CX}" cy="{CY}" r="{CR}" fill="url(#smAI)"/>'
             f'<text x="{CX}" y="{CY-50}" text-anchor="middle" class="sm-ai1">AI 比對特徵</text>'
             f'<text x="{CX}" y="{CY+30}" text-anchor="middle" class="sm-ai2">94<tspan class="sm-ai2s">%</tspan></text>'
             f'<text x="{CX}" y="{CY+68}" text-anchor="middle" class="sm-ai3">合拍度</text>')
    defs = ('<defs><linearGradient id="smAI" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#F03E4D"/>'
            '<stop offset="1" stop-color="#EA6A12"/></linearGradient></defs>')
    return f'<svg class="sm-hero" viewBox="0 0 {W} {H}" width="100%">{defs}{"".join(g)}</svg>'


def summary_slide(ic, footer):
    cards = [  # 階段, 痛點, AI 解法, 指標, 現況, 目標
        ('認養前', '沒評估就帶回家', 'AI 評估準備度＋試算開銷', '試算開銷', '未要求', '100<small>%</small>'),
        ('認養時', '憑照片挑，不合就退', 'AI 比對特徵，只推合拍的', '30 天內退養', '10%', '5<small>%</small>'),
        ('認養後', '送出後就無法追蹤', 'AI 判讀回報，有風險就通知', '按時回報率', '難統計', '70<small>%</small>'),
    ]
    k = ''.join(f'''<div class="sm-k">
        <div class="sm-pain"><span>{st}</span>{ic("x", 26, "#D32F3A", 3.2)}{pain}</div>
        <div class="sm-fix">{ic("spark", 22, "#E8602F", 2.2)}{fix}</div>
        <div class="sm-r"><em>{m}</em><s>{now}</s>{ic("arrow", 28, "#0E8A7E", 3)}<b>{num}</b></div></div>'''
                for st, pain, fix, m, now, num in cards)
    return f'''<section class="slide">
  <div class="sec-header reveal d1"><span class="sec-num">1</span><span class="sec-label">提案摘要</span></div>
  <h2 class="slide-title reveal d2">AI 比對人和牠的特徵，算出<span class="red">「合拍度」</span></h2>
  <div class="slide-body" style="justify-content:flex-start;gap:24px;padding-top:4px">
    <div class="reveal d2">{hero()}</div>
    <div class="sm-row reveal d3">{k}</div>
  </div>
  {footer(page="02")}
</section>'''


SUMMARY_CSS = '''
  /* ===== 提案摘要：特徵 → 合拍度 ===== */
  .sm-hero { display:block; }
  .sm-ct { font-size:34px; font-weight:900; fill:#3c4a63; }
  .sm-chip { font-size:30px; font-weight:800; fill:#1B2230; }
  .sm-more { font-size:20px; font-weight:700; fill:#98A2B3; }
  .sm-ai1 { font-size:26px; font-weight:800; fill:#FFE7D6; }
  .sm-ai2 { font-family:var(--font-num); font-size:92px; font-weight:800; fill:#fff; }
  .sm-ai2s { font-size:48px; }
  .sm-ai3 { font-size:32px; font-weight:900; fill:#fff; }
  .sm-row { display:grid; grid-template-columns:repeat(3,1fr); gap:26px; }
  .sm-k { background:#fff; border:2px solid #E6EAF2; border-radius:24px; padding:22px 28px 18px; box-shadow:var(--shadow-card); display:flex; flex-direction:column; gap:14px; }
  .sm-pain { display:flex; align-items:center; gap:10px; font-size:30px; font-weight:900; color:#B42318; }
  .sm-pain span { font-size:18px; font-weight:900; color:#fff; background:#3c4a63; border-radius:999px; padding:4px 14px; margin-right:6px; white-space:nowrap; }
  .sm-fix { display:flex; align-items:center; gap:8px; font-size:21px; font-weight:800; color:#C2410C; background:#FFF4EA; border-radius:12px; padding:8px 14px; }
  .sm-r { display:flex; align-items:center; gap:12px; margin-top:4px; padding-top:10px; border-top:1px dashed #E3E7EE; }
  .sm-r em { font-style:normal; font-size:22px; font-weight:900; color:#1B2230; margin-right:auto; }
  .sm-r s { font-size:24px; font-weight:800; color:#98A2B3; text-decoration-thickness:2px; white-space:nowrap; }
  .sm-r b { font-family:var(--font-num); font-size:54px; font-weight:800; color:#0D8A7B; line-height:1; white-space:nowrap; }
  .sm-r b small { font-size:24px; }
  .sm-note { text-align:right; font-size:15px; color:var(--dim); font-weight:600; }
'''
