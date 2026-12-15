COVER = '''<section class="slide slide-meet active">
  <div class="mt-top">
    <div class="mt-kicker reveal d1"><i></i>2026 法國皇家 AI for Pets 創新徵件計畫｜相遇主題<i></i></div>
    <div class="mt-name reveal d1"><em>作品名稱</em><b>相遇</b><span>AI 雙向認養守護平台</span></div>
    <h1 class="reveal d2"><span class="h">人</span>在選牠<span class="c">，</span><span class="p">牠</span>也在選人</h1>
    <div class="mt-sub reveal d3">認養不是終點：讓彼此<b>適合地相遇，一起走到終老</b></div>
  </div>

  <svg class="mt-trail" viewBox="0 0 1920 1080" aria-hidden="true">
    <defs>
      <g id="mtShoe"><ellipse cx="0" cy="-7" rx="10" ry="15"/><ellipse cx="0" cy="17" rx="8" ry="8"/></g>
      <g id="mtPaw"><ellipse cx="0" cy="6" rx="10" ry="8.5"/><ellipse cx="-12" cy="-5" rx="4" ry="5.2"/>
        <ellipse cx="-4.5" cy="-12" rx="4" ry="5.4"/><ellipse cx="4.5" cy="-12" rx="4" ry="5.4"/><ellipse cx="12" cy="-5" rx="4" ry="5.2"/></g>
    </defs>
    <g id="mtShoes"></g><g id="mtPaws"></g>
  </svg>

  <div class="mt-side l reveal d2"><span class="big">人 →</span><br>想認養的人<small>不知道自己準備好沒、哪隻適合</small></div>
  <div class="mt-side r reveal d2"><span class="big">← 牠</span><br>收容所的犬貓<small>怕吵、要陪伴，也有適合牠的家</small></div>

  <div class="mt-hub reveal d3">
    <svg width="62" height="62" viewBox="-20 -20 40 40" fill="#fff"><ellipse cx="0" cy="6" rx="10" ry="8.5"/><ellipse cx="-12" cy="-5" rx="4" ry="5.2"/><ellipse cx="-4.5" cy="-12" rx="4" ry="5.4"/><ellipse cx="4.5" cy="-12" rx="4" ry="5.4"/><ellipse cx="12" cy="-5" rx="4" ry="5.2"/></svg>
    <b>相遇</b><small>一起走到終老</small>
  </div>

  <div class="mt-cards reveal d4">
    <div class="mt-card h"><span class="dir">人 → 牠</span><div><h3>飼養前評估</h3><p>分數＋補強路徑，<b>準備好</b>才帶回家</p></div></div>
    <div class="mt-card p"><span class="dir">牠 → 人</span><div><h3>雙向 AI 配對</h3><p>怕吵的貓，不推給有幼童的家</p></div></div>
    <div class="mt-card x"><span class="dir">人 ⇄ 牠</span><div><h3>送養後守護</h3><p>回報判讀風險，<b>棄養前</b>就介入</p></div></div>
  </div>

  <div class="slide-footer"><div class="footer-left">
    <svg class="rc-logo" viewBox="0 0 480 256" role="img" aria-label="ROYAL CANIN 法國皇家"><use href="#rc-logo-symbol"/></svg>
    <span class="footer-sep" style="height:58px"></span><span class="cv-team"><em>團隊</em><b>Petter佩特寵物</b><i></i><span>李奕儒・李倫安・陳力瑜</span></span>
  </div><span class="page-num">提案日期：2027 年 1 月</span></div>

  <style>
    .cv-team { display:inline-flex; align-items:center; gap:16px; color:var(--text); }
    .cv-team em { font-style:normal; font-size:22px; font-weight:900; color:#fff; background:var(--red-grad); border-radius:999px; padding:4px 16px; }
    .cv-team b { font-size:36px; font-weight:900; color:var(--ink); letter-spacing:.01em; }
    .cv-team i { width:2px; height:30px; background:#D9DEE6; }
    .cv-team span { font-size:30px; font-weight:800; color:#344054; letter-spacing:.04em; }
  </style>
  <script>
  (function(){
    var NS="http://www.w3.org/2000/svg", hub={x:960,y:600};
    function put(p,ref,cls,x,y,deg,s,op){var u=document.createElementNS(NS,"use");u.setAttribute("href",ref);u.setAttribute("class",cls);
      u.setAttribute("transform","translate("+x.toFixed(1)+" "+y.toFixed(1)+") rotate("+deg.toFixed(1)+") scale("+s+")");u.setAttribute("opacity",op.toFixed(2));p.appendChild(u);}
    function trail(p,ref,cls,x0,y0,x1,y1,n,side){for(var i=0;i<n;i++){var t=i/(n-1),x=x0+(x1-x0)*t,y=y0+(y1-y0)*t+Math.sin(t*Math.PI*1.4)*40,
      dx=(x1-x0)/n,dy=(y1-y0)/n+Math.cos(t*Math.PI*1.4)*40*Math.PI*1.4/n,ang=Math.atan2(dy,dx)*180/Math.PI+90,nx=-dy,ny=dx,L=Math.hypot(nx,ny)||1,off=(i%2?1:-1)*18;
      put(p,ref,cls,x+nx/L*off,y+ny/L*off,ang+(i%2?6:-6)*side,1.35,0.22+0.78*t);}}
    trail(document.getElementById("mtShoes"),"#mtShoe","mt-shoe",150,730,hub.x-200,hub.y,12,1);
    trail(document.getElementById("mtPaws"),"#mtPaw","mt-paw",1770,730,hub.x+200,hub.y,14,-1);
  })();
  </script>
</section>'''

