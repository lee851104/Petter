"""收容助手 Demo 影片：依 01_收容案/Demo影片/★最新版_收容助手｜Demo影片腳本.md 錄製。

先啟動地端照片模型服務（01_收容案/照片辨識模型/啟動地端模型服務.bat，port 8000），再執行：
    python 00_影片製作/make_shelter.py [輸出.mp4]
"""
import pathlib
import sys

from playwright.sync_api import sync_playwright

from rec import DSF, VIEW_H, VIEW_W, Recorder, Writer, card_page

ROOT = pathlib.Path(__file__).resolve().parents[1]
CASE = ROOT / '01_收容案'
DEMO = (CASE / 'Demo網頁' / '收容案_demo.html').as_uri()
MAP = DEMO + '#map'  # 熱區地圖已合併進主 Demo
OPEN = (CASE / '提案簡報' / '開場頁' / '開場_1比23.html').as_uri()
PHOTO = CASE / '照片辨識模型' / 'data' / 'images' / '1796269998611.png'  # 臺東縣動物收容中心 476791（農業部開放資料）
OUT = sys.argv[1] if len(sys.argv) > 1 else str(CASE / 'Demo影片' / '_render_收容.mp4')
TMP = pathlib.Path(__file__).with_name('_tmp')
TMP.mkdir(exist_ok=True)

B1 = '重點 ① AI 志工派工 <span class="sep">｜</span> AI 建議・人來確認'
B2 = '重點 ② 地端 AI 拍照建檔 <span class="sep">｜</span> 照片不出收容所'
B3 = '重點 ③ 熱區地圖・結紮指數 <span class="sep">｜</span> 國土測繪中心真實底圖'
B4 = '延伸 政府儀表板 <span class="sep">｜</span> 去識別化・無個資'


def card(ctx, body, sec):
    p = ctx.new_page()
    f = TMP / f'card_{abs(hash(body))}.html'
    f.write_text(card_page(body), encoding='utf-8')
    p.goto(f.as_uri())
    p.wait_for_load_state('networkidle')
    p.evaluate('document.fonts.ready')
    r = Recorder(p, cursor=False)
    r.start()
    r.wait(sec)
    seg = r.stop()
    p.close()
    return seg


def gap_card(n, name, q, a):
    return (f'<div class="in d1"><span class="pill">收容現場缺口 {n}｜{name}</span></div>'
            f'<div class="q in d2">{q}</div><div class="arrow in d3">▼</div><div class="big in d4">{a}</div>')


