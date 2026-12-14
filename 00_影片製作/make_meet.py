"""相遇 Demo 影片：依 02_相遇案/Demo影片/★最新版_相遇｜Demo影片腳本.md 錄製。

先啟動送養後判讀 AI 服務（需要 OPENAI_API_KEY）：
    python -m uvicorn --app-dir 02_相遇案/AI服務 server:app --port 8001
再執行：
    python 00_影片製作/make_meet.py [輸出.mp4]
"""
import pathlib
import sys

from playwright.sync_api import sync_playwright

from rec import DSF, VIEW_H, VIEW_W, Recorder, Writer, card_page

ROOT = pathlib.Path(__file__).resolve().parents[1]
CASE = ROOT / '02_相遇案'
DEMO = (CASE / 'Demo網頁' / '相遇案_demo.html').as_uri()
OPEN = (CASE / '提案簡報' / '開場頁' / '開場_相遇_退養率與雙向相遇.html').as_uri()
DECK = (CASE / '提案簡報' / '★最新版_相遇｜相遇案提案簡報.html').as_uri()
OUT = sys.argv[1] if len(sys.argv) > 1 else str(CASE / 'Demo影片' / '_render_相遇.mp4')
TMP = pathlib.Path(__file__).with_name('_tmp')
TMP.mkdir(exist_ok=True)
ACC = '#E8602F'

B1 = '重點 ① 認養前準備評估 <span class="sep">｜</span> AI 算分試算・人做終養承諾'
B2 = '重點 ② AI 雙向特徵配對 <span class="sep">｜</span> 依合拍度排順位・收容所面談決定'
B3 = '重點 ③ 送養後 24 個月守護 <span class="sep">｜</span> 大型語言模型判讀・收容所介入'
B4 = '隨時問 <span class="sep">｜</span> 政府與獸醫公開來源・急症紅線'


def card(ctx, body, sec):
    p = ctx.new_page()
    f = TMP / f'mcard_{abs(hash(body))}.html'
    f.write_text(card_page(body, accent=ACC), encoding='utf-8')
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
    return (f'<div class="in d1"><span class="pill">認養現場斷點 {n}｜{name}</span></div>'
            f'<div class="q in d2">{q}</div><div class="arrow in d3">▼</div><div class="big in d4">{a}</div>')


def act(p, a, v=None, k=None):
    sel = f'[data-act="{a}"]' + (f'[data-k="{k}"]' if k else '') + (f'[data-v="{v}"]' if v is not None else '')
    return p.locator(sel).first