COVER_CSS = '''
  /* ===== 封面：人選牠，牠也選人 ===== */
  .slide-meet { --human:#3c4a63; --human-soft:#e6eaf2; --paw:#e8891c; --paw-soft:#fff0dc; padding:0;
    background: linear-gradient(90deg, var(--human-soft) 0%, rgba(230,234,242,0) 42%, rgba(255,240,220,0) 58%, var(--paw-soft) 100%), #fffaf3; }
  .mt-top { position:absolute; left:0; right:0; top:70px; text-align:center; }
  .mt-kicker { display:inline-flex; align-items:center; gap:14px; font-size:22px; letter-spacing:.2em; color:var(--muted); font-weight:700; }
  .mt-kicker i { width:44px; height:2px; background:var(--red); display:inline-block; }
  .slide-meet h1 { margin-top:14px; font-size:104px; font-weight:900; letter-spacing:.04em; line-height:1.1; }
  .slide-meet h1 .h { color:var(--human); } .slide-meet h1 .p { color:var(--paw); } .slide-meet h1 .c { color:var(--red); }
  .mt-name { margin-top:18px; display:inline-flex; align-items:center; gap:14px; background:#fff; border:1.5px solid #F3C9CC; border-radius:999px; padding:6px 26px 6px 8px; box-shadow:0 6px 18px rgba(220,36,48,.08); }
  .mt-name em { font-style:normal; font-size:20px; font-weight:900; color:#fff; background:var(--red-grad); border-radius:999px; padding:4px 14px; }
  .mt-name b { font-size:32px; font-weight:900; color:var(--red); letter-spacing:.08em; }
  .mt-name span { font-size:28px; font-weight:800; color:var(--ink); }
  .mt-top .mt-name { display:flex; width:max-content; margin-left:auto; margin-right:auto; }
  .mt-sub { margin-top:16px; font-size:34px; color:var(--muted); font-weight:500; }
  .mt-sub b { color:var(--red); font-weight:900; }
  .mt-trail { position:absolute; left:0; top:0; width:1920px; height:1080px; }
  .mt-shoe { fill:var(--human); } .mt-paw { fill:var(--paw); }
  .mt-side { position:absolute; top:452px; font-size:27px; font-weight:900; line-height:1.4; }
  .mt-side small { display:block; font-size:20px; font-weight:500; color:var(--muted); margin-top:4px; }
  .mt-side.l { left:110px; color:var(--human); } .mt-side.r { right:110px; text-align:right; color:var(--paw); }
  .mt-side .big { font-family:var(--font-num); font-size:54px; line-height:1; }
  .mt-hub { position:absolute; left:960px; top:600px; translate:-50% -50%; width:272px; height:272px; border-radius:50%;
    background:var(--red-grad); color:#fff; display:flex; flex-direction:column; align-items:center; justify-content:center;
    box-shadow:0 0 0 16px rgba(220,36,48,.12), 0 0 0 34px rgba(220,36,48,.06), 0 26px 56px rgba(220,36,48,.35); }
  .mt-hub b { font-size:54px; font-weight:900; letter-spacing:.08em; margin-top:4px; }
  .mt-hub small { font-size:18px; letter-spacing:.2em; opacity:.9; margin-top:2px; }
  .mt-cards { position:absolute; left:110px; right:110px; bottom:132px; display:grid; grid-template-columns:repeat(3,1fr); gap:32px; }
  .mt-card { background:#fff; border-radius:22px; padding:24px 28px; display:flex; gap:20px; align-items:center; box-shadow:0 6px 24px rgba(60,40,30,.08); border:1px solid rgba(43,37,35,.06); }
  .mt-card .dir { flex:none; font-size:18px; font-weight:700; letter-spacing:.06em; padding:9px 14px; border-radius:999px; white-space:nowrap; }
  .mt-card.h .dir { background:var(--human-soft); color:var(--human); }
  .mt-card.p .dir { background:var(--paw-soft); color:#b8620a; }
  .mt-card.x .dir { background:var(--red-soft); color:var(--red); }
  .mt-card h3 { font-size:28px; font-weight:900; }
  .mt-card p { font-size:19px; color:var(--muted); margin-top:4px; }
  .mt-card p b { color:var(--text); }
  .slide-meet .slide-footer { left:110px; right:110px; }
'''
