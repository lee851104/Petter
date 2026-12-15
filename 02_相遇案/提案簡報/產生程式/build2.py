import re, sys, io, base64
from PIL import Image

import os as _os
_HERE = _os.path.dirname(_os.path.abspath(__file__))
sys.path.insert(0, _HERE)
if len(sys.argv) >= 4:
    REF, OUT, SHOTDIR = sys.argv[1], sys.argv[2], sys.argv[3]
else:  # 預設：沿用收容案簡報的樣式與外框，輸出到上一層的 ★最新版
    REF = _os.path.join(_HERE, '..', '..', '..', '01_收容案', '提案簡報', '★最新版_收容助手｜收容案提案簡報.html')
    OUT = _os.path.join(_HERE, '..', '★最新版_相遇｜相遇案提案簡報.html')
    SHOTDIR = _os.path.join(_HERE, '截圖')
ref = open(REF, encoding='utf-8').read()

# ---------- pull shared pieces from the reference deck ----------
head_css = ref[:ref.index('</style>')]
head_css = re.sub(r'\n\s*\.shot-[a-z]+ \{ background-image:url\(data:[^)]*\);[^\n]*', '', head_css)
head_css = head_css.replace('<title>收容助手｜2026 法國皇家 AI for Pets 初賽提案</title>',
                            '<title>相遇｜2026 法國皇家 AI for Pets 初賽提案</title>')
logo = ref[ref.index('<svg width="0" height="0"'):ref.index('</svg>', ref.index('<svg width="0" height="0"')) + 6]
tail = ref[ref.index('<div class="hud"'):]

def shot(name, w=1600):
    im = Image.open(f'{SHOTDIR}/{name}.png').convert('RGB')
    im = im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)
    b = io.BytesIO(); im.save(b, 'JPEG', quality=82)
    return 'data:image/jpeg;base64,' + base64.b64encode(b.getvalue()).decode()

# ---------- icons ----------
P = {
 'user': '<circle cx="12" cy="8" r="4"/><path d="M4 21a8 8 0 0 1 16 0"/>',
 'home': '<path d="M3 10.5 12 3l9 7.5V20a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1z"/><path d="M9 21v-6h6v6"/>',
 'gov': '<path d="M3 21h18M5 21V10M10 21V10M14 21V10M19 21V10M2 10l10-7 10 7z"/>',
 'shop': '<path d="M4 9 5.5 4h13L20 9"/><path d="M4 9h16v2a2.7 2.7 0 0 1-5.3 0 2.7 2.7 0 0 1-5.4 0A2.7 2.7 0 0 1 4 11z"/><path d="M5 13v8h14v-8"/>',
 'clip': '<rect x="5" y="4" width="14" height="17" rx="2"/><path d="M9 4V3h6v1M9 10h6M9 14h6M9 18h3"/>',
 'heart': '<path d="M12 20s-7-4.4-7-10a4 4 0 0 1 7-2.6A4 4 0 0 1 19 10c0 5.6-7 10-7 10z"/>',
 'shield': '<path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z"/><path d="m9 12 2 2 4-4"/>',
 'book': '<path d="M4 5a2 2 0 0 1 2-2h13v16H6a2 2 0 0 0-2 2z"/><path d="M4 21V5M8 7h7M8 11h5"/>',
 'cam': '<path d="M4 8h3l2-3h6l2 3h3v12H4z"/><circle cx="12" cy="13.5" r="3.5"/>',
 'spark': '<path d="M12 3l1.8 5.2L19 10l-5.2 1.8L12 17l-1.8-5.2L5 10l5.2-1.8z"/>',
 'check': '<path d="m5 12 5 5 9-10"/>',
 'x': '<path d="M6 6l12 12M18 6 6 18"/>',
 'arrow': '<path d="M5 12h14M13 6l6 6-6 6"/>',
 'db': '<ellipse cx="12" cy="5" rx="8" ry="3"/><path d="M4 5v14c0 1.7 3.6 3 8 3s8-1.3 8-3V5M4 12c0 1.7 3.6 3 8 3s8-1.3 8-3"/>',
 'plug': '<path d="M9 2v6M15 2v6M6 8h12v4a6 6 0 0 1-12 0z"/><path d="M12 18v4"/>',
 'alert': '<path d="M12 3 2 20h20z"/><path d="M12 10v4M12 17h.01"/>',
 'chat': '<path d="M4 5h16v11H9l-5 4z"/><path d="M8 10h8M8 13h5"/>',
 'coin': '<circle cx="12" cy="12" r="9"/><path d="M15 9.5c-.5-1-1.6-1.5-3-1.5-1.7 0-3 .8-3 2s1.3 1.7 3 2 3 .8 3 2-1.3 2-3 2c-1.4 0-2.5-.5-3-1.5M12 6.5v11"/>',
 'phone': '<rect x="6" y="2" width="12" height="20" rx="2.5"/><path d="M11 18h2"/>',
 'play': '<circle cx="12" cy="12" r="9"/><path d="M10 8.5v7l6-3.5z"/>',
 'loop': '<path d="M20 11a8 8 0 0 0-14.9-3M4 4v4h4M4 13a8 8 0 0 0 14.9 3M20 20v-4h-4"/>',
 'code': '<path d="m8 8-5 4 5 4M16 8l5 4-5 4M14 4l-4 16"/>',
 'flag': '<path d="M5 21V4M5 4h11l-2 4 2 4H5"/>',
 'rocket': '<path d="M5 15c-1.5 1.5-2 5-2 5s3.5-.5 5-2"/><path d="M9 15l-3-3c1-4 5-9 12-9 0 7-5 11-9 12z"/><circle cx="14.5" cy="9.5" r="1.5"/>',
 'lock': '<rect x="4" y="10" width="16" height="11" rx="2"/><path d="M8 10V7a4 4 0 0 1 8 0v3"/>',
 'team': '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20a6.5 6.5 0 0 1 13 0"/><path d="M16 4.5a3.5 3.5 0 0 1 0 7M18 14a6 6 0 0 1 3.5 6"/>',
 'pin': '<path d="M12 21s-7-6.2-7-11.5a7 7 0 0 1 14 0C19 14.8 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5"/>',
 'paw': '<circle cx="7" cy="9" r="2"/><circle cx="17" cy="9" r="2"/><circle cx="10" cy="5" r="2"/><circle cx="14" cy="5" r="2"/><path d="M12 12c-3 0-5 3-5 5.5 0 1.5 1.5 2 2.5 1.5S11 18 12 18s1.5.5 2.5 1 2.5 0 2.5-1.5C17 15 15 12 12 12z"/>',
 'hand': '<path d="M7 11V6a1.5 1.5 0 0 1 3 0v4M10 10V4.5a1.5 1.5 0 0 1 3 0V10M13 10V5.5a1.5 1.5 0 0 1 3 0V12M16 9a1.5 1.5 0 0 1 3 0v5a7 7 0 0 1-7 7h-1a6 6 0 0 1-5-3l-2.5-4a1.5 1.5 0 0 1 2.5-1.6L7 14"/>',
}
def ic(name, size=28, color='#DC2430', sw=2):
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" '
            f'stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round">{P[name]}</svg>')

