# New / redesigned slides for 相遇 v04 — 人 ⇄ 牠 theme + draft depth restored.

def build(ic, hdr, footer):
    H, PW, R, G = '#3c4a63', '#e8891c', '#DC2430', '#0E8A7E'
    out = {}

    # ---------- 核心架構：兩條路在三個階段相遇 ----------
    def lane(cls, txt):
        return f'<div class="cx-cell {cls}">{txt}</div>'
    def stage(n, icon, name, ai, hero=False, teal=False):
        cls = 'cx-stage' + (' hero' if hero else '') + (' teal' if teal else '')
        col = '#fff' if hero else (G if teal else R)
        return (f'<div class="{cls} reveal d2"><span class="cx-n">{n}</span><span class="cx-ico">{ic(icon,40,col,1.9)}</span>'
                f'<b>{name}</b><em>{ic("spark",18,"#FFD27A")}{ai}</em></div>')
    out['core'] = f'''<section class="slide">
  {hdr(3,"解決方案設計與使用情境",'核心架構：<span class="h">人</span>和<span class="p">牠</span>的兩條路，在三個階段相遇')}
  <div class="slide-body">
    <div class="cx">
      <span></span><div class="cx-col">認養前</div><div class="cx-col">認養時</div><div class="cx-col">認養後</div>
      <div class="cx-lab h">{ic("user",30,H)}<b>人</b><em>想認養的人</em></div>
      {lane("h dn","知識測驗・成本試算・承諾書")}{lane("h dn","偏好問卷：一定要／偏好")}{lane("h dn","1 分鐘回報・我需要幫助")}
      <div class="cx-lab ai">{ic("spark",30,R)}<b>相遇</b><em>AI 建議・人決定</em></div>
      {stage(1,"clip","飼養前評估","健檢辨識・認養人分數")}
      {stage(2,"heart","雙向配對","相容檢查・推薦理由",hero=True)}
      {stage(3,"shield","送養後守護","文字判讀・風險三級",teal=True)}
      <div class="cx-lab p">{ic("paw",30,PW)}<b>牠</b><em>收容所的犬貓</em></div>
      {lane("p up","農業部 API 犬貓檔案")}{lane("p up","個性・行為・適合什麼樣的家")}{lane("p up","成長紀錄・必要時重新媒合")}
    </div>
    <div class="cx-foot reveal d4">{ic("heart",26,R)}目標不是「送出去」，而是<b>送養後仍留在原家庭</b></div>
  </div>
  {footer(page="05")}
</section>'''

    # ---------- 解決方案三頁共用：標題前的「認養前／時／後」標籤 ----------
    def stg(n):
        name = ['認養前', '認養時', '認養後'][n - 1]
        dots = ''.join(f'<i class="{"on" if k == n else ""}"></i>' for k in (1, 2, 3))
        return f'<span class="stg s{n}"><span class="stg-d">{dots}</span>{name}</span>'

    # ---------- 飼養前評估 ----------
    items = [("寵物登記",10,"政府登記資料","#94A3B8",False),("健檢紀錄",15,"拍照・AI 辨識","#3c4a63",True),
             ("知識測驗",25,"測驗分 ×0.25","#DC2430",False),("志工活動",20,"每 4 小時 2 分","#e8891c",False),
             ("政府課程",15,"每門 5 分","#F2B261",False),("寵物保險",15,"曾投保","#0E8A7E",False)]
    bar = ''.join(f'<div style="flex:{p};background:{c}"><b>{p}</b></div>' for n,p,s,c,a in items)
    leg = ''.join(f'<div><i style="background:{c}"></i><b>{n}</b><span>{s}{"　✦AI" if a else ""}</span></div>' for n,p,s,c,a in items)
    out['eval'] = f'''<section class="slide">
  {hdr(3,"解決方案設計與使用情境",stg(1)+'把「準備好了沒」變成<span class="red">看得見的分數</span>')}
  <div class="slide-body">
    <div class="ev">
      <div class="ev-main reveal d1">
        <div class="ev-h"><b>認養人分數</b><span>6 項加總・滿分 100</span></div>
        <div class="ev-bar">{bar}</div>
        <div class="ev-leg">{leg}</div>
        <div class="ev-adj"><span class="plus">＋5 照顧久待犬貓</span><span class="plus">＋1 按時回報（上限 5）</span><span class="minus">－ 放棄面談・棄養・拒絕追蹤</span></div>
        <div class="ev-path">{ic("arrow",28,"#fff",2.6)}<span>分數不是門檻，是<b>補強路徑</b>：小美 10 分 → 做完測驗、去當志工，就能往上加</span></div>
      </div>
      <div class="ev-side">
        <div class="ev-card reveal d2"><div class="ev-tag">申請前必做</div><b>{ic("coin",34,PW)}飼養成本試算</b>
          <div class="ev-q">先算清楚：養牠一輩子要花多少錢？</div>
          <div class="ev-flow"><span><em>每月</em>2,700 元</span><i>→</i><span><em>每年（含醫療預備）</em>3.7 萬</span><i>→</i><span class="big"><em>未來 10 年</em>37.4 萬</span></div>
          <div class="ev-cmp">對照你的預算，系統亮燈</div>
          <div class="ev-lights"><span class="g">夠用</span><span class="y">有點緊</span><span class="r">先再想想</span></div></div>
        <div class="ev-card reveal d3"><div class="ev-tag">申請前必做</div><b>{ic("check",30,G)}飼養承諾書</b>
          <ul><li>終養不棄養</li><li>結紮・疫苗按時</li><li>寵物登記</li><li>配合回報</li><li>遇變故先求助</li></ul>
          <em>送養後回報時逐項對照</em></div>
      </div>
    </div>
    <div class="est-note">試算金額以貓為例；權重與加扣分為初稿，將依收容所意見調整</div>
  </div>
  {footer(["認養人","收容所"],"06")}
</section>'''

    # ---------- 雙向配對 + 申請順位 ----------
    out['match'] = f'''<section class="slide">
  {hdr(3,"解決方案設計與使用情境",stg(2)+'AI 雙向配對：<span class="red">人選牠、牠也選人</span>')}
  <div class="slide-body">
    <div class="mz">
      <div class="mz-card reveal d1">
        <div class="mz-h">{ic("heart",32,R)}AI 怎麼配對</div>
        <div class="mz-two">
          <div class="mz-in h"><b>{ic("user",28,H)}你想要什麼</b><span>犬貓・年紀・個性・體型</span></div>
          <div class="mz-x">⇄</div>
          <div class="mz-in p"><b>{ic("paw",28,PW)}牠適合什麼家</b><span>怕吵・要陪伴・能否有小孩</span></div>
        </div>
        <div class="mz-steps">
          <div><i>1</i><b>篩掉不合的</b><span>怕吵的貓，不推給有幼童的家</span></div>
          <div><i>2</i><b>算合拍度排序</b><span>你的偏好＋牠的需求＋AI 合拍度</span></div>
          <div class="hi"><i>3</i><b>附理由推薦</b><span>「奶茶和你 94% 合拍，因為…」</span></div>
        </div>
      </div>
      <div class="mz-card reveal d2">
        <div class="mz-h">{ic("flag",32,R)}申請與順位</div>
        <div class="mz-tl">
          <div><span class="dot"></span><b>7 天</b><em>開放申請，每人最多 3 隻</em></div>
          <div><span class="dot"></span><b>排順位</b><em>依合拍度＋必做完成度</em></div>
          <div><span class="dot"></span><b>48 小時</b><em>第 1 順位回覆</em></div>
          <div class="end"><span class="dot"></span><b>面談</b><em>由收容所決定</em></div>
        </div>
        <div class="mz-loop">{ic("loop",26,"#fff")}沒選上 → AI 立刻推薦其他犬貓</div>
      </div>
    </div>
  </div>
  {footer(["認養人","收容所"],"07")}
</section>'''

    # ---------- AI 特徵關聯配對（概念延伸自 receipt 專案） ----------
    AFN = [("積極度","很積極"),("飼養經驗","有經驗"),("在家時間","常在家"),("經濟餘裕","預算充裕"),("居住空間","公寓"),("家庭熱鬧度","家裡安靜"),("運動習慣","偏宅"),("做功課程度","認真做功課")]
    PFN = [("親人程度","很親人"),("活動量","活動量小"),("陪伴需求","需要陪伴"),("照護難度","需要細心照顧"),("醫療需求","有慢性病"),("怕吵程度","怕吵")]
    LINKS = [(0,3,'g',9),(1,3,'g',7),(3,4,'g',7),(2,2,'g',5),(6,1,'g',4),(5,5,'g',4),(0,4,'n',0),(0,0,'n',0),(1,5,'n',0),(4,1,'n',0),(5,0,'n',0),(7,3,'n',0)]
    W_, Hh, top, gap = 1010, 500, 34, 61
    ya = lambda i: top + i*gap
    yb = lambda j: top + gap + j*gap
    L, Rx = 250, W_-250
    paths = ''
    for i,j,t,w in sorted(LINKS, key=lambda x: x[3]):
        y1, y2 = ya(i), yb(j); mx = (L+Rx)/2
        if t == 'n':
            paths += f'<path d="M{L} {y1} C{mx} {y1},{mx} {y2},{Rx} {y2}" stroke="#D0D5DD" stroke-width="2" fill="none" stroke-dasharray="6 6"/>'
        else:
            paths += f'<path d="M{L} {y1} C{mx} {y1},{mx} {y2},{Rx} {y2}" stroke="#0E8A7E" stroke-width="{w}" fill="none" opacity=".85"/>'
    def chip(x, y, k, v, cls):
        fill, col = ('#e6eaf2', '#3c4a63') if cls == 'h' else ('#fff0dc', '#b8620a')
        return (f'<rect x="{x}" y="{y-25}" width="240" height="50" rx="14" fill="{fill}"/>'
                f'<text x="{x+16}" y="{y+8}" font-size="23" font-weight="900" fill="{col}">{v}</text>'
                f'<text x="{x+224}" y="{y+7}" font-size="16" font-weight="700" fill="#98A2B3" text-anchor="end">{k}</text>')
    chips = ''.join(chip(0, ya(i), k, v, 'h') for i,(k,v) in enumerate(AFN))
    chips += ''.join(chip(W_-240, yb(j), k, v, 'p') for j,(k,v) in enumerate(PFN))
    dots = ''.join(f'<circle cx="{L}" cy="{ya(i)}" r="7" fill="#3c4a63"/>' for i in range(len(AFN)))
    dots += ''.join(f'<circle cx="{Rx}" cy="{yb(j)}" r="7" fill="#e8891c"/>' for j in range(len(PFN)))
    svg = f'<svg width="{W_}" height="{Hh}" viewBox="0 0 {W_} {Hh}" style="font-family:inherit">{paths}{chips}{dots}</svg>'
    out['fit'] = f'''<section class="slide">
  {hdr(4,"AI 應用方法",'人和牠的特徵不一樣，<span class="red">AI 找出哪種人配哪種牠</span>最會成功')}
  <div class="slide-body">
    <div class="ft">
      <div class="ft-card reveal d1">
        <div class="ft-step"><i>1</i>兩邊各有不同的特徵，AI 找出它們之間的關聯</div>
        <div class="ft-cols"><span class="h">{ic("user",22,H)}小美的 8 個特徵</span><span class="mid">線越粗＝關聯越強</span><span class="p">奶茶的 6 個特徵{ic("paw",22,PW)}</span></div>
        {svg}
      </div>
      <div class="ft-right">
        <div class="ft-card reveal d2">
          <div class="ft-step"><i>2</i>先用專家規則，再從真實結果學習</div>
          <em class="ft-src2">第一版：收容所經驗＋退養原因研究訂規則；試辦累積留養結果後，改由 AI 學權重。例如：</em>
          <div class="ft-rule g"><b>很積極</b>×<b>需要細心照顧</b><span>→ 留養率高</span></div>
          <div class="ft-rule g"><b>常在家</b>×<b>需要陪伴</b><span>→ 留養率高</span></div>
          <div class="ft-rule r"><b>家裡熱鬧</b>×<b>怕吵</b><span>→ 退養風險高</span></div>
        </div>
        <div class="ft-card reveal d3">
          <div class="ft-step"><i>3</i>算出合拍度，推給雙方</div>
          <div class="ft-big"><b>94<small>%</small></b><span>小美 × 奶茶<br><em>老貓需要細心照顧，正好遇到很積極、有經驗的小美</em></span></div>
          <div class="ft-push h">{ic("user",24,H)}<b>認養人收到</b><span>「奶茶和你 94% 合拍」</span></div>
          <div class="ft-push p">{ic("home",24,PW)}<b>收容所收到</b><span>「最適合奶茶的 3 位認養人」</span></div>
        </div>
      </div>
    </div>
  </div>
  {footer(["認養人","收容所"],"08")}
</section>'''

    # ---------- 送養後守護 ----------
    pts = ["1 週","1 月","3 月","6 月","12 月","18 月","24 月"]
    tl = ''.join(f'<div{" class=on" if i==2 else ""}><span></span><b>{p}</b></div>' for i,p in enumerate(pts))
    def help_(icon, k, v):
        return f'<div class="gd-help">{ic(icon,30,R)}<div><b>{k}</b><em>{v}</em></div></div>'
    out['guard'] = f'''<section class="slide">
  {hdr(3,"解決方案設計與使用情境",stg(3)+'帶回家之後：<span class="red">有人陪、有錢備、有路可走</span>')}
  <div class="slide-body">
    <div class="gd">
      <div class="gd-left">
        <div class="gd-card reveal d1">
          <div class="gd-h">{ic("cam",28,R)}<b>1 分鐘回報</b><span>拍照＋選擇題，可換企業贊助的飼料</span></div>
          <div class="gd-tl">{tl}</div>
        </div>
        <div class="gd-card reveal d2">
          <div class="gd-h">{ic("spark",28,R)}<b>AI 判讀棄養風險</b><span>回報選項＋文字＋是否準時</span></div>
          <div class="rk-msg"><em>小美・送養 3 個月</em>「亂尿：經常」「最近要<mark>搬家</mark>，房東好像<mark>不能養</mark>」</div>
          <div class="rk-lv"><div class="lo"><b>低</b>持續回報</div><div class="md"><b>中</b>推文章與課程</div><div class="hi"><b>高</b>通知收容所聯繫</div></div>
        </div>
      </div>
      <div class="gd-right reveal d3">
        <div class="gd-rh">{ic("hand",30,"#fff")}我需要幫助</div>
        {help_("paw","行為問題","課程與訓練師")}
        {help_("coin","經濟困難","預備金與補助")}
        {help_("home","生活變動","臨時寄養媒合")}
        {help_("loop","真的無法飼養","收容所重新媒合")}
        <div class="gd-ins">{ic("shield",24,G)}<span><b>寵物儲蓄險</b>平時存預備金；給付與寵物傷亡無關</span></div>
      </div>
    </div>
  </div>
  {footer(["認養人","收容所","企業"],"08")}
</section>'''

    # ---------- 六個 AI 模組 ----------
    def mod(icon, name, i, a, o, who, star=False):
        col = '#fff' if star else R
        return (f'<div class="md-card{" star" if star else ""} reveal d2"><div class="md-top"><span>{ic(icon,30,col)}</span><b>{name}</b></div>'
                f'<div class="md-row"><em>輸入</em><span>{i}</span></div>'
                f'<div class="md-row ai"><em>{ic("spark",16,"#FFD27A")}AI</em><span>{a}</span></div>'
                f'<div class="md-row out"><em>輸出</em><span>{o}</span></div>'
                f'<div class="md-who">{ic("user",18,G)}{who}</div></div>')
    out['mods'] = f'''<section class="slide">
  {hdr(4,"AI 應用方法",'六個 AI 模組：<span class="red">AI 先整理，最後由人決定</span>')}
  <div class="slide-body">
    <div class="md-grid">
      {mod("cam","健檢紀錄辨識","健檢紀錄本照片","OCR ＋語言模型抽出疫苗與日期","結構化紀錄・完整度","飼主確認")}
      {mod("heart","雙向配對","問卷・生活條件・犬貓行為","硬條件 → 相容規則 → 向量相似","排序名單＋推薦理由","認養人決定申請",True)}
      {mod("chat","對話找寵物","「想要安靜的貓」","語言模型轉成條件・多輪追問","符合的犬貓清單","認養人")}
      {mod("pin","圖片搜尋","一張照片","圖像向量相似度檢索","相似犬貓與地點","使用者確認")}
      {mod("book","知識庫問答","飼養問題","RAG 檢索政府與獸醫衛教","附來源回答・急症轉介","轉介獸醫")}
      {mod("alert","棄養風險預警","回報選項・文字・準時","規則＋語言模型判讀壓力訊號","風險三級＋處置","收容所判斷聯繫",True)}
    </div>
    <div class="a-foot reveal d4">{ic("shield",26,G)}AI 不診斷、不給治療指示；目前 Demo 以規則模擬，<b>決賽版接上模型</b></div>
  </div>
  {footer(page="10")}
</section>'''

    # ---------- 六個 AI 模組（簡化版：依階段分三欄） ----------
    def m2(icon, name, flow, star=False):
        col = '#fff' if star else R
        return (f'<div class="m2{" star" if star else ""}"><span class="m2-ico">{ic(icon,30,col)}</span>'
                f'<div><b>{name}</b><em>{flow}</em></div></div>')
    def col2(cls, stage, who, mods, d):
        return (f'<div class="m2-col {cls} reveal d{d}"><div class="m2-h"><b>{stage}</b></div>{mods}'
                f'<div class="m2-who">{ic("user",20,G)}最後由<b>{who}</b>決定</div></div>')
    out['mods'] = f'''<section class="slide">
  {hdr(4,"AI 應用方法",'六個 AI 模組，分在<span class="red">三個階段</span>')}
  <div class="slide-body">
    <div class="m2-grid">
      {col2("", "認養前", "飼主", m2("cam","健檢紀錄辨識","拍照 → 疫苗紀錄") + m2("book","知識庫問答","提問 → 附來源回答"), 1)}
      {col2("hero", "認養時", "認養人", m2("heart","雙向配對","問卷 → 推薦＋理由",True) + m2("chat","對話找寵物","一句話 → 犬貓清單") + m2("pin","圖片搜尋","照片 → 相似犬貓"), 2)}
      {col2("teal", "認養後", "收容所", m2("alert","棄養風險預警","回報 → 風險三級",True) + '<div class="m2-lv"><span class="lo">低<em>持續回報</em></span><span class="md">中<em>推課程</em></span><span class="hi">高<em>收容所聯繫</em></span></div>', 3)}
    </div>
    <div class="a-foot reveal d4">{ic("shield",26,G)}AI 只整理資訊、不做診斷；<b>最後一步一定是人</b></div>
  </div>
  {footer(page="10")}
</section>'''

    # ---------- 後續發展：三階段 + 合拍度越用越準 + 可延伸 ----------
    def fly(icon, t, d):
        return f'<div class="gw-n"><span>{ic(icon,30,R)}</span><b>{t}</b><em>{d}</em></div>'
    out['road'] = f'''<section class="slide">
  {hdr(7,"後續發展潛力",'三階段落地，讓<span class="red">合拍度越用越準</span>')}
  <div class="slide-body">
    <div class="rd">
      <div class="rd-st reveal d1"><span class="r-chip">階段一</span><b>原型可操作</b><em>接上語言模型、RAG、農業部 API</em></div>
      <i class="rd-ar">{ic("arrow",34,"#C4CAD4")}</i>
      <div class="rd-st amber reveal d2"><span class="r-chip">階段二</span><b>收容所試辦</b><em>1–2 間收容所試辦追蹤與風險預警</em></div>
      <i class="rd-ar">{ic("arrow",34,"#F2B261")}</i>
      <div class="rd-st red reveal d3"><span class="r-chip">階段三</span><b>擴大縣市</b><em>洽談儲蓄險、回報獎勵、串接寵物登記</em></div>
    </div>
    <div class="gw reveal d4">
      <div class="gw-box">
        <div class="gw-h">{ic("loop",30,R)}用的人越多，配對越準</div>
        <div class="gw-row">
          {fly("user","更多人認養","用相遇評估與配對")}<i>{ic("arrow",28,"#C4CAD4")}</i>
          {fly("db","累積回報資料","留養與退養的真實結果")}<i>{ic("arrow",28,"#C4CAD4")}</i>
          {fly("spark","合拍度更準","AI 學到更多成功配對")}<i>{ic("arrow",28,"#C4CAD4")}</i>
          {fly("heart","退養更少","更多犬貓留在原家庭")}
        </div>
        <div class="gw-back">{ic("loop",22,"#0E8A7E")}成功案例帶來口碑，吸引更多人用相遇認養</div>
      </div>
      <div class="gw-box ext">
        <div class="gw-h">{ic("plug",30,R)}還能延伸到</div>
        <div class="gw-ext"><span>{ic("home",26,G)}民間送養・中途之家</span><span>{ic("shop",26,G)}寵物店購買前評估</span><span>{ic("shield",26,G)}寵物保險・企業福利</span></div>
      </div>
    </div>
  </div>
  {footer(page="14")}
</section>'''
    return out


