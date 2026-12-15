# 相遇進度：右上角 1~8 章節列 + 頁尾「人和牠一路靠近」小軌道 + 結尾相遇頁
# 依大會初賽提案模板規定的 8 個章節名稱
CHAPTERS = ['提案摘要', '問題定義與目標對象', '解決方案設計與使用情境', 'AI 應用方法', 'Demo／Prototype 展示', '獨特性、可行性與預期效益', '後續發展潛力', '團隊與補充資料']

PERSON = ('<g class="jn-h"><circle cx="0" cy="-27" r="8"/><path d="M-10 4 Q-11 -15 0 -16 Q11 -15 10 4 Z"/>'
          '<rect x="-8" y="2" width="6" height="12" rx="3"/><rect x="2" y="2" width="6" height="12" rx="3"/></g>')
CAT = ('<g class="jn-p"><ellipse cx="2" cy="2" rx="13" ry="10"/><circle cx="-10" cy="-10" r="8"/>'
       '<polygon points="-17,-14 -16,-24 -10,-17"/><polygon points="-3,-14 -4,-24 -10,-17"/>'
       '<path d="M14 2 C24 0 24 -12 18 -16" stroke-width="4" stroke-linecap="round" fill="none"/>'
       '<rect x="-8" y="8" width="5" height="6" rx="2.5"/><rect x="6" y="8" width="5" height="6" rx="2.5"/></g>')
HEART = '<path class="jn-heart" d="M0 8 C-9 2 -12 -4 -8 -9 C-5 -12 -1 -11 0 -7 C1 -11 5 -12 8 -9 C12 -4 9 2 0 8Z"/>'

W, H = 620, 50  # 頁尾小軌道尺寸


def meet_track(t):
    """t: 0~1，1 = 相遇"""
    xh = 26 + t * (W / 2 - 26 - 24)
    xp = W - xh
    dots = ''
    n = 9
    for k in range(n):  # 人走過的鞋印、牠走過的腳印
        f = (k + .5) / n
        x = 6 + f * (W / 2 - 40)
        y = H - 8 + (3 if k % 2 else -3)
        if x < xh - 18:
            dots += f'<ellipse class="jn-sh" cx="{x:.0f}" cy="{y}" rx="3" ry="4.5" opacity="{.25 + .5 * f:.2f}"/>'
        if W - x > xp + 18:
            dots += f'<circle class="jn-pw" cx="{W - x:.0f}" cy="{y}" r="3.4" opacity="{.25 + .5 * f:.2f}"/>'
    heart = f'<g transform="translate({W/2:.0f} 12) scale({.9 + t * .5:.2f})" opacity="{.15 + .85 * t ** 3:.2f}">{HEART}</g>'
    return (f'<div class="jn-track" title="人和牠的距離"><svg width="{W*1.2:.0f}" height="{H*1.2:.0f}" viewBox="0 0 {W} {H}">'
            f'<line x1="6" y1="{H-8}" x2="{W-6}" y2="{H-8}" class="jn-road"/>{dots}{heart}'
            f'<g transform="translate({xh:.0f} {H-22})">{PERSON}</g>'
            f'<g transform="translate({xp:.0f} {H-20}) scale(-1 1)">{CAT}</g></svg>'
            f'</div>')


def chapter_nav(cur):
    items = []
    for i, name in enumerate(CHAPTERS, 1):
        cls = 'on' if i == cur else ('done' if i < cur else '')
        lab = f'<b>{name}</b>'
        items.append(f'<span class="cn {cls}"><i>{i}</i>{lab}</span>')
    return f'<div class="ch-nav" aria-label="章節進度">{"".join(items)}</div>'


# 投影片索引 → 章節（0 封面、最後一頁結尾不顯示章節）
PAGE_CH = [0, 1, 2, 2, 3, 3, 3, 3, 4, 4, 5, 6, 7, 8]