LOGO = '<svg class="rc-logo" viewBox="0 0 480 256" role="img" aria-label="ROYAL CANIN 法國皇家"><use href="#rc-logo-symbol"/></svg>'
ROLES = ['認養人', '收容所', '政府', '企業']
def footer(on=None, page=''):
    on = on or ROLES
    allr = '<span class="rb-all">全角色</span>' if len(on) == 4 else ''
    rb = ''.join(f'<span class="rb{" on" if r in on else ""}">{r}</span>' for r in ROLES)
    return (f'<div class="slide-footer"><div class="footer-left">{LOGO}<span class="footer-sep"></span>'
            f'<div class="role-bar"><span class="rb-label">對應對象</span>{allr}{rb}</div></div>'
            f'<span class="page-num">{page}</span></div>')
def hdr(n, label, title):
    return (f'<div class="sec-header reveal d1"><span class="sec-num">{n}</span><span class="sec-label">{label}</span></div>'
            f'<h2 class="slide-title reveal d2">{title}</h2>')

S = []

# ===== 1 封面 =====
S.append(f'''<section class="slide slide-cover active">
  <svg viewBox="0 0 680 680" width="690" height="690" fill="none" aria-hidden="true" style="position:absolute;right:52px;top:118px;pointer-events:none;z-index:1">
    <defs>
      <radialGradient id="cOrb" cx="50%" cy="50%" r="50%"><stop offset="0%" stop-color="#FFE4E6" stop-opacity=".88"/><stop offset="52%" stop-color="#FFF3E0" stop-opacity=".55"/><stop offset="100%" stop-color="#FCFAF8" stop-opacity="0"/></radialGradient>
      <linearGradient id="cBrand" x1="0" y1="0" x2="1" y2="1"><stop offset="0%" stop-color="#F03E4D"/><stop offset="55%" stop-color="#DC2430"/><stop offset="100%" stop-color="#EA6A12"/></linearGradient>
      <linearGradient id="cTeal" x1="0" y1="0" x2="1" y2="1"><stop offset="0%" stop-color="#14B8A6"/><stop offset="100%" stop-color="#0D8A7B"/></linearGradient>
      <filter id="cPill" x="-15%" y="-20%" width="130%" height="150%"><feDropShadow dx="0" dy="8" stdDeviation="12" flood-color="#1B2230" flood-opacity=".08"/></filter>
      <filter id="cCore" x="-20%" y="-20%" width="140%" height="140%"><feDropShadow dx="0" dy="14" stdDeviation="24" flood-color="#DC2430" flood-opacity=".14"/></filter>
    </defs>
    <circle cx="340" cy="340" r="320" fill="url(#cOrb)"/>
    <circle cx="340" cy="340" r="276" stroke="#F7C2C8" stroke-width="2" stroke-dasharray="10 10" opacity=".72"/>
    <circle cx="340" cy="340" r="218" stroke="#FCD39B" stroke-width="2.2" opacity=".82"/>
    <g filter="url(#cCore)">
      <circle cx="340" cy="340" r="162" fill="#fff" stroke="#F7C2C8" stroke-width="2.5"/>
      <circle cx="340" cy="340" r="146" fill="#FFFDFB" stroke="#FDE6C4" stroke-width="1.5"/>
      <!-- person hand + cat meeting -->
      <g transform="translate(262,300)">
        <ellipse cx="40" cy="78" rx="26" ry="30" fill="#334155"/>
        <circle cx="40" cy="34" r="20" fill="#334155"/>
        <path d="M66 70 Q88 58 104 66" stroke="#334155" stroke-width="12" stroke-linecap="round"/>
      </g>
      <g transform="translate(360,330)">
        <ellipse cx="34" cy="56" rx="22" ry="26" fill="#D9600E"/>
        <circle cx="30" cy="24" r="17" fill="#D9600E"/>
        <polygon points="15,18 17,2 28,13" fill="#D9600E"/><polygon points="45,18 43,2 32,13" fill="#D9600E"/>
        <path d="M54 72 C70 70, 74 52, 62 44" stroke="#EA6A12" stroke-width="6" stroke-linecap="round"/>
      </g>
      <g transform="translate(340,262)">
        <path d="M0 26 C-18 15, -25 3, -17 -7 C-11 -14, -2 -11, 0 -4 C2 -11, 11 -14, 17 -7 C25 3, 18 15, 0 26 Z" fill="url(#cBrand)"/>
      </g>
      <line x1="262" y1="420" x2="418" y2="420" stroke="#FCD39B" stroke-width="4" stroke-linecap="round"/>
    </g>
    <g filter="url(#cPill)" transform="translate(54,132)">
      <rect width="184" height="48" rx="24" fill="#fff" stroke="#F7C2C8" stroke-width="2"/><circle cx="24" cy="24" r="16" fill="#FFF1F2"/>
      <text x="24" y="30" text-anchor="middle" fill="#DC2430" font-family="Plus Jakarta Sans" font-size="16" font-weight="800">1</text>
      <text x="50" y="30" fill="#1B2230" font-family="Noto Sans TC" font-size="17" font-weight="900">認養前｜評估</text>
    </g>
    <g filter="url(#cPill)" transform="translate(470,210)">
      <rect width="184" height="48" rx="24" fill="#fff" stroke="#FCD39B" stroke-width="2"/><circle cx="24" cy="24" r="16" fill="#FFF6E9"/>
      <text x="24" y="30" text-anchor="middle" fill="#EA6A12" font-family="Plus Jakarta Sans" font-size="16" font-weight="800">2</text>
      <text x="50" y="30" fill="#1B2230" font-family="Noto Sans TC" font-size="17" font-weight="900">認養時｜配對</text>
    </g>
    <g filter="url(#cPill)" transform="translate(410,518)">
      <rect width="184" height="48" rx="24" fill="#fff" stroke="#A7E3D8" stroke-width="2"/><circle cx="24" cy="24" r="16" fill="url(#cTeal)"/>
      <text x="24" y="30" text-anchor="middle" fill="#fff" font-family="Plus Jakarta Sans" font-size="16" font-weight="800">3</text>
      <text x="50" y="30" fill="#1B2230" font-family="Noto Sans TC" font-size="17" font-weight="900">認養後｜守護</text>
    </g>
  </svg>
  <div class="cover-wrap" style="padding-bottom:44px">
    <div class="tag red reveal d1" style="align-self:flex-start;font-size:21px;padding:9px 22px">2026 法國皇家 AI for Pets 創新徵件計畫｜相遇主題</div>
    <h1 class="cover-title reveal d2">相遇</h1>
    <p class="cover-sub reveal d3">讓每一次認養，<b style="color:var(--red)">都走到終老</b>。<br>
      AI 評估準備、雙向配對，<b style="color:var(--amber)">在棄養發生前就有人介入</b>。</p>
    <div class="reveal d4" style="display:flex;gap:24px;align-items:center;font-size:24px;color:var(--muted)">
      <span class="tag" style="font-size:21px;background:#fff">團隊：Petter佩特寵物</span><span>提案日期：2027 年 1 月</span>
    </div>
  </div>
  <div class="slide-footer"><div class="footer-left">
    <svg class="rc-logo rc-logo-cover" viewBox="0 0 480 256" role="img" aria-label="ROYAL CANIN 法國皇家"><use href="#rc-logo-symbol"/></svg>
    <span class="footer-sep" style="height:64px"></span><span>2026 AI for Pets 創新徵件計畫｜相遇 Responsible Pet Ownership</span>
  </div><span class="page-num">封面</span></div>
</section>''')