def main():
    segs = []
    with sync_playwright() as pw:
        br = pw.chromium.launch()
        ctx = br.new_context(viewport={'width': VIEW_W, 'height': VIEW_H}, device_scale_factor=DSF, locale='zh-TW')

        # 預熱地端模型：第一次判讀會載入模型比較慢，先跑一張，錄影時才是正常速度
        samples = sorted((CASE / '照片辨識模型' / 'samples').glob('*.jpg')) + sorted((CASE / '照片辨識模型' / 'samples').glob('*.png'))
        if samples:
            for _ in range(2):
                ctx.request.post('http://127.0.0.1:8000/predict?backend=siglip2', timeout=180000,
                                 multipart={'file': {'name': samples[0].name, 'mimeType': 'image/png' if samples[0].suffix == '.png' else 'image/jpeg', 'buffer': samples[0].read_bytes()}})

        # 片頭：作品名稱＋隊名＋組員
        segs.append(card(ctx, '<div class="in d1"><span class="pill">2026 法國皇家 AI for Pets 創新徵件計畫｜收容主題</span></div>'
                              '<div class="big in d2" style="font-size:110px;color:#c8443b;letter-spacing:.06em">收容助手</div>'
                              '<div class="q in d3" style="font-size:38px;font-weight:900;color:#2a2220">AI 志工派工與快速建檔平台</div>'
                              '<div class="foot in d4" style="font-size:30px;padding:16px 40px;margin-top:30px">團隊 <y>Petter 佩特寵物</y>　｜　李奕儒・李倫安・陳力瑜</div>', 3.2))

        # 0:00 開場 1:23
        p = ctx.new_page()
        p.goto(OPEN)
        p.wait_for_load_state('networkidle')
        r = Recorder(p, cursor=False)
        r.start()
        r.wait(14)
        segs.append(r.stop())
        p.close()

        segs.append(card(ctx, gap_card('①', '缺人', '週末志工爆滿，平日餵食清潔卻沒人？', '<em>AI 依缺口自動派工</em>，把人送到最缺時段'), 3.2))

        # 重點 ① 志工派工
        p = ctx.new_page()
        p.goto(DEMO + '#dispatch')
        p.wait_for_load_state('networkidle')
        p.wait_for_timeout(800)
        r = Recorder(p)
        r.start()
        r.badge(B1)
        r.sub('紅格越多，代表<r>平日照護越缺人</r>')
        r.wait(2.6)
        cells = p.locator('#heat td.c')
        vals = cells.evaluate_all('els=>els.map(e=>+e.textContent||0)')
        top = cells.nth(vals.index(max(vals)))
        r.click(top, after=0.4)
        r.zoom_el(p.locator('#cellInfo'), pad=50, maxz=2.2)
        r.sub('點開紅格：<y>餵食、投藥不能斷</y>，急迫度最高')
        r.wait(3.2)
        r.unzoom()
        r.wait(0.4)
        r.click(p.locator('#runAI'), after=0.2)
        r.zoom_el(p.locator('#v-dispatch .kpis'), pad=30, maxz=1.6)
        r.sub('一鍵排班：<y>優先補缺口指數最高的時段</y>')
        r.wait(3.2)
        r.unzoom()
        r.wait(0.3)
        r.click(p.locator('#res tbody tr').first, after=0.3)
        r.zoom_el(p.locator('#phone'), pad=60, maxz=1.8)
        r.sub('推播給附近志工：<y>一鍵接班</y>，不方便可直接婉拒')
        r.wait(3.4)
        r.sub('志工臨時<r>婉拒</r>怎麼辦？')
        r.click(p.locator('#dec'), after=0.6)
        r.zoom_el(p.locator('#res tbody tr').nth(1), pad=110, maxz=1.8)
        r.sub('按下婉拒 → <y>AI 秒找下一位有空且最近的志工遞補！</y>')
        r.wait(3.4)
        r.unzoom()
        summ = p.locator('details.how summary')
        r.click(summ, after=0.5)
        r.zoom_el(p.locator('details.how'), pad=30, maxz=1.6)
        r.sub('<y>缺口指數＝缺人數 × 急迫度 × 動物數</y>，排班由所方確認')
        r.wait(4.2)
        segs.append(r.stop())
        p.close()

        segs.append(card(ctx, gap_card('②', '缺資料', '動物入所手寫建檔耗時，又怕口頭漏交辦？', '<em>地端 AI 看照片</em>，1 分鐘建檔並自動派獸醫'), 3.2))

        # 重點 ② 拍照建檔＋獸醫待辦
        p = ctx.new_page()
        p.goto(DEMO + '#intake')
        p.wait_for_load_state('networkidle')
        p.wait_for_function("document.querySelector('#beStatus') && /已連線/.test(document.querySelector('#beStatus').textContent)", timeout=20000)
        r = Recorder(p)
        r.start()
        r.badge(B2)
        up = p.locator('label.btn:has-text("上傳照片")')
        r.move_to(up)
        p.evaluate(f"__cur.ripple({r.cur[0]},{r.cur[1]})")
        p.locator('#file').set_input_files(str(PHOTO))
        p.wait_for_timeout(300)
        p.evaluate("""() => { const ph = document.querySelector('#photo'); const c = document.createElement('div');
          c.textContent = '真實照片來源：農業部動物認領養開放資料（臺東縣動物收容中心）';
          c.style.cssText = 'position:absolute;right:10px;bottom:10px;background:rgba(0,0,0,.62);color:#fff;font-size:12px;font-weight:700;padding:4px 10px;border-radius:99px;z-index:5';
          ph.style.position = 'relative'; ph.appendChild(c); }""")
        r.sub('上傳收容所<g>真實入所照片</g>，右側欄位還是「等待 AI 判讀」')
        r.wait(3.0)
        r.zoom_el(p.locator('.be-bar'), pad=40, maxz=1.9)
        r.sub('<g>地端模型 YOLO＋SigLIP2</g>：免網路、照片不出收容所')
        r.move_to(p.locator('#beBtns button[data-be="siglip2"]'))
        r.wait(2.8)
        r.unzoom()
        r.click(p.locator('#analyze'), after=0.1)
        p.wait_for_function("document.querySelector('#aiSummary').classList.contains('on')", timeout=60000)
        r.wait(0.6)
        r.zoom_el(p.locator('#aiZone'), pad=30, maxz=1.6)
        r.sub('<g>綠框＝把握 95% 以上才自動填</g>｜<y>黃框＝AI 預填、請人確認</y>')
        r.wait(4.2)
        r.sub('剪耳 AI 沒把握 → 人員看照片點「否」，<y>自動勾選需結紮</y>')
        r.click(p.locator('#qNeut .seg button[data-v="否"]'), after=1.6)
        r.unzoom()
        r.wait(0.3)
        r.sub('白框由所內人員補上暫名與性格，<y>即時算出犬貓分數</y>')
        r.type(p.locator('#fName'), '小橘')
        r.click(p.locator('.seg[data-q="friendly"] button').nth(3), ms=400, after=0.2)
        r.click(p.locator('.seg[data-q="fierce"] button').nth(0), ms=400, after=0.2)
        r.click(p.locator('.seg[data-q="health"] button[data-v="健康"]'), ms=400, after=0.3)
        r.zoom_el(p.locator('.scorebox'), pad=50, maxz=1.8)
        r.wait(2.4)
        r.unzoom()
        r.click(p.locator('#save'), after=0.6)
        r.zoom_el(p.locator('#exportBox'), pad=30, maxz=1.5)
        r.sub('完成建檔！一鍵產生<g>農業部開放資料交換格式</g>')
        r.wait(3.0)
        r.unzoom()
        r.click(p.locator('#nav a[data-v="vet"]'), after=0.6)
        row = p.locator('#vetT tbody tr:has-text("小橘")').first
        row.evaluate("e => { e.style.outline = '4px solid #c8443b'; e.style.outlineOffset = '-2px'; e.style.borderRadius = '10px'; }")
        r.zoom_el(row, pad=40, maxz=1.7)
        r.sub('「小橘」的結紮需求，<y>自動送進獸醫待辦（待辦數 +1）</y>')
        r.wait(3.6)
        segs.append(r.stop())
        p.close()

        segs.append(card(ctx, gap_card('③', '缺熱區', '知道狗在哪，不知道先去哪結紮？', '<em>熱區地圖排出結紮指數</em>，兼顧精準路線與動物隱私'), 3.2))

        # 重點 ③ 熱區地圖
        p = ctx.new_page()
        p.goto(MAP)
        p.wait_for_load_state('networkidle')
        p.wait_for_timeout(1500)
        p.locator('#twTopBtn').click()
        p.wait_for_timeout(2500)
        p.wait_for_load_state('networkidle')
        r = Recorder(p)
        r.start()
        r.badge(B3)
        r.sub('整合<g>國土測繪中心電子地圖</g>，一眼看見全台 79 處熱區')
        r.wait(3.4)
        r.click(p.locator('button[data-jump*="萬華大稻埕"]'), after=2.6)
        p.wait_for_load_state('networkidle')
        r.zoom_el(p.locator('#analysisCard'), pad=30, maxz=1.8)
        r.sub('依未結紮與幼年比例，算出<y>結紮指數 96 分</y>')
        r.wait(3.4)
        r.unzoom()
        r.click(p.locator('#roleSeg button[data-r="pub"]'), after=0.4)
        r.sub('一般民眾只看到 <y>500m 模糊範圍</y>，保護動物安全')
        r.wait(3.2)
        r.click(p.locator('#roleSeg button[data-r="pro"]'), after=0.4)
        r.sub('收容所與政府看<y>精準未結紮點位</y>，安排捕捉路線')
        r.wait(3.2)
        r.click(p.locator('#addSight'), after=0.4)
        cb = p.locator('#osmMap path[stroke-dasharray="6 6"]').first.bounding_box()  # 500m 圈
        r.click_xy(cb['x'] + cb['width'] * 0.5, cb['y'] + cb['height'] * 0.78, after=1.0)
        print('toast:', p.locator('#toast').inner_text())
        r.sub('民眾拍照通報 → <y>AI 比對是否同一隻</y>，結紮指數即時更新')
        r.wait(3.6)
        segs.append(r.stop())
        p.close()

        segs.append(card(ctx, '<div class="in d1"><span class="pill">資料累積後的延伸價值</span></div>'
                              '<div class="q in d2">每筆建檔、派工、通報，都自動彙整</div><div class="arrow in d3">▼</div>'
                              '<div class="big in d4">變成動保機關的一頁決策：<em>資源先投哪裡</em></div>', 3.2))

        # 延伸：政府儀表板
        p = ctx.new_page()
        p.goto(DEMO + '#gov')
        p.wait_for_load_state('networkidle')
        p.wait_for_timeout(2500)
        p.wait_for_load_state('networkidle')
        r = Recorder(p)
        r.start()
        r.badge(B4)
        r.zoom_el(p.locator('#govK'), pad=16, maxz=1.8)
        r.sub('四個監控指標＋<y>近 6 個月趨勢</y>，虛線是目標，一眼看出偏高偏低')
        r.wait(3.8)
        r.unzoom()
        r.click(p.locator('#govTools button[data-l="hot"]'), ms=350, after=0.2)
        r.click(p.locator('#govTools button[data-l="ado"]'), ms=350, after=0.3)
        r.sub('<r>紅＝結紮</r>・<y>黃＝人力</y>・<g>綠＝送養</g>，圖層可開關：只看哪一所最缺人')
        r.wait(3.2)
        r.click(p.locator('#govTools button[data-l="hot"]'), ms=350, after=0.1)
        r.click(p.locator('#govTools button[data-l="ado"]'), ms=350, after=0.2)
        r.sub('AI 給 <y>3 個建議</y>，點一下地圖飛到位置；只有彙整數字，<g>無個資</g>')
        r.click(p.locator('#govActs .act').first, after=3.6)
        segs.append(r.stop())
        p.close()

        steps = ('<div class="big in d1" style="font-size:46px">三階段落地，從<em>開放資料</em>與<em>單一收容所</em>開始</div>'
                 '<div class="steps">'
                 '<div class="step in d2"><span class="tag" style="background:#c8443b">STEP 1｜原型可操作</span><h3>對接農業部開放資料</h3><p>只讀農業部 API，不改政府系統；地端 AI、手機網頁免安裝。</p></div>'
                 '<div class="step in d3"><span class="tag" style="background:#e0a02a">STEP 2｜單所試點</span><h3>單所試辦 → 擴大縣市</h3><p>先在一間收容所驗證平日派工與 1 分鐘建檔，再推到全縣市。</p></div>'
                 '<div class="step in d4"><span class="tag" style="background:#2f7d74">STEP 3｜擴展生態系</span><h3>跨所共用・收容 × 認養</h3><p>收容紀錄可帶到認養平台，結合品牌合作（飼料捐贈、通路曝光）。</p></div>'
                 '</div><div class="foot in d5">原型已可完整操作・<y>AI 建議、人來確認</y></div>')
        segs.append(card(ctx, steps, 9.5))
        end = ('<div class="big in d1" style="font-size:96px;color:#c8443b">收容助手</div>'
               '<div class="in d1" style="font-size:34px;font-weight:900;color:#2a2220;letter-spacing:.06em">AI 志工派工與快速建檔平台</div>'
               '<div class="q in d2" style="color:#2a2220;font-size:34px;font-weight:900">讓每一份照護，都用在最需要的地方。</div>'
               '<div class="in d3" style="width:70px;height:5px;border-radius:9px;background:linear-gradient(90deg,#e0a02a,#c8443b,#2f7d74)"></div>'
               '<div class="foot in d4" style="margin-top:6px">提案團隊 ｜ <y>Petter 佩特寵物</y></div>')
        segs.append(card(ctx, end, 6.5))

        w = Writer(OUT, br)
        for s in segs:
            w.add(s)
        d = w.close()
        br.close()
    print(f'done {OUT} {d:.1f}s')


if __name__ == '__main__':
    main()