CLOSING = '''<section class="slide slide-end">
  <svg class="end-trail" viewBox="0 0 1920 1080" aria-hidden="true">
    <defs>
      <g id="enShoe"><ellipse cx="0" cy="-7" rx="10" ry="15"/><ellipse cx="0" cy="17" rx="8" ry="8"/></g>
      <g id="enPaw"><ellipse cx="0" cy="6" rx="10" ry="8.5"/><ellipse cx="-12" cy="-5" rx="4" ry="5.2"/>
        <ellipse cx="-4.5" cy="-12" rx="4" ry="5.4"/><ellipse cx="4.5" cy="-12" rx="4" ry="5.4"/><ellipse cx="12" cy="-5" rx="4" ry="5.2"/></g>
    </defs>
    <g id="enShoes"></g><g id="enPaws"></g>
    <g transform="translate(960 610)">
      <circle r="230" fill="#fff" opacity=".7"/>
      <circle r="196" fill="none" stroke="#F7C2C8" stroke-width="3" stroke-dasharray="12 12"/>
      <g transform="translate(-58 40) scale(5.2)">PERSON</g>
      <g transform="translate(70 62) scale(-4.6 4.6)">CAT</g>
      <g transform="translate(6 -175) scale(6)">HEART</g>
    </g>
  </svg>
  <div class="end-top">
    <div class="mt-kicker reveal d1"><i></i>謝謝聆聽｜相遇・AI 雙向認養守護平台<i></i></div>
    <h1 class="reveal d2"><span class="h">人</span>和<span class="p">牠</span>，在這裡<span class="c">相遇</span></h1>
    <div class="end-sub reveal d3">準備好的人，遇見適合的牠，<b>一起走到終老</b></div>
  </div>
  <div class="end-steps reveal d4">
    <span class="h">認養前｜評估準備</span><i>→</i><span class="p">認養時｜雙向配對</span><i>→</i><span class="x">認養後｜守護陪伴</span>
  </div>
  <div class="slide-footer"><div class="footer-left">
    <svg class="rc-logo" viewBox="0 0 480 256" role="img" aria-label="ROYAL CANIN 法國皇家"><use href="#rc-logo-symbol"/></svg>
    <span class="footer-sep" style="height:58px"></span><span class="cv-team"><em>團隊</em><b>Petter佩特寵物</b><i></i><span>李奕儒・李倫安・陳力瑜</span></span>
  </div>MEET<span class="page-num"></span></div>
  <script>
  (function(){
    var NS="http://www.w3.org/2000/svg";
    function put(p,ref,cls,x,y,deg,s,op){var u=document.createElementNS(NS,"use");u.setAttribute("href",ref);u.setAttribute("class",cls);
      u.setAttribute("transform","translate("+x.toFixed(1)+" "+y.toFixed(1)+") rotate("+deg.toFixed(1)+") scale("+s+")");u.setAttribute("opacity",op.toFixed(2));p.appendChild(u);}
    function trail(p,ref,cls,x0,y0,x1,y1,n,side){for(var i=0;i<n;i++){var t=i/(n-1),x=x0+(x1-x0)*t,y=y0+(y1-y0)*t+Math.sin(t*Math.PI)*-30,
      ang=Math.atan2(y1-y0,x1-x0)*180/Math.PI+90,off=(i%2?1:-1)*16;
      put(p,ref,cls,x,y+off,ang+(i%2?6:-6)*side,1.2,0.15+0.6*t);}}
    trail(document.getElementById("enShoes"),"#enShoe","mt-shoe",120,820,700,760,11,1);
    trail(document.getElementById("enPaws"),"#enPaw","mt-paw",1800,820,1220,760,12,-1);
  })();
  </script>
</section>'''.replace('PERSON', PERSON).replace('CAT', CAT).replace('HEART', HEART)