# ===== 2 提案摘要 =====
def pain(num, unit, t, sub):
    return (f'<div class="sm-pain"><b>{num}<small>{unit}</small></b><div><strong>{t}</strong><em>{sub}</em></div></div>')
def outc(t, sub):
    return f'<div class="sm-out">{ic("check",26,"#fff",3)}<div><strong>{t}</strong><em>{sub}</em></div></div>'
S.append(f'''<section class="slide">
  <div class="reveal d1" style="display:flex;justify-content:space-between;align-items:flex-end;padding-bottom:14px;border-bottom:3px solid transparent;border-image:linear-gradient(90deg,#E14B5A 0%,#EA6A12 50%,#10A38D 100%) 1;margin-bottom:22px">
    <div style="display:flex;align-items:center;gap:16px"><span class="sec-num" style="width:44px;height:44px;font-size:22px">1</span><span style="font-size:44px;font-weight:900">提案摘要</span></div>
    
  </div>
  <div class="reveal d2" style="text-align:center;font-size:44px;font-weight:900;letter-spacing:-.015em">認養不是終點：把<span style="color:#E14B5A">「送出去」</span>變成<span style="color:#0D8A7B">「留下來」</span></div>
  <div class="slide-body reveal d3">
    <div class="sm">
      <div class="sm-col"><span class="sm-h red">① 現況痛點</span>
        {pain("?","","準備度看不見","時間、經濟、居住條件沒人評估")}
        {pain("10","%","30 天內退養","憑照片先搶先贏・臺北 3.8%→10%")}
        {pain("0","","送出就斷線","搬家、失業時不知道找誰")}
      </div>
      <div class="sm-ar">{ic("arrow",48,"#EA6A12",2.4)}</div>
      <div class="sm-hub"><span class="sm-h amber">② 透過「相遇」AI 系統</span>
        <div class="sm-core"><b>相遇</b><em>AI 給建議・人做決定</em></div>
        <div class="sm-steps">
          <div><i>1</i><b>評估</b><em>認養人分數＋補強路徑</em></div>
          <div class="hero"><i>2</i><b>配對</b><em>人選貓，貓也選人</em></div>
          <div><i>3</i><b>守護</b><em>回報判讀棄養風險</em></div>
        </div>
      </div>
      <div class="sm-ar">{ic("arrow",48,"#10A38D",2.4)}</div>
      <div class="sm-col"><span class="sm-h green">③ 預期成效</span>
        {outc("準備好才帶回家","分數告訴你還差什麼")}
        {outc("彼此適合，少退養","配對附理由・久待也被看見")}
        {outc("棄養前就介入","高風險自動通知收容所")}
      </div>
    </div>
  </div>
  {footer(page="02")}
</section>''')

# ===== 3 問題定義 =====
S.append(f'''<section class="slide">
  {hdr(2,"問題定義與目標對象",'棄養常發生在<span class="red">帶回家之後</span>：三個斷點')}
  <div class="slide-body">
    <div class="gap3">
      <div class="gap-card reveal d1"><div class="gap-tag"><b>前</b>認養前</div>
        <div class="pb-vis">{ic("clip",120,"#F7C2C8",1.4)}<span class="pb-q">?</span></div>
        <div class="gap-num">看不到</div><div class="gap-cap">飼主準備好了沒</div>
        <div class="gap-chip">認養網頁只列動物，不看人的條件</div></div>
      <div class="gap-card reveal d2" style="border:2px solid var(--border-red);box-shadow:var(--shadow-red)"><div class="gap-tag"><b>時</b>認養時</div>
        <div class="pb-vis"><div class="pb-bars"><div style="height:30%"><em>3.8%</em><span>2020</span></div><div class="hi" style="height:80%"><em>10%</em><span>2023</span></div></div></div>
        <div class="gap-num">3.8%→10%</div><div class="gap-cap">30 天內退養率</div>
        <div class="gap-chip">憑照片挑、先搶先贏，個性不合</div></div>
      <div class="gap-card reveal d3"><div class="gap-tag"><b>後</b>認養後</div>
        <div class="pb-vis"><div class="pb-cut"><span>{ic("home",56,"#8590A2")}</span><i></i><span>{ic("heart",56,"#DC2430")}</span></div></div>
        <div class="gap-num">斷線</div><div class="gap-cap">送出後就無法追蹤</div>
        <div class="gap-chip">遇變故沒預備金、不知找誰 → 棄養</div></div>
    </div>
    <div class="pb-stats reveal d4"><span><b>320 萬</b>全台家犬貓</span><span><b>2.7 萬</b>114 年公立收容所收容</span><span><b>1.9 萬</b>同年認領養</span><em>來源：農業部 114 年家犬貓數量調查、收容處理統計；退養率為臺北市動物之家（ETtoday 2024/09/07）</em></div>
  </div>
  {footer(page="03")}
</section>''')