def main():
    segs = []
    with sync_playwright() as pw:
        br = pw.chromium.launch()
        ctx = br.new_context(viewport={'width': VIEW_W, 'height': VIEW_H}, device_scale_factor=DSF, locale='zh-TW')

        # 開場 3.8% → 10%
        p = ctx.new_page()
        p.goto(OPEN)
        p.wait_for_load_state('networkidle')
        r = Recorder(p, cursor=False)
        r.start()
        r.wait(13.5)
        segs.append(r.stop())
        p.close()

        segs.append(card(ctx, gap_card('①', '認養前', '沒評估、沒算開銷，一時衝動就帶回家？', '<em>認養人分數＋終身成本試算</em>，準備好再出發'), 3.2))

        # 重點 ① 準備評估
        p = ctx.new_page()
        p.goto(DEMO)
        p.wait_for_load_state('networkidle')
        p.locator('button:has-text("從第 1 步開始")').click()
        p.wait_for_timeout(600)
        r = Recorder(p)
        r.start()
        r.badge(B1)
        score = p.locator('.card:has(h3:has-text("認養人分數"))').first
        r.zoom_el(score, pad=30, maxz=1.7)
        r.sub('分數不是門檻，是<y>看得見的補強路徑</y>（分數低不會被拒絕）')
        r.wait(2.8)
        r.sub('補健檢、當志工、做測驗，<y>分數從 10 升到 85</y>，也會算進合拍度')
        for k in ('health', 'vol', 'ins'):
            r.click(act(p, 'bonus', k), ms=420, after=0.35)
        r.click(act(p, 'bonus', 'quiz'), ms=420, after=0.5)
        r.unzoom()
        for k, v in ((0, 0), (1, 1), (2, 1)):
            r.click(p.locator(f'[data-act="quiz"][data-k="{k}"][data-v="{v}"]'), ms=380, after=0.35)
        r.wait(0.8)
        r.click(p.locator('#mbox [data-act="close"]').first, after=0.6)
        r.zoom_el(score, pad=30, maxz=1.7)
        r.wait(1.8)
        r.unzoom()
        r.sub('必做 1：<y>終身成本試算</y>，確認真的養得起')
        r.click(act(p, 'cset', '貓', 'sp'), ms=420, after=0.2)
        r.click(act(p, 'cset', '成年', 'age'), ms=420, after=0.2)
        r.type(p.locator('#budget'), '5000', delay=90, after=0.2)
        r.click(act(p, 'calc'), after=0.6)
        r.zoom_el(p.locator('#m-cost'), pad=20, maxz=1.7)
        r.wait(2.8)
        r.unzoom()
        r.sub('必做 2：簽 4 項<y>終養承諾</y>，解鎖申請')
        if not p.locator('#m-commit.open').count():
            r.click(p.locator('[data-act="open"][data-v="commit"]').first, after=0.5)
        for i in range(4):
            r.click(p.locator('[data-act="commit"]').nth(i), ms=330, after=0.15)
        nm = p.locator('#sign')
        r.type(nm, '王小美', delay=150, after=0.2)
        r.click(act(p, 'sign'), after=0.8)
        r.click(p.locator('[data-act="tab"][data-v="find"]:has-text("下一步")').first, after=0.3)
        segs.append(r.stop())

        segs.append(card(ctx, gap_card('②', '認養時', '只看照片、先搶先贏，帶回家才發現不合？', '<em>AI 特徵關聯雙向配對</em>，人選牠、牠也選人'), 3.2))

        # 重點 ② 找到牠＋申請
        r = Recorder(p)
        r.start()
        r.badge(B2)
        r.click(p.locator('[data-k="trait"][data-v="親人"]'), ms=450, after=0.4)
        r.click(p.locator('[data-k="kids"][data-v="有"]'), ms=450, after=0.6)
        r.zoom_el(p.locator('#p-find .push'), pad=60, maxz=1.6)
        r.sub('雙向推播：<y>奶茶和小美 94% 合拍</y>，收容所也知道小美是第 3 適合的人')
        r.wait(3.6)
        r.unzoom()
        r.sub('<g>真實收容犬貓照片</g>，條件一點，推薦立刻重排')
        r.wait(2.4)
        r.click(p.locator('#p-find [data-act="view"]').first, after=0.8)
        r.zoom_el(p.locator('#mbox .pm-l'), pad=20, maxz=1.6)
        r.sub('<g>綠線加分</g>、<r>紅線誠實提醒</r>新手要補強；<y>第一版用專家規則</y>')
        r.wait(4.2)
        r.zoom_el(p.locator('#mbox .pm-r'), pad=20, maxz=1.7)
        r.sub('收容所同步收到名單：小美排第 3；<y>試辦累積留養結果後 AI 再學權重</y>')
        r.wait(4.2)
        r.unzoom()
        r.click(p.locator('#mbox [data-act="close"]').first, after=0.5)
        r.click(act(p, 'whyOut'), after=0.6)
        r.zoom_el(p.locator('#mbox'), pad=20, maxz=1.7)
        r.sub('替毛孩把關：<y>怕吵的三三，不推給有幼童的家</y>')
        r.wait(3.0)
        r.unzoom()
        r.click(p.locator('#mbox [data-act="close"]').first, after=0.4)
        r.sub('一句話或一張照片，<y>也能找到相似的毛孩</y>')
        r.type(p.locator('#q'), '親人的白色小貓', delay=110, after=0.1)
        r.click(act(p, 'search'), after=1.2)
        r.click(act(p, 'photo'), after=0.5)
        r.click(act(p, 'imgSample', '橘'), after=1.4)
        r.click(act(p, 'clearCond'), after=0.6)
        r.click(p.locator('#p-find [data-act="apply"]').first, after=0.6)
        r.zoom_el(p.locator('#mbox'), pad=20, maxz=1.6)
        r.sub('7 天申請期滿，<y>依合拍度＋必做完成度排順位</y>，不是先搶先贏')
        r.wait(3.4)
        r.unzoom()
        r.click(p.locator('#mbox button:has-text("確定申請")'), after=0.8)
        r.click(p.locator('[data-act="adv"]').first, after=0.8)
        r.zoom_el(p.locator('#p-apply .app').first, pad=30, maxz=1.7)
        r.sub('奶茶的申請人裡，<y>小美合拍度排第 3 順位</y>')
        r.wait(2.6)
        r.sub('前面兩位放棄，<y>輪到小美面談</y>，最後由收容所決定')
        for _ in range(4):
            b = p.locator('[data-act="adv"]').first
            if not b.count():
                break
            r.click(b, ms=450, after=1.0)
        r.wait(1.0)
        r.unzoom()
        segs.append(r.stop())

        segs.append(card(ctx, gap_card('③', '認養後', '送出後就斷線，遇到搬家、行為問題不知找誰？', '<em>1 分鐘回報＋AI 判讀風險</em>，在放棄前先接住'), 3.2))

        # 重點 ③ 回家後＋知識庫
        r = Recorder(p)
        p.locator('[data-act="tab"][data-v="home"]').first.click()
        p.wait_for_timeout(600)
        r.start()
        r.badge(B3)
        r.sub('每次 <y>1 分鐘回報</y>近況，可換企業贊助飼料')
        r.click(p.locator('[data-act="dset"][data-k="behav"][data-v="經常"]'), after=0.4)
        r.click(act(p, 'ex', '最近要搬家，房東好像不能養'), after=0.6)
        r.click(act(p, 'report'), after=0.3)
        p.wait_for_function("!/AI 判讀中/.test(document.querySelector('#p-home').innerText)", timeout=40000)
        p.wait_for_timeout(500)
        judge = p.locator('#p-home .card:has-text("AI 判讀結果")').first
        r.zoom_el(judge, pad=20, maxz=1.6)
        r.sub('<g>大型語言模型</g>讀懂「要搬家、房東不能養」，<y>列為高風險並通知收容所</y>')
        r.wait(5.0)
        r.unzoom()
        r.sub('棄養前先接住：<y>媒合臨時寄養</y>，或動用<y>寵物儲蓄險預備金</y>')
        r.click(act(p, 'helpme', 'l'), after=1.4)
        r.click(act(p, 'helpme', 'm'), after=1.6)
        r.badge(B4)
        r.click(p.locator('[data-act="kbToggle"]').first, after=0.6)
        r.sub('飼養問題隨時問，<g>附政府與獸醫公開來源</g>')
        r.click(p.locator('[data-act="ask"]:has-text("牛奶")').first, after=1.8)
        r.click(p.locator('[data-act="ask"]:has-text("巧克力")').first, after=1.0)
        r.zoom_el(p.locator('#kbPanel'), pad=10, maxz=1.6, center=False)
        r.sub('疑似急症不給偏方，<r>直接要求立即送醫</r>')
        r.wait(3.6)
        r.unzoom()
        segs.append(r.stop())
        p.close()

        steps = ('<div class="big in d1" style="font-size:46px">三階段落地，讓<em>合拍度越用越準</em></div>'
                 '<div class="steps">'
                 '<div class="step in d2"><span class="tag" style="background:#E8602F">階段一｜原型可操作</span><h3>接上語言模型與開放資料</h3><p>語言模型判讀、RAG 知識庫、農業部認領養 API（只讀）。</p></div>'
                 '<div class="step in d3"><span class="tag" style="background:#e0a02a">階段二｜收容所試辦</span><h3>1–2 間收容所試辦</h3><p>驗證送養後追蹤與風險預警，累積留養與退養的真實結果。</p></div>'
                 '<div class="step in d4"><span class="tag" style="background:#2f7d74">階段三｜擴大縣市</span><h3>儲蓄險・獎勵・寵物登記</h3><p>洽談寵物儲蓄險、回報獎勵，串接寵物登記。</p></div>'
                 '</div><div class="foot in d5">用的人越多 → 留養結果越多 → <y>合拍度越準、退養越少</y></div>')
        segs.append(card(ctx, steps, 10.5))

        # 結尾：簡報封底
        p = ctx.new_page()
        p.goto(DECK)
        p.wait_for_load_state('networkidle')
        p.keyboard.press('End')
        p.wait_for_timeout(400)
        p.mouse.move(VIEW_W / 2, VIEW_H / 2)
        r = Recorder(p, cursor=False)
        r.start()
        r.wait(8.0)
        segs.append(r.stop())
        p.close()

        w = Writer(OUT, br)
        for s in segs:
            w.add(s)
        d = w.close()
        br.close()
    print(f'done {OUT} {d:.1f}s')


if __name__ == '__main__':
    main()