THEME_CSS = '''
  /* ---- 特徵關聯頁 ---- */
  .ft { display:grid; grid-template-columns:1.6fr 1fr; gap:28px; }
  .ft-right { display:flex; flex-direction:column; gap:16px; }
  .ft-card { background:#fff; border:1px solid var(--border); border-radius:24px; box-shadow:var(--shadow-card); padding:20px 28px; display:flex; flex-direction:column; gap:12px; }
  .ft-step { display:flex; align-items:center; gap:12px; font-size:26px; font-weight:900; }
  .ft-step i { font-style:normal; width:40px; height:40px; border-radius:50%; background:var(--red-grad); color:#fff; display:grid; place-items:center; font-family:var(--font-num); font-size:22px; flex:none; }
  .ft-cols { display:flex; justify-content:space-between; align-items:center; font-size:19px; font-weight:900; }
  .ft-cols span { display:flex; align-items:center; gap:8px; } .ft-cols .h { color:var(--human); } .ft-cols .p { color:#b8620a; }
  .ft-cols .mid { color:var(--green); font-size:17px; }
  .ft-src2 { font-style:normal; font-size:19px; color:var(--muted); font-weight:700; }
  .ft-rule { display:flex; align-items:center; gap:10px; border-radius:14px; padding:11px 16px; font-size:22px; font-weight:800; color:var(--muted); }
  .ft-rule b { color:var(--ink); font-weight:900; } .ft-rule span { margin-left:auto; font-weight:900; }
  .ft-rule.g { background:var(--green-soft); } .ft-rule.g span { color:var(--green); }
  .ft-rule.r { background:var(--red-soft); } .ft-rule.r span { color:var(--red); }
  .ft-big { display:flex; align-items:center; gap:18px; }
  .ft-big b { font-family:var(--font-num); font-size:96px; font-weight:800; line-height:1; color:var(--green); }
  .ft-big b small { font-size:44px; } .ft-big span { font-size:24px; font-weight:900; line-height:1.35; }
  .ft-big em { font-style:normal; font-size:17px; color:var(--muted); font-weight:700; }
  .ft-push { display:flex; align-items:center; gap:12px; border-radius:14px; padding:11px 16px; font-size:20px; }
  .ft-push.h { background:var(--human-soft); } .ft-push.p { background:var(--paw-soft); }
  .ft-push b { font-weight:900; } .ft-push span { font-weight:700; margin-left:auto; }
  .ft-foot { margin:12px auto 0; display:flex; align-items:center; gap:12px; font-size:22px; font-weight:700; background:#fff; border:1px solid var(--border); border-radius:999px; padding:12px 30px; box-shadow:var(--shadow-card); width:fit-content; }
  .ft-foot b { color:var(--red); }

  /* ===== v04 theme: 人 ⇄ 牠 ===== */
  :root { --human:#3c4a63; --human-soft:#e6eaf2; --paw:#e8891c; --paw-soft:#fff0dc; }
  .slide:not(.slide-meet) {
    background: linear-gradient(90deg, rgba(230,234,242,.7) 0%, rgba(230,234,242,0) 26%, rgba(255,240,220,0) 74%, rgba(255,240,220,.75) 100%), #fffaf3;
  }
  .slide:not(.slide-meet)::before { content:""; position:absolute; right:96px; top:44px; width:300px; height:70px; opacity:.5; pointer-events:none;
    background:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 300 70'%3E%3Cg fill='%233c4a63'%3E%3Cg opacity='.35' transform='translate(18 44) rotate(80)'%3E%3Cellipse cy='-5' rx='6' ry='9'/%3E%3Cellipse cy='10' rx='5' ry='5'/%3E%3C/g%3E%3Cg opacity='.55' transform='translate(58 26) rotate(80)'%3E%3Cellipse cy='-5' rx='6' ry='9'/%3E%3Cellipse cy='10' rx='5' ry='5'/%3E%3C/g%3E%3Cg opacity='.8' transform='translate(98 44) rotate(80)'%3E%3Cellipse cy='-5' rx='6' ry='9'/%3E%3Cellipse cy='10' rx='5' ry='5'/%3E%3C/g%3E%3C/g%3E%3Cg fill='%23DC2430'%3E%3Cpath transform='translate(150 35)' d='M0 12 C-9 6,-12 0,-8 -5 C-5 -8,-1 -7,0 -3 C1 -7,5 -8,8 -5 C12 0,9 6,0 12Z'/%3E%3C/g%3E%3Cg fill='%23e8891c'%3E%3Cg opacity='.8' transform='translate(202 44) rotate(-90) scale(.7)'%3E%3Cellipse cy='6' rx='10' ry='8.5'/%3E%3Cellipse cx='-12' cy='-5' rx='4' ry='5'/%3E%3Cellipse cx='-4.5' cy='-12' rx='4' ry='5'/%3E%3Cellipse cx='4.5' cy='-12' rx='4' ry='5'/%3E%3Cellipse cx='12' cy='-5' rx='4' ry='5'/%3E%3C/g%3E%3Cg opacity='.55' transform='translate(242 26) rotate(-90) scale(.7)'%3E%3Cellipse cy='6' rx='10' ry='8.5'/%3E%3Cellipse cx='-12' cy='-5' rx='4' ry='5'/%3E%3Cellipse cx='-4.5' cy='-12' rx='4' ry='5'/%3E%3Cellipse cx='4.5' cy='-12' rx='4' ry='5'/%3E%3Cellipse cx='12' cy='-5' rx='4' ry='5'/%3E%3C/g%3E%3Cg opacity='.35' transform='translate(282 44) rotate(-90) scale(.7)'%3E%3Cellipse cy='6' rx='10' ry='8.5'/%3E%3Cellipse cx='-12' cy='-5' rx='4' ry='5'/%3E%3Cellipse cx='-4.5' cy='-12' rx='4' ry='5'/%3E%3Cellipse cx='4.5' cy='-12' rx='4' ry='5'/%3E%3Cellipse cx='12' cy='-5' rx='4' ry='5'/%3E%3C/g%3E%3C/g%3E%3C/svg%3E") no-repeat center/contain; }
  .slide-title .h { color:var(--human); } .slide-title .p { color:var(--paw); }
  .sec-label { letter-spacing:.06em; }

  /* core lanes */
  .cx { display:grid; grid-template-columns:190px repeat(3,1fr); gap:20px 30px; align-items:stretch; }
  .cx-col { text-align:center; font-size:24px; font-weight:900; color:var(--dim); letter-spacing:.2em; }
  .cx-lab { display:flex; flex-direction:column; justify-content:center; gap:2px; border-radius:20px; padding:14px 18px; }
  .cx-lab b { font-size:30px; font-weight:900; } .cx-lab em { font-style:normal; font-size:17px; font-weight:700; color:var(--muted); }
  .cx-lab.h { background:var(--human-soft); color:var(--human); } .cx-lab.p { background:var(--paw-soft); color:#b8620a; }
  .cx-lab.ai { background:var(--red-soft); color:var(--red); }
  .cx-cell { position:relative; display:flex; align-items:center; justify-content:center; text-align:center; font-size:23px; font-weight:800; border-radius:18px; padding:20px 14px; background:#fff; }
  .cx-cell.h { border:2px solid #C9D2E3; color:var(--human); } .cx-cell.p { border:2px solid #F6CF9C; color:#b8620a; }
  .cx-cell.dn::after, .cx-cell.up::after { content:""; position:absolute; left:50%; translate:-50% 0; width:0; height:0; border:11px solid transparent; }
  .cx-cell.dn::after { bottom:-24px; border-top-color:#9AA7BE; }
  .cx-cell.up::after { top:-24px; border-bottom-color:#F2B261; }
  .cx-stage { position:relative; background:#fff; border:1px solid var(--border); border-radius:24px; box-shadow:var(--shadow-card); padding:22px 18px; display:flex; flex-direction:column; align-items:center; gap:10px; }
  .cx-stage.hero { background:var(--red-grad); border:none; color:#fff; box-shadow:0 0 0 10px rgba(220,36,48,.08), var(--shadow-red); }
  .cx-stage.teal { border:2px solid #A7E3D8; }
  .cx-n { position:absolute; left:16px; top:14px; font-family:var(--font-num); font-weight:800; font-size:20px; color:var(--dim); }
  .cx-stage.hero .cx-n { color:rgba(255,255,255,.75); }
  .cx-ico { width:72px; height:72px; border-radius:20px; background:var(--red-soft); display:grid; place-items:center; }
  .cx-stage.hero .cx-ico { background:rgba(255,255,255,.18); } .cx-stage.teal .cx-ico { background:var(--green-soft); }
  .cx-stage b { font-size:32px; font-weight:900; } .cx-stage.teal b { color:var(--green); }
  .cx-stage em { font-style:normal; display:flex; align-items:center; gap:6px; font-size:18px; font-weight:700; background:var(--navy-grad); color:#fff; border-radius:999px; padding:7px 16px; }
  .cx-stage.hero em { background:rgba(27,34,48,.55); }
  .cx-foot { margin:30px auto 0; display:flex; align-items:center; gap:12px; font-size:26px; font-weight:700; background:#fff; border:1px solid var(--border); border-radius:999px; padding:12px 34px; box-shadow:var(--shadow-card); }
  .cx-foot b { color:var(--red); font-weight:900; }

  /* eval */
  /* 解決方案三頁：標題前的階段標籤 */
  .stg { display:inline-flex; align-items:center; gap:12px; vertical-align:middle; font-size:30px; font-weight:900; color:#fff; border-radius:999px; padding:6px 22px 6px 16px; margin-right:18px; position:relative; top:-4px; }
  .stg.s1 { background:#3c4a63; } .stg.s2 { background:var(--red-grad); } .stg.s3 { background:#0E8A7E; }
  .stg-d { display:inline-flex; gap:5px; } .stg-d i { width:11px; height:11px; border-radius:50%; background:rgba(255,255,255,.38); } .stg-d i.on { background:#fff; }
  /* 第 6 頁：AI 雙向配對（簡化版） */
  .mz { display:grid; grid-template-columns:1.25fr 1fr; gap:28px; }
  .mz-card { background:#fff; border:1px solid var(--border); border-radius:24px; box-shadow:var(--shadow-card); padding:28px 32px; display:flex; flex-direction:column; gap:20px; }
  .mz-h { display:flex; align-items:center; gap:12px; font-size:34px; font-weight:900; }
  .mz-two { display:grid; grid-template-columns:1fr auto 1fr; align-items:center; gap:14px; }
  .mz-in { border-radius:18px; padding:16px 20px; display:flex; flex-direction:column; gap:6px; }
  .mz-in.h { background:var(--human-soft); } .mz-in.p { background:var(--paw-soft); }
  .mz-in b { display:flex; align-items:center; gap:8px; font-size:27px; font-weight:900; }
  .mz-in span { font-size:21px; font-weight:700; color:var(--muted); }
  .mz-x { font-size:36px; font-weight:900; color:var(--red); }
  .mz-steps { display:flex; flex-direction:column; gap:12px; }
  .mz-steps div { display:flex; align-items:center; gap:16px; background:var(--surface-soft); border-radius:16px; padding:14px 20px; }
  .mz-steps i { flex:none; width:44px; height:44px; border-radius:50%; background:#fff; color:var(--red); border:2px solid #F6C1C6; display:grid; place-items:center; font-style:normal; font-family:var(--font-num); font-size:24px; font-weight:800; }
  .mz-steps b { font-size:28px; font-weight:900; white-space:nowrap; }
  .mz-steps span { font-size:22px; font-weight:700; color:var(--muted); margin-left:auto; text-align:right; }
  .mz-steps .hi { background:var(--red-grad); } .mz-steps .hi b, .mz-steps .hi span { color:#fff; } .mz-steps .hi i { border-color:#fff; }
  .mz-tl { display:flex; flex-direction:column; gap:0; padding-left:6px; }
  .mz-tl div { position:relative; display:flex; align-items:baseline; gap:18px; padding:0 0 26px 40px; }
  .mz-tl div::before { content:""; position:absolute; left:10px; top:14px; bottom:-6px; width:3px; background:#F6C1C6; }
  .mz-tl div.end { padding-bottom:0; } .mz-tl div.end::before { display:none; }
  .mz-tl .dot { position:absolute; left:0; top:6px; width:23px; height:23px; border-radius:50%; background:#fff; border:5px solid var(--red); }
  .mz-tl b { font-family:var(--font-num); font-size:34px; font-weight:800; min-width:130px; color:var(--red); }
  .mz-tl em { font-style:normal; font-size:23px; font-weight:700; color:var(--ink); }
  .mz-loop { margin-top:auto; display:flex; align-items:center; gap:12px; background:#1B2230; color:#fff; border-radius:16px; padding:16px 20px; font-size:23px; font-weight:800; }
  .ev { display:grid; grid-template-columns:1.4fr 1fr; gap:28px; }
  .ev-main, .ev-card { background:#fff; border:1px solid var(--border); border-radius:24px; box-shadow:var(--shadow-card); padding:26px 32px; }
  .ev-main { display:flex; flex-direction:column; gap:20px; }
  .ev-h { display:flex; align-items:baseline; gap:16px; } .ev-h b { font-size:40px; font-weight:900; } .ev-h span { font-size:24px; color:var(--muted); font-weight:700; }
  .ev-bar { display:flex; height:78px; border-radius:16px; overflow:hidden; gap:3px; }
  .ev-bar div { display:grid; place-items:center; color:#fff; } .ev-bar b { font-family:var(--font-num); font-size:32px; font-weight:800; }
  .ev-leg { display:grid; grid-template-columns:repeat(3,1fr); gap:14px 18px; }
  .ev-leg div { display:flex; align-items:center; flex-wrap:wrap; gap:4px 10px; font-size:25px; }
  .ev-leg i { width:18px; height:18px; border-radius:5px; flex:none; } .ev-leg b { font-weight:900; } .ev-leg span { color:var(--muted); font-size:20px; font-weight:700; width:100%; padding-left:28px; }
  .ev-adj { display:flex; flex-wrap:wrap; gap:10px; }
  .ev-adj span { font-size:22px; font-weight:800; border-radius:999px; padding:7px 18px; }
  .ev-adj .plus { background:var(--green-soft); color:var(--green); } .ev-adj .minus { background:#F4F6F9; color:var(--muted); }
  .ev-path { display:flex; align-items:center; gap:14px; background:var(--red-grad); color:#fff; border-radius:18px; padding:16px 22px; font-size:26px; font-weight:700; line-height:1.4; }
  .ev-path b { color:#FFF1C2; font-weight:900; }
  .ev-side { display:flex; flex-direction:column; gap:20px; }
  .ev-card { display:flex; flex-direction:column; gap:12px; padding:20px 28px; }
  .ev-tag { align-self:flex-start; font-size:19px; font-weight:900; color:var(--dim); background:var(--surface-soft); border-radius:999px; padding:4px 14px; }
  .ev-card > b { display:flex; align-items:center; gap:10px; font-size:32px; font-weight:900; }
  .ev-q { font-size:23px; font-weight:800; color:#b8620a; }
  .ev-flow { display:flex; align-items:center; gap:8px; }
  .ev-flow span { flex:1; text-align:center; font-family:var(--font-num); font-size:28px; font-weight:800; background:var(--paw-soft); color:#9A4A06; border-radius:14px; padding:8px 0 10px; line-height:1.15; }
  .ev-flow span em { display:block; font-family:var(--font-sans); font-style:normal; font-size:18px; font-weight:800; color:#b8620a; }
  .ev-flow span.big { background:linear-gradient(135deg,#F59E0B,#EA6A12); color:#fff; flex:1.25; } .ev-flow span.big em { color:#FFF4E0; }
  .ev-flow i { font-style:normal; color:var(--dim); font-weight:900; font-size:22px; }
  .ev-cmp { font-size:21px; font-weight:800; color:var(--muted); }
  .ev-lights { display:grid; grid-template-columns:repeat(3,1fr); gap:8px; } .ev-lights span { text-align:center; font-size:23px; font-weight:900; border-radius:12px; padding:8px 0; }
  .ev-lights .g { background:var(--green-soft); color:var(--green); } .ev-lights .y { background:var(--amber-soft); color:#C2410C; } .ev-lights .r { background:var(--red-soft); color:var(--red); }
  .ev-card ul { list-style:none; display:flex; flex-wrap:wrap; gap:8px; } .ev-card li { font-size:22px; font-weight:800; background:var(--green-soft); color:var(--green); border-radius:999px; padding:6px 16px; }
  .ev-card > em { font-style:normal; font-size:20px; color:var(--muted); font-weight:700; }

  /* match */
  .mx { display:grid; grid-template-columns:1.35fr 1fr; gap:30px; }
  .mx-left, .mx-right { background:#fff; border:1px solid var(--border); border-radius:24px; box-shadow:var(--shadow-card); padding:26px 30px; display:flex; flex-direction:column; gap:18px; }
  .mx-two { display:grid; grid-template-columns:1fr 50px 1fr; align-items:stretch; }
  .mx-in { border-radius:18px; padding:16px 18px; display:flex; flex-direction:column; gap:4px; }
  .mx-in b { display:flex; align-items:center; gap:8px; font-size:25px; font-weight:900; } .mx-in span { font-size:19px; font-weight:700; } .mx-in em { font-style:normal; font-size:16px; color:var(--muted); font-weight:600; }
  .mx-in.h { background:var(--human-soft); color:var(--human); } .mx-in.p { background:var(--paw-soft); color:#b8620a; }
  .mx-x { display:grid; place-items:center; font-size:34px; font-weight:900; color:var(--red); }
  .mx-fun { display:flex; flex-direction:column; align-items:center; gap:8px; }
  .mx-fun div { display:flex; align-items:center; gap:12px; justify-content:center; font-size:21px; font-weight:800; background:var(--surface-soft); border-radius:14px; padding:12px 14px; color:var(--text); }
  .mx-fun div.hi { background:var(--red-grad); color:#fff; box-shadow:var(--shadow-red); }
  .mx-fun i { font-style:normal; width:30px; height:30px; border-radius:50%; background:var(--navy-grad); color:#fff; font-family:var(--font-num); font-size:16px; display:grid; place-items:center; flex:none; }
  .mx-fun .hi i { background:rgba(255,255,255,.25); }
  .mx-chips { display:flex; gap:10px; flex-wrap:wrap; } .mx-chips span { display:flex; align-items:center; gap:6px; font-size:18px; font-weight:800; color:var(--red); background:var(--red-soft); border-radius:999px; padding:7px 14px; }
  .mx-rh { font-size:28px; font-weight:900; }
  .mx-tl { position:relative; display:flex; flex-direction:column; gap:16px; padding-left:34px; }
  .mx-tl::before { content:""; position:absolute; left:10px; top:10px; bottom:10px; width:3px; background:linear-gradient(#C9D2E3,#F6CF9C,#F03E4D); border-radius:2px; }
  .mx-tl div { position:relative; display:flex; align-items:baseline; gap:14px; }
  .mx-tl .dot { position:absolute; left:-32px; top:8px; width:18px; height:18px; border-radius:50%; background:#fff; border:4px solid #F2B261; }
  .mx-tl .end .dot { background:var(--red); border-color:#FECDD3; }
  .mx-tl b { font-size:26px; font-weight:900; min-width:120px; font-family:var(--font-num),var(--font-sans); } .mx-tl em { font-style:normal; font-size:20px; color:var(--muted); font-weight:700; }
  .mx-loop { margin-top:auto; display:flex; align-items:center; gap:10px; font-size:19px; font-weight:800; color:#fff; background:var(--navy-grad); border-radius:16px; padding:14px 18px; }

  /* guard */
  .gd { display:grid; grid-template-columns:1.4fr 1fr; gap:28px; }
  .gd-left { display:flex; flex-direction:column; gap:20px; }
  .gd-card { background:#fff; border:1px solid var(--border); border-radius:24px; box-shadow:var(--shadow-card); padding:22px 28px; display:flex; flex-direction:column; gap:16px; }
  .gd-h { display:flex; align-items:center; gap:10px; } .gd-h b { font-size:32px; font-weight:900; } .gd-h span { margin-left:8px; font-size:21px; color:var(--muted); font-weight:700; }
  .gd-tl { position:relative; display:grid; grid-template-columns:repeat(7,1fr); }
  .gd-tl::before { content:""; position:absolute; left:7%; right:7%; top:13px; height:4px; background:linear-gradient(90deg,#F2B261,#A7E3D8); border-radius:2px; }
  .gd-tl div { position:relative; display:flex; flex-direction:column; align-items:center; gap:8px; }
  .gd-tl span { width:30px; height:30px; border-radius:50%; background:#fff; border:4px solid #F2B261; }
  .gd-tl div.on span { background:var(--red); border-color:#FECDD3; }
  .gd-tl b { font-family:var(--font-num),var(--font-sans); font-size:23px; font-weight:800; color:var(--muted); }
  .gd-tl div.on b { color:var(--red); }
  .gd-right { background:#fff; border:2px solid var(--border-red); border-radius:24px; box-shadow:var(--shadow-red); padding:0 0 20px; display:flex; flex-direction:column; gap:12px; overflow:hidden; }
  .gd-rh { display:flex; align-items:center; gap:12px; background:var(--red-grad); color:#fff; font-size:32px; font-weight:900; padding:18px 26px; margin-bottom:4px; }
  .gd-help { display:flex; align-items:center; gap:16px; margin:0 22px; padding:12px 16px; border-radius:16px; background:var(--red-soft); }
  .gd-help b { display:block; font-size:27px; font-weight:900; } .gd-help em { font-style:normal; font-size:22px; color:var(--muted); font-weight:700; }
  .gd-ins { margin:4px 22px 0; display:flex; gap:10px; align-items:flex-start; font-size:19px; color:var(--muted); font-weight:600; background:var(--green-soft); border-radius:16px; padding:12px 16px; line-height:1.5; }
  .gd-ins b { display:block; font-size:24px; color:var(--green); font-weight:900; }
  .gd .rk-msg { font-size:26px; padding:14px 22px; }
  .gd .rk-lv div { font-size:22px; } .gd .rk-lv b { font-size:32px; }

  /* modules */
  .md-grid { display:grid; grid-template-columns:repeat(3,1fr); gap:20px 24px; }
  .md-card { background:#fff; border:1px solid var(--border); border-radius:22px; box-shadow:var(--shadow-card); padding:18px 22px; display:flex; flex-direction:column; gap:9px; }
  .md-card.star { border:2px solid var(--border-red); box-shadow:var(--shadow-red); }
  .md-top { display:flex; align-items:center; gap:12px; } .md-top span { width:48px; height:48px; border-radius:14px; background:var(--red-soft); display:grid; place-items:center; }
  .md-card.star .md-top span { background:var(--red-grad); } .md-top b { font-size:26px; font-weight:900; } .md-card.star .md-top b { color:var(--red); }
  .md-row { display:grid; grid-template-columns:62px 1fr; align-items:center; gap:10px; font-size:18px; font-weight:700; border-radius:12px; padding:7px 12px; background:var(--surface-soft); color:var(--muted); }
  .md-row em { font-style:normal; display:flex; align-items:center; gap:4px; font-size:15px; font-weight:900; color:var(--dim); }
  .md-row.ai { background:var(--navy-grad); color:#fff; } .md-row.ai em { color:#FFD27A; }
  .md-row.out { background:var(--amber-soft); color:#C2410C; } .md-row.out em { color:#D9600E; }
  .md-who { display:flex; align-items:center; gap:6px; font-size:17px; font-weight:900; color:var(--green); }

  /* modules v2 */
  .m2-grid { display:grid; grid-template-columns:repeat(3,1fr); gap:28px; align-items:stretch; }
  .m2-col { background:#fff; border:1px solid var(--border); border-radius:26px; box-shadow:var(--shadow-card); padding:0 0 22px; display:flex; flex-direction:column; gap:16px; overflow:hidden; }
  .m2-col.hero { border:2px solid var(--border-red); box-shadow:var(--shadow-red); }
  .m2-col.teal { border:2px solid #A7E3D8; }
  .m2-h { background:var(--surface-soft); padding:16px 26px; } .m2-h b { font-size:28px; font-weight:900; letter-spacing:.12em; color:var(--muted); }
  .m2-col.hero .m2-h { background:var(--red-grad); } .m2-col.hero .m2-h b { color:#fff; }
  .m2-col.teal .m2-h { background:var(--green-soft); } .m2-col.teal .m2-h b { color:var(--green); }
  .m2 { margin:0 22px; display:flex; align-items:center; gap:16px; padding:16px 18px; border-radius:18px; background:#FCFAF8; border:1px solid var(--border); }
  .m2.star { background:var(--red-soft); border-color:#FECDD3; }
  .m2-ico { width:58px; height:58px; border-radius:16px; background:var(--red-soft); display:grid; place-items:center; flex:none; }
  .m2.star .m2-ico { background:var(--red-grad); }
  .m2 b { display:block; font-size:27px; font-weight:900; } .m2.star b { color:var(--red); }
  .m2 em { font-style:normal; font-size:21px; font-weight:700; color:var(--muted); }
  .m2-who { margin:auto 22px 0; display:flex; align-items:center; gap:8px; font-size:21px; font-weight:700; color:var(--muted); padding-top:12px; border-top:1px dashed var(--border); }
  .m2-who b { color:var(--green); font-weight:900; }

  .m2-lv { margin:0 22px; display:flex; flex-direction:column; gap:10px; }
  .m2-lv span { display:flex; align-items:center; gap:14px; font-size:24px; font-weight:900; border-radius:14px; padding:12px 18px; }
  .m2-lv em { font-style:normal; font-size:20px; font-weight:700; }
  .m2-lv .lo { background:var(--green-soft); color:var(--green); } .m2-lv .md { background:var(--amber-soft); color:#C2410C; }
  .m2-lv .hi { background:var(--red-grad); color:#fff; }

  /* road */
  .rd { display:grid; grid-template-columns:1fr 50px 1fr 50px 1fr; align-items:stretch; }
  .rd-ar { display:grid; place-items:center; }
  .rd-st { background:#fff; border:1px solid var(--border); border-radius:22px; box-shadow:var(--shadow-card); padding:20px 24px; display:flex; flex-direction:column; gap:8px; }
  .rd-st b { font-size:30px; font-weight:900; } .rd-st em { font-style:normal; font-size:19px; color:var(--muted); font-weight:600; }
  .rd-st.amber { border-color:var(--border-amber); } .rd-st.amber b { color:#C2410C; } .rd-st.amber .r-chip { color:#C2410C; background:var(--amber-soft); }
  .rd-st.red { border:2px solid var(--border-red); box-shadow:var(--shadow-red); } .rd-st.red b { color:var(--red); } .rd-st.red .r-chip { color:#fff; background:var(--red-grad); }
  .rd-st .r-chip { align-self:flex-start; font-size:17px; }
  .gw { margin-top:26px; display:grid; grid-template-columns:1.75fr 1fr; gap:24px; }
  .gw-box { background:#fff; border:1px solid var(--border); border-radius:24px; box-shadow:var(--shadow-card); padding:22px 28px; display:flex; flex-direction:column; gap:16px; }
  .gw-h { display:flex; align-items:center; gap:10px; font-size:30px; font-weight:900; }
  .gw-row { display:grid; grid-template-columns:1fr 34px 1fr 34px 1fr 34px 1fr; align-items:center; }
  .gw-row > i { display:grid; place-items:center; }
  .gw-n { display:flex; flex-direction:column; align-items:center; text-align:center; gap:6px; }
  .gw-n span { width:62px; height:62px; border-radius:50%; background:var(--red-soft); display:grid; place-items:center; }
  .gw-n b { font-size:24px; font-weight:900; } .gw-n em { font-style:normal; font-size:18px; font-weight:700; color:var(--muted); line-height:1.35; }
  .gw-row .gw-n:last-child span { background:var(--red-grad); } .gw-row .gw-n:last-child span svg { stroke:#fff; }
  .gw-back { display:flex; align-items:center; gap:10px; justify-content:center; background:var(--green-soft); color:var(--green); border-radius:14px; padding:10px 16px; font-size:21px; font-weight:800; }
  .gw-ext { display:flex; flex-direction:column; gap:12px; }
  .gw-ext span { display:flex; align-items:center; gap:12px; background:var(--surface-soft); border-radius:14px; padding:14px 18px; font-size:24px; font-weight:800; }
  .lk-box { margin-top:26px; background:#fff; border:1px solid var(--border); border-radius:24px; box-shadow:var(--shadow-card); padding:20px 28px; display:flex; flex-direction:column; gap:10px; }
  .lk, .lk-h { display:grid; grid-template-columns:260px 40px 300px 1fr; align-items:center; gap:10px; }
  .lk-h { font-size:18px; font-weight:900; color:var(--dim); } .lk-h span, .lk-h em { background:none !important; padding:0 !important; font-style:normal; }
  .lk-h .lk-a { color:var(--human) !important; } .lk-h .lk-b { color:#b8620a !important; }
  .lk span { font-size:21px; font-weight:800; border-radius:12px; padding:9px 14px; text-align:center; }
  .lk .lk-a { background:var(--human-soft); color:var(--human); } .lk .lk-b { background:var(--paw-soft); color:#b8620a; }
  .lk i, .lk-h i { font-style:normal; text-align:center; font-size:24px; font-weight:900; color:var(--dim); }
  .lk em { font-style:normal; font-size:21px; font-weight:800; color:var(--text); padding-left:14px; border-left:4px solid var(--red); }
'''