# ===== 4 使用者 =====
def ucol(icon, name, act, gain, main=False):
    badge = '<span class="user-badge">主要使用者</span>' if main else ''
    col = '#fff' if main else '#525E70'
    return (f'<div class="user-col{" main" if main else ""} reveal d1">{badge}<div class="user-ava">{ic(icon,64,col,1.8)}</div>'
            f'<div class="user-name">{name}</div><div class="user-flow"><div class="user-act">{act}</div>'
            f'<div class="user-arrow"></div><div class="user-gain">{gain}</div></div></div>')
S.append(f'''<section class="slide">
  {hdr(2,"問題定義與目標對象",'四類使用者，<span class="red">每人只做一件事</span>')}
  <div class="slide-body">
    <div class="user4">
      {ucol("user","想認養的人","做測驗・填問卷","知道哪隻適合我",True)}
      {ucol("home","收容所人員","看順位與風險","提早介入、少退養")}
      {ucol("gov","政府機關","看彙整報表","調整宣導重點")}
      {ucol("shop","企業","贊助回報獎勵","觸及長期新飼主")}
    </div>
  </div>
  {footer(page="04")}
</section>''')

# ===== 5 核心架構：三段式 =====
def jnode(stage, icon, name, subs, hero=False, teal=False):
    col = '#fff' if hero else ('#0E8A7E' if teal else '#DC2430')
    cls = 'j-node' + (' hero' if hero else '') + (' teal' if teal else '')
    s = ''.join(f'<span class="j-sub">{x}</span>' for x in subs)
    return (f'<div class="{cls} reveal d2"><div class="j-stage">{stage}</div><div class="j-ico">{ic(icon,64,col,1.8)}</div>'
            f'<div class="j-name">{name}</div><div class="j-subs">{s}</div></div>')
S.append(f'''<section class="slide">
  {hdr(3,"解決方案設計與使用情境",'核心架構：<span class="red">評估 → 配對 → 守護</span>，陪到終老')}
  <div class="slide-body">
    <div class="j-track j3">
      <div class="j-line"></div>
      {jnode("認養前","clip","飼養前評估",["認養人分數＋補強路徑","成本試算・承諾書"])}
      {jnode("認養時","heart","雙向 AI 配對",["人選牠，牠也選人","申請期順位・依序面談"],hero=True)}
      {jnode("認養後","shield","送養後守護",["1 分鐘回報・風險三級","我需要幫助・儲蓄險"],teal=True)}
    </div>
    <div class="j-base reveal d4">
      <span class="j-base-ico">{ic("spark",34,"#FFD27A")}</span>
      <div><b>AI 給建議，人做決定</b><br><span>分數不是門檻、風險只是提醒，最後一步都由認養人或收容所確認</span></div>
      <div class="j-chips"><em>健檢辨識</em><em>雙向配對</em><em>知識庫問答</em><em>風險預警</em></div>
    </div>
  </div>
  {footer(page="05")}
</section>''')

# ===== 6 小美走一遍 =====
def wstep(day, sub, icon, t, tag, cls=''):
    col = '#fff' if 'last' in cls else ('#0E8A7E' if 'home' in cls else '#DC2430')
    return (f'<div class="w-step {cls} reveal d2"><div class="w-day"><b>{day}</b><span>{sub}</span></div>'
            f'<div class="w-ico">{ic(icon,52,col,1.8)}</div><div class="w-t">{t}</div><div class="w-tag">{tag}</div></div>')
S.append(f'''<section class="slide">
  {hdr(3,"解決方案設計與使用情境",'跟著「小美」走一遍：<span class="red">棄養前就有人介入</span>')}
  <div class="slide-body">
    <div class="w-wrap" style="grid-template-columns:240px 1fr">
      <div class="w-cat reveal d1">{ic("user",88,"#D9600E",1.6)}<b>小美</b><span>28 歲・租屋上班族</span><span>第一次養貓</span></div>
      <div class="w-steps" style="grid-template-columns:repeat(5,1fr)">
        <div class="w-line"></div>
        {wstep("STEP 1","認養前","clip","測驗＋試算","分數 10 → 知道補什麼")}
        {wstep("STEP 2","認養時","heart","AI 配對","推薦安靜的「奶茶」")}
        {wstep("STEP 3","認養時","flag","依順位面談","7 天申請・48 時回覆")}
        {wstep("STEP 4","3 個月後","chat","回報：要搬家","AI 判定高風險","last")}
        {wstep("STEP 5","介入","hand","收容所聯繫","寄養選項・沒棄養","home")}
      </div>
    </div>
    <div class="w-ends reveal d4"><div class="w-end">{ic("heart",30,"#0E8A7E")}在小美決定送走之前，就有人介入</div></div>
  </div>
  {footer(["認養人","收容所"],"06")}
</section>''')

# ===== 7 AI 先做 / 人確認 =====
def acol(icon, name, ai, hu, star=False):
    col = '#fff' if star else '#DC2430'
    return (f'<div class="a-col{" star" if star else ""} reveal d2"><div class="a-top"><span class="a-tile">{ic(icon,44,col,1.8)}</span><b>{name}</b></div>'
            f'<div class="a-ai"><em>{ic("spark",18,"#FFD27A")}AI 先做</em><span>{ai}</span></div>'
            f'<div class="a-dn">{ic("arrow",26,"#C4CAD4")}</div>'.replace('arrow','arrow') +
            f'<div class="a-hu"><em>{ic("user",18,"#0E8A7E")}人來確認</em><span>{hu}</span></div></div>')