JOURNEY_CSS = '''
  /* ===== 相遇進度：章節列 + 人牠靠近軌道 ===== */
  .slide::before { display:none !important; }
  .ch-nav { position:absolute; top:16px; left:104px; right:104px; height:34px; display:flex; align-items:stretch; gap:6px; z-index:3; }
  /* 章節標題（1~8）保留顯示 */
  .ch-nav .cn { flex:1 1 auto; display:flex; align-items:center; justify-content:center; gap:6px; border-radius:9px; background:#F3EFEB; color:#A3ABB8; font-weight:800; padding:0 8px; white-space:nowrap; }
  .ch-nav .cn b { font-size:16px; font-weight:800; white-space:nowrap; }
  .ch-nav .cn.done { color:#C9707A; background:#FCEDEE; }
  .ch-nav .cn i { font-style:normal; width:22px; height:22px; border-radius:50%; background:#fff;
    display:grid; place-items:center; font-family:var(--font-num); font-size:13px; flex:none; }
  .ch-nav .cn.done i { color:var(--red); }
  .ch-nav .cn.on { background:var(--red-grad); color:#fff; box-shadow:0 6px 16px rgba(220,36,48,.25); }
  .ch-nav .cn.on i { color:var(--red); }
  .ch-nav .cn.on b { font-size:16px; font-weight:900; }
  .slide-footer { position:absolute; }
  .jn-track { position:absolute; left:660px; bottom:-4px; display:flex; align-items:center; gap:12px; }
  .jn-track svg { display:block; overflow:visible; }
  .jn-road { stroke:#E4DCD3; stroke-width:2; stroke-dasharray:6 7; }
  .jn-h { fill:#3c4a63; } .jn-p { fill:#e8891c; stroke:#e8891c; stroke-width:0; } .jn-p path { stroke-width:4; }
  .jn-sh { fill:#3c4a63; } .jn-pw { fill:#e8891c; } .jn-heart { fill:#DC2430; }
  .jn-cap { font-size:15px; font-weight:800; color:var(--dim); letter-spacing:.08em; width:84px; }

  .slide-end { --human:#3c4a63; --paw:#e8891c; padding:0;
    background: linear-gradient(90deg, #e6eaf2 0%, rgba(230,234,242,0) 40%, rgba(255,240,220,0) 60%, #fff0dc 100%), #fffaf3; }
  .slide-end .end-trail { position:absolute; inset:0; width:1920px; height:1080px; }
  .slide-end .end-trail .jn-h { fill:#3c4a63; }
  .slide-end .jn-track { left:1110px !important; transform:scale(.72); transform-origin:left bottom; }
  .end-top { position:absolute; left:0; right:0; top:70px; text-align:center; }
  .slide-end h1 { margin-top:22px; font-size:104px; font-weight:900; letter-spacing:.04em; line-height:1.1; }
  .slide-end h1 .h { color:var(--human); } .slide-end h1 .p { color:var(--paw); } .slide-end h1 .c { color:var(--red); }
  .end-sub { margin-top:18px; font-size:34px; color:var(--muted); font-weight:500; }
  .end-sub b { color:var(--red); font-weight:900; }
  .end-steps { position:absolute; left:0; right:0; bottom:150px; display:flex; justify-content:center; align-items:center; gap:18px; }
  .end-steps span { font-size:24px; font-weight:900; padding:12px 26px; border-radius:999px; background:#fff; box-shadow:0 6px 20px rgba(60,40,30,.08); }
  .end-steps .h { color:var(--human); } .end-steps .p { color:#b8620a; } .end-steps .x { color:var(--red); }
  .end-steps i { font-style:normal; font-size:28px; color:#C4CAD4; font-weight:900; }
  .end-thanks { position:absolute; right:110px; bottom:236px; font-size:30px; font-weight:900; color:var(--muted); letter-spacing:.3em; display:none; }
  .slide-end .slide-footer { left:110px; right:110px; }
'''


def add_journey(S):
    n = len(S)
    out = []
    for i, s in enumerate(S):
        last = i == n - 1
        if i == 0:
            out.append(s); continue
        t = 1.0 if last else i / (n - 1)
        track = meet_track(t)
        if last:
            s = s.replace('MEET', track)
        else:
            k = s.rindex('<span class="page-num">')
            s = s[:k] + track + s[k:]
            ch = PAGE_CH[i] if i < len(PAGE_CH) else 8
            k = s.index('>') + 1  # 緊接在 <section ...> 之後
            s = s[:k] + chapter_nav(ch) + s[k:]
        out.append(s)
    return out