S.append(f'''<section class="slide">
  {hdr(4,"AI 應用方法","四項 AI 功能，都是「AI 建議、人來確認」")}
  <div class="slide-body">
    <div class="a-grid">
      {acol("cam","健檢紀錄辨識","讀出疫苗與日期","飼主確認無誤")}
      {acol("heart","雙向配對","排序＋推薦理由","認養人決定申請",True)}
      {acol("book","知識庫問答","附來源作答","急症轉介獸醫")}
      {acol("alert","棄養風險預警","回報判讀三級","收容所判斷聯繫",True)}
    </div>
    <div class="a-foot reveal d4">{ic("shield",28,"#0E8A7E")}AI 不診斷、不打分定生死，<b>最後一步一定是人</b></div>
  </div>
  {footer(page="07")}
</section>''')
S[-1] = S[-1].replace('<div class="a-dn"><svg', '<div class="a-dn" style="transform:rotate(90deg)"><svg')

# ===== 8 系統架構 =====
def aruser(icon, name):
    return f'<div class="ar-ucol reveal d1"><div class="ar-user">{ic(icon,26,"#525E70")}<span>{name}</span></div><div class="ar-v"></div></div>'
def arcol(icon, name, ai, hero=False, d=1, st=None):
    col = '#fff' if hero else '#DC2430'
    stt = f'<div class="ar-st {st[0]}">{st[1]}</div>' if st else ''
    return (f'<div class="ar-col{" hero" if hero else ""} reveal d{d}"><div class="ar-fn"><span class="ar-fi">{ic(icon,34,col)}</span><b>{name}</b></div>'
            f'<div class="ar-ai">{ic("spark",20,"#FFD27A")}<span>{ai}</span></div>{stt}</div>')
S.append(f'''<section class="slide">
  {hdr(4,"AI 應用方法",'系統架構：<span class="red">4 大功能</span>，AI 在哪裡幫忙')}
  <div class="slide-body">
    <div class="ar">
      <div class="ar-lab"><span>誰在用</span><span>功能</span><span>AI 做什麼</span><span>資料</span></div>
      <div class="ar-main">
        <div class="ar-users">{aruser("user","認養人")}{aruser("home","收容所")}{aruser("gov","政府")}{aruser("shop","企業")}</div>
        <div class="ar-platform"><div class="ar-ptag">相遇平台・手機網頁</div>
          <div class="ar-cols">
            {arcol("clip","飼養前評估","OCR 文字辨識・自動評分",d=1,st=("live","AI 亮點：拍照讀健檢，免打字"))}
            {arcol("heart","雙向配對","特徵相似度・可解釋 AI（XAI）",True,2,st=("live","AI 亮點：雙向推薦，說得出理由"))}
            {arcol("book","知識庫問答","RAG 檢索增強生成・附來源",d=3,st=("live","AI 亮點：回答附出處，不亂編"))}
            {arcol("shield","送養後守護","LLM 語意判讀・風險三級",True,4,st=("live","AI 亮點：大型語言模型自動預警"))}
          </div>
          <div class="ar-human">{ic("check",24,"#0E8A7E")}每個 AI 結果都由<b>人確認</b>後才生效<span class="ar-leg">標籤＝AI 亮點</span></div>
        </div>
        <div class="ar-flow"><i></i><i></i><i></i></div>
        <div class="ar-data reveal d4">
          <div>{ic("plug",28,"#525E70")}<span>農業部認領養 API<em>每日同步・只讀</em></span></div>
          <div>{ic("db",28,"#525E70")}<span>相遇資料庫<em>問卷・測驗・回報（經同意）</em></span></div>
          <div>{ic("book",28,"#525E70")}<span>衛教知識庫<em>政府與獸醫公開資料</em></span></div>
        </div>
      </div>
    </div>
  </div>
  {footer(page="08")}
</section>''')

# ===== 9 關鍵落地：配對 × 風險預警 =====
SHOT_MATCH = shot('demo2')
S.append(f'''<section class="slide">
  {hdr(4,"AI 應用方法",'關鍵落地：<span class="red">雙向配對</span> × <span class="red">棄養風險預警</span>')}
  <div class="slide-body">
    <div class="q-wrap">
      <div class="q-card reveal d1">
        <div class="q-title">雙向配對</div>
        <div class="q-steps"><span>{ic("clip",26)}填偏好</span><i></i><span>{ic("spark",26)}AI 雙向檢查</span><i></i><span>{ic("heart",26)}附理由推薦</span></div>
        <div class="q-img" style="background-image:url({SHOT_MATCH});aspect-ratio:1110/432;background-position:center 62%"><span class="q-ring" style="left:50.5%;top:4%;width:24.5%;height:92%"></span></div>
        <div class="q-res">{ic("arrow",28,"#fff",2.6)}收容 410 天的<b>「奶茶」</b>也被看見</div>
      </div>
      <div class="q-card reveal d2">
        <div class="q-title">棄養風險預警</div>
        <div class="q-steps"><span>{ic("cam",26)}1 分鐘回報</span><i></i><span>{ic("spark",26)}AI 判讀訊號</span><i></i><span>{ic("alert",26)}分三級處置</span></div>
        <div class="rk">
          <div class="rk-msg"><em>送養 3 個月回報</em>「亂尿：經常」<br>「最近要<mark>搬家</mark>，房東好像<mark>不能養</mark>」</div>
          <div class="rk-lv"><div class="lo"><b>低</b>持續回報</div><div class="md"><b>中</b>推文章與課程</div><div class="hi"><b>高</b>通知收容所聯繫</div></div>
        </div>
        <div class="q-res">{ic("arrow",28,"#fff",2.6)}在決定送走<b>之前</b>就有人介入</div>
      </div>
    </div>
  </div>
  {footer(["認養人","收容所"],"09")}
</section>''')

# ===== 10 Demo =====
S.append(f'''<section class="slide">
  {hdr(5,"Demo／Prototype 展示",'已做出<span class="red">可實際操作的網頁原型</span>')}
  <div class="slide-body">
    <div class="dm-grid" style="grid-template-columns:1.083fr 1.519fr 1.141fr;align-items:start">
      <div class="dm-tile reveal d1"><img src="{shot('now_prep2',1100)}" alt="" style="display:block;width:100%;height:auto;border-bottom:1px solid var(--border)"><div class="dm-cap">{ic("clip",28)}<b>準備評估・成本試算</b></div></div>
      <div class="dm-tile reveal d2"><img src="{shot('now_find2',1100)}" alt="" style="display:block;width:100%;height:auto;border-bottom:1px solid var(--border)"><div class="dm-cap">{ic("heart",28)}<b>雙向配對・真實收容照片</b></div></div>
      <div class="dm-tile reveal d3"><img src="{shot('now_risk2',1100)}" alt="" style="display:block;width:100%;height:auto;border-bottom:1px solid var(--border)"><div class="dm-cap">{ic("shield",28)}<b>送養後回報・LLM 判讀</b></div></div>
    </div>
    <div class="dm-row reveal d4">
      <div class="dm-more"><em>另外還有</em><span>{ic("chat",24,"#525E70")}一句話找寵物</span><span>{ic("flag",24,"#525E70")}申請與順位</span><span>{ic("book",24,"#525E70")}知識庫問答</span><span>{ic("alert",24,"#525E70")}求助分流</span></div>
      <div class="dm-video">{ic("play",30,"#fff")}<b>3 分鐘 Demo 影片</b><span>[影片連結]</span></div>
    </div>
  </div>
  {footer(page="10")}
</section>''')

# ===== 11 獨特性 + 效益 =====
def urow(icon, cat, old, new, d):
    return (f'<div class="u-row reveal d{d}"><div class="u-cat"><span>{ic(icon,30,"#525E70")}</span>{cat}</div>'
            f'<div class="u-old">{ic("x",24,"#8590A2",2.6)}<span>{old}</span></div><div class="u-ar">{ic("arrow",34)}</div>'
            f'<div class="u-new">{ic("check",26,"#fff",2.8)}<span>{new}</span></div></div>')
def kb(icon, name, how, hero=False, num=False):
    col = '#fff' if hero else '#FFD27A'
    cls = 'kb-num' if num else 'kb-word'
    return (f'<div class="kb-stat{" hero" if hero else ""}"><span>{ic(icon,28,col)}</span><b class="{cls}">{name}</b><em>{how}</em></div>')
S.append(f'''<section class="slide">
  {hdr(6,"獨特性、可行性與預期效益",'不只把動物「送出去」，更要讓牠<span class="red">「留下來」</span>')}
  <div class="slide-body m-body">
    <div class="u-head reveal d1"><span></span><span>政府認養網頁</span><span></span><span class="r">相遇</span></div>
    <div class="u-list">
      {urow("clip","飼養前評估","無・沒準備也能帶走","分數＋成本試算＋承諾書",1)}
      {urow("heart","配對方式","欄位篩選・先搶先贏","雙向 AI 配對・依序面談",2)}
      {urow("shield","送養後","送出即結案","回報＋風險預警＋重新媒合",3)}
    </div>
    <div class="mx-prior reveal d3"><b>國外先例</b><span>美國 ASPCA「Meet Your Match」用個性評估＋色卡人工配對，ASPCA 公布堪薩斯人道協會<em>一個月內退養減半</em>；相遇再加上 AI 從留養結果學習、認養後追蹤</span></div>
    <div class="kb km reveal d4">
      <div class="kb-head"><em>試辦收容所</em><b>追蹤指標</b></div>
      <div class="kb-stats">
        {kb("heart","10%→5%","30 天內退養率減半",True,True)}
        {kb("clip","100%","認養前都試算過開銷",num=True)}
        {kb("cam","70%","按時回報近況",num=True)}
        {kb("alert","1 年留養率","試辦後建立基準")}
      </div>
      <div class="kb-note">目標為收容所試辦暫定值，試辦後依實際數據校正｜現況 10% 為臺北市動物之家 30 天內退養率</div>
    </div>
    <div class="m-feas reveal d4"><span class="m-fl">可行性</span><span>{ic("check",22,"#0E8A7E",3)}資料：農業部 API 實測可連線＋平台回報</span><span>{ic("check",22,"#0E8A7E",3)}技術：配對權重可解釋・文字用現成 LLM</span><span>{ic("check",22,"#0E8A7E",3)}驗證：1–2 間收容所試辦</span></div>
  </div>
  {footer(page="11")}
</section>''')

# ===== 12 後續發展 =====
S.append(f'''<section class="slide">
  {hdr(7,"後續發展潛力",'三階段落地，與收容案串成<span class="red">「流浪 → 終養」</span>正循環')}
  <div class="slide-body">
    <div class="r-road">
      <div class="r-line"></div>
      <div class="r-stage reveal d1"><span class="r-chip">階段一</span><div class="r-ico">{ic("code",52,"#525E70")}</div><b>原型可操作</b>
        <div class="r-tags"><em>語言模型</em><em>RAG 知識庫</em><em>農業部 API</em><em>GitHub</em></div><span class="r-date">2027/01–02</span></div>
      <div class="r-stage amber reveal d2"><span class="r-chip">階段二</span><div class="r-ico">{ic("flag",52,"#D9600E")}</div><b>收容所試辦</b>
        <div class="r-tags"><em>送養後追蹤</em><em>風險預警</em><em>1–2 間收容所</em></div><span class="r-date">2027 Q2</span></div>
      <div class="r-stage red reveal d3"><span class="r-chip">階段三</span><div class="r-ico">{ic("rocket",52,"#fff")}</div><b>與收容案組合</b>
        <div class="r-cycle">
          <div>{ic("pin",30)}<span>流浪</span></div><i>→</i>
          <div>{ic("home",30)}<span>收容</span></div><i>→</i>
          <div>{ic("heart",30)}<span>配對</span></div><i>→</i>
          <div>{ic("shield",30)}<span>終養</span></div>
        </div>
        <span class="r-date">{ic("loop",18)} 儲蓄險・回報獎勵・擴大縣市</span></div>
    </div>
  </div>
  {footer(page="12")}
</section>''')

# ===== 13 團隊 =====
def mem(name, role, icon):
    return (f'<div class="t-mem"><span class="t-ava">{ic("user",34,"#fff")}</span><div><b>{name}</b><em>{ic(icon,20)}{role}</em></div></div>')
def src(icon, t, e):
    return f'<div class="t-src"><span>{ic(icon,28)}</span><div><b>{t}</b><em>{e}</em></div></div>'
S.append(f'''<section class="slide">
  {hdr(8,"團隊與補充資料",'團隊分工、資料來源與<span class="red">使用規範</span>')}
  <div class="slide-body">
    <div class="t-wrap">
      <div class="t-card reveal d1">
        <div class="t-h">{ic("team",30)}團隊<span class="t-team">Petter佩特寵物</span></div>
        {mem("李奕儒","企劃・訪談・提案","clip")}
        {mem("李倫安","前端介面・原型","phone")}
        {mem("陳力瑜","AI 模型・配對演算法","code")}
      </div>
      <div class="t-card reveal d2">
        <div class="t-h">{ic("shield",30)}資料與安全</div>
        {src("db","開放資料","農業部〈動物認領養〉API・收容處理統計")}
        {src("lock","個資最小化","註冊同意；可查詢、更正、刪除")}
        {src("team","存取控管","收容所只看申請者・政府企業只看彙整")}
        {src("coin","儲蓄險設計","給付與寵物傷亡無關，避免傷害動物")}
        <div class="t-warn">{ic("alert",24)}AI 只做資訊整理與決策支持，不能取代獸醫師診斷。</div>
      </div>
    </div>
  </div>
  <div class="slide-footer"><div class="footer-left">{LOGO}</div><span class="page-num">13 / 13</span></div>
</section>''')

EXTRA_CSS = '''
  /* ===== 相遇 additions ===== */
  .ar-st { margin-top:10px; font-size:16px; font-weight:800; border-radius:999px; padding:4px 12px; white-space:nowrap; }
  .ar-st.live { color:#0B7A6C; background:#E6F8F5; border:1px solid #A7E3D8; }
  .ar-st.half { color:#B45309; background:#FFF6E9; border:1px solid #FCD39B; }
  .ar-st.plan { color:#6B7280; background:#F4F6F9; border:1px solid #DCE3EC; }
  .ar-leg { margin-left:14px; font-size:17px; font-weight:700; color:var(--dim); }
  .mx-prior { margin-top:16px; display:flex; align-items:center; gap:16px; background:#fff; border:1px solid var(--border); border-left:6px solid #0E8A7E; border-radius:16px; padding:12px 20px; box-shadow:var(--shadow-card); }
  .mx-prior b { flex:none; font-size:19px; font-weight:900; color:#0B7A6C; background:#E6F8F5; border-radius:999px; padding:4px 14px; }
  .mx-prior span { font-size:19px; font-weight:600; color:var(--muted); line-height:1.4; }
  .mx-prior em { font-style:normal; font-weight:900; color:var(--red); }
  .sm { display:grid; grid-template-columns:1fr 70px 1.15fr 70px 1fr; align-items:center; gap:0; }
  .sm-col { display:flex; flex-direction:column; gap:22px; }
  .sm-ar { display:grid; place-items:center; }
  .sm-h { align-self:center; font-size:22px; font-weight:900; border-radius:999px; padding:8px 22px; margin-bottom:4px; }
  .sm-h.red { background:#FFF1F3; color:#C93545; border:2px solid #FBC5CC; }
  .sm-h.amber { background:#FFF4E8; color:#C8530A; border:2px solid #FCD39B; }
  .sm-h.green { background:#E8F8F5; color:#0B7A6C; border:2px solid #A7E3D8; }
  .sm-pain { display:flex; align-items:center; gap:20px; background:#fff; border:2px solid #F7D0D5; border-left:10px solid #E14B5A; border-radius:22px; padding:22px 24px; box-shadow:var(--shadow-card); }
  .sm-pain > b { font-family:var(--font-num); font-size:50px; font-weight:800; color:#D43B4B; min-width:84px; text-align:center; }
  .sm-pain > b small { font-size:24px; }
  .sm-pain strong, .sm-out strong { display:block; font-size:30px; font-weight:900; }
  .sm-pain em, .sm-out em { font-style:normal; font-size:19px; color:var(--muted); font-weight:500; }
  .sm-out { display:flex; align-items:center; gap:18px; background:#fff; border:2px solid #A7E3D8; border-radius:22px; padding:22px 24px; box-shadow:var(--shadow-card); }
  .sm-out > svg { background:linear-gradient(135deg,#14B8A6,#0D8A7B); border-radius:50%; padding:9px; width:48px; height:48px; flex:none; }
  .sm-hub { display:flex; flex-direction:column; align-items:center; gap:22px; background:radial-gradient(circle at 50% 40%, #FFEAD6 0%, #FFF5EE 55%, transparent 75%); padding:10px 0; }
  .sm-core { width:230px; height:230px; border-radius:50%; background:linear-gradient(135deg,#E63946,#EA6A12); color:#fff; display:flex; flex-direction:column; align-items:center; justify-content:center; box-shadow:0 0 0 16px rgba(234,88,34,.10), 0 18px 40px rgba(234,88,34,.30); }
  .sm-core b { font-size:64px; font-weight:900; } .sm-core em { font-style:normal; font-size:18px; font-weight:700; opacity:.92; }
  .sm-steps { width:100%; display:grid; grid-template-columns:repeat(3,1fr); gap:12px; }
  .sm-steps div { background:#fff; border:1px solid var(--border-amber); border-radius:18px; padding:14px 8px; display:flex; flex-direction:column; align-items:center; text-align:center; gap:4px; }
  .sm-steps div.hero { border:2px solid var(--border-red); box-shadow:var(--shadow-red); }
  .sm-steps i { font-style:normal; width:30px; height:30px; border-radius:50%; background:var(--amber-grad); color:#fff; font-family:var(--font-num); font-weight:800; display:grid; place-items:center; font-size:16px; }
  .sm-steps b { font-size:26px; font-weight:900; } .sm-steps em { font-style:normal; font-size:16px; color:var(--muted); font-weight:700; }

  .gap-card .gap-num { font-size:64px; }
  .pb-vis { position:relative; width:100%; height:230px; margin:14px 0 6px; display:grid; place-items:center; }
  .pb-q { position:absolute; font-family:var(--font-num); font-size:86px; font-weight:800; color:var(--red); }
  .pb-bars { display:flex; align-items:flex-end; gap:46px; height:200px; }
  .pb-bars div { position:relative; width:96px; border-radius:12px 12px 4px 4px; background:#CBD5E1; }
  .pb-bars div.hi { background:var(--red-grad); }
  .pb-bars em { position:absolute; top:-34px; left:0; right:0; text-align:center; font-style:normal; font-family:var(--font-num); font-weight:800; font-size:22px; color:var(--muted); }
  .pb-bars .hi em { color:var(--red); }
  .pb-bars span { position:absolute; bottom:-30px; left:0; right:0; text-align:center; font-size:17px; font-weight:700; color:var(--dim); }
  .pb-cut { display:flex; align-items:center; gap:14px; }
  .pb-cut span { width:112px; height:112px; border-radius:50%; background:var(--surface-soft); display:grid; place-items:center; }
  .pb-cut span:last-child { background:var(--red-soft); }
  .pb-cut i { width:110px; height:4px; background:repeating-linear-gradient(90deg,#C4CAD4 0 12px,transparent 12px 22px); position:relative; }
  .pb-cut i::after { content:"✕"; position:absolute; left:50%; top:50%; transform:translate(-50%,-50%); font-style:normal; font-size:34px; font-weight:900; color:var(--red); background:var(--bg); padding:0 6px; }
  .pb-stats { margin-top:30px; display:flex; align-items:center; gap:36px; font-size:22px; color:var(--muted); font-weight:700; }
  .pb-stats b { font-family:var(--font-num); font-size:32px; color:var(--text); margin-right:10px; }
  .pb-stats em { margin-left:auto; font-style:normal; font-size:15px; color:var(--dim); font-weight:600; max-width:520px; text-align:right; }

  .j-track.j3 { grid-template-columns:repeat(3,1fr); }
  .j-track.j3 .j-line { left:17%; right:17%; top:118px; }
  .j-subs { display:flex; flex-direction:column; align-items:center; gap:10px; margin-top:6px; }
  .j-node.teal .j-ico { border-color:#A7E3D8; box-shadow:0 10px 30px rgba(14,138,126,.14); }
  .j-node.teal .j-name { color:var(--green); }
  .j-node.teal .j-sub { background:var(--green-soft); color:var(--green); }

  .w-cat { text-align:center; }
  .w-step .w-t { font-size:27px; }
  .w-steps .w-line { left:8%; right:8%; }

  .rk { flex:1; display:flex; flex-direction:column; gap:18px; justify-content:center; }
  .rk-msg { background:var(--surface-soft); border:1px solid var(--border-slate); border-radius:20px 20px 20px 4px; padding:20px 26px; font-size:27px; font-weight:700; line-height:1.6; }
  .rk-msg em { display:block; font-style:normal; font-size:18px; color:var(--dim); font-weight:700; }
  .rk-msg mark { background:#FFE1E4; color:var(--red); border-radius:6px; padding:0 6px; }
  .rk-lv { display:grid; grid-template-columns:1fr 1fr 1.3fr; gap:12px; }
  .rk-lv div { border-radius:16px; padding:14px 10px; text-align:center; font-size:19px; font-weight:700; display:flex; flex-direction:column; gap:2px; }
  .rk-lv b { font-size:28px; font-weight:900; }
  .rk-lv .lo { background:var(--green-soft); color:var(--green); }
  .rk-lv .md { background:var(--amber-soft); color:#C2410C; }
  .rk-lv .hi { background:var(--red-grad); color:#fff; box-shadow:var(--shadow-red); }

  .kb-stat b.kb-word { font-family:var(--font-sans); font-size:34px; margin-top:6px; }
  .kb-stat.hero b.kb-word { font-size:38px; }
  .kb-stat b.kb-num { font-family:var(--font-num); font-size:48px; font-weight:800; margin-top:4px; white-space:nowrap; letter-spacing:-.01em; }
  .kb-stat.hero b.kb-num { font-size:50px; }
  .r-cycle div { width:96px; }
  .kb.km { grid-template-columns:280px 1fr; }
  .kb.km .kb-head b { font-size:54px; white-space:nowrap; }
'''

import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cover import COVER, COVER_CSS
S[0] = COVER
EXTRA_CSS += COVER_CSS
import slides2
N = slides2.build(ic, hdr, footer)
EXTRA_CSS += slides2.THEME_CSS
# old: 0 cover,1 摘要,2 問題,3 使用者,4 核心,5 小美,6 四AI,7 架構,8 落地,9 demo,10 獨特,11 後續,12 團隊
# 15 頁：核心架構頁（與摘要、結尾重複）與六個 AI 模組頁（併入系統架構頁）已拿掉
S = [S[0], S[1], S[2], S[3], N['eval'], N['match'], N['guard'], S[5],
     N['fit'], S[7], S[9], S[10], N['road'], S[12]]
# 摘要頁：痛點 → AI → 量化成效（summary.py）
from summary import summary_slide, SUMMARY_CSS
S[1] = summary_slide(ic, footer)
EXTRA_CSS += SUMMARY_CSS
S[1] = S[1].replace('<section class="slide">', '<section class="slide no-trail">', 1)
EXTRA_CSS += '\n  .slide.no-trail::before { display:none; }\n'
S[-1] = S[-1].replace('AI 只做資訊整理與決策支持，不能取代獸醫師診斷。',
  '本作品提供之資訊僅供輔助參考，不能取代獸醫師之診斷、治療或專業建議。')
from journey import add_journey, JOURNEY_CSS, CLOSING
S.append(CLOSING)
S = add_journey(S)
EXTRA_CSS += JOURNEY_CSS
body = '\n'.join(S)
html = (head_css + EXTRA_CSS + '</style>\n</head>\n<body>\n' + logo +
        '\n<div class="deck-viewport">\n  <div class="deck-stage" id="stage">\n    <div class="progress-bar" id="progressBar"></div>\n' +
        body + '\n  </div>\n</div>\n\n' + tail)
html = html.replace('<span class="counter" id="counter">01 / 14</span>', '<span class="counter" id="counter">01 / 13</span>')
def renumber(html):
    """頁碼依實際頁序重編：封面與封底不標，其餘標「NN / 總頁數」。"""
    parts = html.split('<section class="slide')
    total = len(parts) - 1
    for i in range(2, total):
        parts[i] = re.sub(r'(<span class="page-num">)[^<]*(</span>)', rf'\g<1>{i:02d} / {total}\g<2>', parts[i], count=1)
    return '<section class="slide'.join(parts)
html = renumber(html)
open(OUT, 'w', encoding='utf-8').write(html)
print('ok', len(html))
