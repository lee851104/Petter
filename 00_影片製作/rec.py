"""Demo 影片錄製與合成工具（兩案共用）。

錄製：用 Playwright 開 Chromium，CDP 螢幕串流（Page.startScreencast）擷取畫面，
      同時記下字幕、角標、放大鏡頭等事件的時間點。
合成：用 OpenCV 依事件把每一格畫面做放大裁切、疊上字幕與角標，再交給 ffmpeg 編成 H.264 mp4。

需要：pip install playwright opencv-python-headless imageio-ffmpeg numpy
      python -m playwright install chromium
"""
import base64
import hashlib
import math
import os
import subprocess
import time

import cv2
import imageio_ffmpeg
import numpy as np

W, H, FPS = 1920, 1080, 30
VIEW_W, VIEW_H, DSF = 1600, 900, 1.2  # 1600×900 CSS px × 1.2 = 1920×1080 畫面

CURSOR_JS = r"""
(() => {
  if (window.__cur) return;
  const mk = () => {
    if (document.getElementById('__cur')) return;
    const c = document.createElement('div');
    c.id = '__cur';
    c.innerHTML = '<svg width="26" height="34" viewBox="0 0 26 34"><path d="M2 2 L2 28 L9 21 L14 32 L18 30 L13 19 L23 19 Z" fill="#fff" stroke="#111" stroke-width="2" stroke-linejoin="round"/></svg>';
    c.style.cssText = 'position:fixed;left:-60px;top:-60px;z-index:2147483647;pointer-events:none;transition:left .55s cubic-bezier(.4,0,.2,1),top .55s cubic-bezier(.4,0,.2,1);filter:drop-shadow(0 2px 3px rgba(0,0,0,.35))';
    const r = document.createElement('div');
    r.id = '__ripple';
    r.style.cssText = 'position:fixed;width:44px;height:44px;margin:-22px 0 0 -22px;border-radius:50%;border:3px solid rgba(232,96,47,.85);z-index:2147483646;pointer-events:none;opacity:0;transform:scale(.3)';
    document.documentElement.appendChild(r);
    document.documentElement.appendChild(c);
  };
  window.__cur = {
    move(x, y, ms) { mk(); const c = document.getElementById('__cur'); c.style.transitionDuration = (ms || 550) + 'ms'; c.style.left = x + 'px'; c.style.top = y + 'px'; },
    ripple(x, y) { mk(); const r = document.getElementById('__ripple'); r.style.left = x + 'px'; r.style.top = y + 'px';
      r.animate([{opacity: 1, transform: 'scale(.3)'}, {opacity: 0, transform: 'scale(1.4)'}], {duration: 450, easing: 'ease-out'}); },
  };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', mk); else mk();
})();
"""


class Recorder:
    """錄一段：start() → 操作頁面＋sub()/badge()/zoom() → stop()，回傳 Segment。"""

    def __init__(self, page, cursor=True):
        self.page = page
        self.show_cursor = cursor
        self.cdp = page.context.new_cdp_session(page)
        self.frames = []  # (秒, jpeg bytes)
        self.events = []  # (秒, 種類, 內容)
        self.t0 = None
        self.cur = (VIEW_W * 0.6, VIEW_H * 0.7)
        self.cdp.on('Page.screencastFrame', self._on_frame)

    # ---------- 擷取 ----------
    def _on_frame(self, ev):
        try:
            self.cdp.send('Page.screencastFrameAck', {'sessionId': ev['sessionId']})
        except Exception:
            pass
        if self.t0 is not None:
            self.frames.append((time.monotonic() - self.t0, base64.b64decode(ev['data'])))

    def start(self):
        if self.show_cursor:
            self.page.add_init_script(CURSOR_JS)
            self.page.evaluate(CURSOR_JS)
            self.page.evaluate(f"__cur.move({self.cur[0]},{self.cur[1]},1)")
        self.t0 = time.monotonic()
        self.cdp.send('Page.startScreencast', {'format': 'jpeg', 'quality': 92, 'maxWidth': W, 'maxHeight': H, 'everyNthFrame': 1})
        self.wait(0.3)

    def stop(self):
        dur = self.now()
        self.cdp.send('Page.stopScreencast')
        self.page.wait_for_timeout(200)
        seg = Segment(self.frames, self.events, dur)
        self.t0 = None
        return seg

    def now(self):
        return time.monotonic() - self.t0

    def wait(self, sec):
        self.page.wait_for_timeout(int(sec * 1000))

    def ensure_cursor(self):
        self.page.evaluate(CURSOR_JS)
        self.page.evaluate(f"__cur.move({self.cur[0]},{self.cur[1]},1)")

    # ---------- 事件 ----------
    def sub(self, html):
        """底部大字幕；None 清掉。標記：<y>黃</y> <g>青</g> <o>橘</o> <r>紅</r>"""
        self.events.append((self.now(), 'sub', html))

    def badge(self, html):
        self.events.append((self.now(), 'badge', html))

    def zoom_to(self, box, pad=40, maxz=1.9, minz=1.0):
        """box = {'x','y','width','height'}（CSS px，相對視窗）。放大到框住這一塊。"""
        x, y, w, h = box['x'] - pad, box['y'] - pad, box['width'] + 2 * pad, box['height'] + 2 * pad
        z = max(minz, min(maxz, VIEW_W / w, VIEW_H / h))
        cx, cy = (x + w / 2) * DSF, (y + h / 2) * DSF + 70 / z  # 稍微往上放，避開底部字幕
        self.events.append((self.now(), 'zoom', (cx, cy, z)))

    def zoom_el(self, loc, center=True, **kw):
        if center:  # 先把元素捲到畫面中間，放大時才不會被底部字幕擋住
            loc.evaluate("e => e.scrollIntoView({block: 'center', behavior: 'smooth'})")
            self.wait(0.6)
        else:
            loc.scroll_into_view_if_needed()
        self.zoom_to(loc.bounding_box(), **kw)

    def unzoom(self):
        self.events.append((self.now(), 'zoom', (W / 2, H / 2, 1.0)))

    # ---------- 游標與點擊 ----------
    def move(self, x, y, ms=550):
        self.page.evaluate(f"__cur.move({x},{y},{ms})")
        self.cur = (x, y)
        self.page.wait_for_timeout(ms + 60)

    def move_to(self, loc, ms=550):
        loc.scroll_into_view_if_needed()
        b = loc.bounding_box()
        self.move(b['x'] + b['width'] / 2, b['y'] + b['height'] / 2, ms)
        return b

    def click(self, loc, ms=550, after=0.5):
        self.move_to(loc, ms)
        x, y = self.cur
        self.page.evaluate(f"__cur.ripple({x},{y})")
        loc.click()
        self.wait(after)

    def click_xy(self, x, y, ms=550, after=0.5):
        self.move(x, y, ms)
        self.page.evaluate(f"__cur.ripple({x},{y})")
        self.page.mouse.click(x, y)
        self.wait(after)

    def type(self, loc, text, delay=110, after=0.4):
        self.click(loc, after=0.2)
        loc.fill('')
        loc.press_sequentially(text, delay=delay)
        self.wait(after)


class Segment:
    def __init__(self, frames, events, dur, still=None):
        self.frames, self.events, self.dur = frames, events, dur
        self._cache = {}

    def trim(self, start=0.0, end=None):
        end = self.dur if end is None else end
        fr = [(t - start, b) for t, b in self.frames if t >= start - 5]
        # 保留 start 之前最後一格，當作開頭畫面
        before = [x for x in fr if x[0] <= 0]
        after = [x for x in fr if 0 < x[0] <= end - start]
        fr = ([(0.0, before[-1][1])] if before else []) + after
        ev = [(max(0.0, t - start), k, v) for t, k, v in self.events if t <= end]
        return Segment(fr, ev, end - start)


# ---------- 字幕與角標圖片 ----------
_PILL_CACHE = {}


def render_overlays(browser, texts, kind):
    """把字幕／角標 HTML 用 Chromium 畫成透明 PNG（RGBA numpy）。"""
    need = [t for t in texts if t and (kind, t) not in _PILL_CACHE]
    if not need:
        return
    pg = browser.new_page(viewport={'width': W, 'height': 400}, device_scale_factor=1)
    css = """
    body{margin:0;background:transparent;font-family:'Noto Sans TC','Microsoft JhengHei',sans-serif}
    .sub{display:inline-block;background:rgba(36,28,26,.93);color:#fff;font-weight:900;font-size:34px;letter-spacing:.02em;
         padding:16px 42px;border-radius:999px;box-shadow:0 8px 28px rgba(0,0,0,.28);white-space:nowrap}
    .badge{display:inline-flex;align-items:center;gap:12px;background:rgba(36,28,26,.95);color:#fff;font-weight:800;font-size:22px;
         padding:12px 24px;border-radius:999px;box-shadow:0 6px 18px rgba(0,0,0,.25);white-space:nowrap}
    .badge .dot{width:12px;height:12px;border-radius:50%;background:#3ddc97;box-shadow:0 0 10px #3ddc97}
    .badge .sep{color:#ffc857}
    y{color:#ffc857}g{color:#5fe3c9}o{color:#ff9a5c}r{color:#ff7b6e}
    """
    for t in need:
        cls = 'sub' if kind == 'sub' else 'badge'
        inner = t if kind == 'sub' else f'<span class="dot"></span>{t}'
        pg.set_content(f'<html><head><link href="https://fonts.googleapis.com/css2?family=Noto+Sans+TC:wght@700;900&display=swap" rel="stylesheet"><style>{css}</style></head><body><div id="x" class="{cls}">{inner}</div></body></html>')
        pg.wait_for_load_state('networkidle')
        pg.evaluate('document.fonts.ready')
        png = pg.locator('#x').screenshot(omit_background=True)
        img = cv2.imdecode(np.frombuffer(png, np.uint8), cv2.IMREAD_UNCHANGED)
        _PILL_CACHE[(kind, t)] = img
    pg.close()


def _blend(dst, src, x, y, alpha=1.0):
    h, w = src.shape[:2]
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(dst.shape[1], x + w), min(dst.shape[0], y + h)
    if x1 <= x0 or y1 <= y0:
        return
    s = src[y0 - y:y1 - y, x0 - x:x1 - x]
    a = (s[..., 3:4].astype(np.float32) / 255.0) * alpha
    roi = dst[y0:y1, x0:x1].astype(np.float32)
    dst[y0:y1, x0:x1] = (roi * (1 - a) + s[..., :3].astype(np.float32) * a).astype(np.uint8)


def _ease(p):
    p = min(1.0, max(0.0, p))
    return p * p * (3 - 2 * p)


def _state_at(events, kind, t):
    cur, since = None, 0.0
    prev = None
    for et, k, v in events:
        if k != kind:
            continue
        if et <= t:
            prev, cur, since = cur, v, et
        else:
            break
    return prev, cur, since


class Writer:
    """把多個 Segment 依序合成一支 mp4。"""

    def __init__(self, path, browser):
        self.path, self.browser = path, browser
        exe = imageio_ffmpeg.get_ffmpeg_exe()
        self.proc = subprocess.Popen([exe, '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                                      '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', path],
                                     stdin=subprocess.PIPE)
        self.last = None
        self.total = 0

    def add(self, seg, fade_in=0.35):
        texts = {v for _, k, v in seg.events if k in ('sub',)}
        badges = {v for _, k, v in seg.events if k == 'badge'}
        render_overlays(self.browser, texts, 'sub')
        render_overlays(self.browser, badges, 'badge')
        frames = seg.frames or []
        idx, img, dec_key = 0, None, None
        n = int(round(seg.dur * FPS))
        zoom = (W / 2, H / 2, 1.0)
        zfrom, zto, zt0 = zoom, zoom, -9
        for i in range(n):
            t = i / FPS
            while idx + 1 < len(frames) and frames[idx + 1][0] <= t:
                idx += 1
            if frames and dec_key != idx:
                img = cv2.imdecode(np.frombuffer(frames[idx][1], np.uint8), cv2.IMREAD_COLOR)
                if img.shape[1] != W or img.shape[0] != H:
                    img = cv2.resize(img, (W, H), interpolation=cv2.INTER_CUBIC)
                dec_key = idx
            base = img if img is not None else np.full((H, W, 3), 245, np.uint8)
            # 放大鏡頭
            _, zv, zs = _state_at(seg.events, 'zoom', t)
            if zv is not None and zv != zto:
                zfrom = self._cur_zoom(zfrom, zto, zt0, t)
                zto, zt0 = zv, zs
            cx, cy, z = self._cur_zoom(zfrom, zto, zt0, t)
            if z > 1.001:
                cw, ch = W / z, H / z
                x0 = min(max(0, cx - cw / 2), W - cw)
                y0 = min(max(0, cy - ch / 2), H - ch)
                M = np.float32([[z, 0, -x0 * z], [0, z, -y0 * z]])
                out = cv2.warpAffine(base, M, (W, H), flags=cv2.INTER_CUBIC)
            else:
                out = base.copy()
            # 角標
            _, bv, bs = _state_at(seg.events, 'badge', t)
            if bv:
                bimg = _PILL_CACHE[('badge', bv)]
                _blend(out, bimg, W - bimg.shape[1] - 30, 24, _ease((t - bs) / 0.3))
            # 字幕
            _, sv, ss = _state_at(seg.events, 'sub', t)
            if sv:
                simg = _PILL_CACHE[('sub', sv)]
                a = _ease((t - ss) / 0.25)
                _blend(out, simg, (W - simg.shape[1]) // 2, H - simg.shape[0] - 46 + int((1 - a) * 12), a)
            # 段落之間淡入
            if self.last is not None and t < fade_in:
                p = _ease(t / fade_in)
                out = cv2.addWeighted(self.last, 1 - p, out, p, 0)
            self.proc.stdin.write(out.tobytes())
            self.total += 1
            if i == n - 1:
                self.last = out

    @staticmethod
    def _cur_zoom(zfrom, zto, zt0, t, dur=0.8):
        p = _ease((t - zt0) / dur)
        return tuple(a + (b - a) * p for a, b in zip(zfrom, zto))

    def close(self):
        self.proc.stdin.close()
        self.proc.wait()
        return self.total / FPS


def card_page(html_body, accent='#c8443b', bg='#fbf6ef'):
    """全螢幕大字過場卡（米白底＋柔和光暈），回傳完整 HTML。"""
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+TC:wght@500;700;900&display=swap" rel="stylesheet">
<style>
html,body{{margin:0;height:100%;background:{bg};font-family:'Noto Sans TC','Microsoft JhengHei',sans-serif;color:#2a2220;overflow:hidden}}
body:before{{content:'';position:fixed;right:-160px;top:-200px;width:620px;height:620px;border-radius:50%;background:radial-gradient(circle,rgba(232,140,120,.30),rgba(232,140,120,0) 70%)}}
body:after{{content:'';position:fixed;left:-200px;bottom:-240px;width:620px;height:620px;border-radius:50%;background:radial-gradient(circle,rgba(110,190,170,.22),rgba(110,190,170,0) 70%)}}
.wrap{{position:relative;z-index:1;height:100%;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;gap:22px;padding:0 80px}}
.pill{{display:inline-block;border:2px solid {accent}33;background:{accent}14;color:{accent};font-weight:900;font-size:22px;padding:8px 22px;border-radius:999px}}
.q{{font-size:30px;font-weight:700;color:#5d5149}}
.arrow{{color:#e0a02a;font-size:26px;line-height:1}}
.big{{font-size:52px;font-weight:900;line-height:1.3}}
.big em{{font-style:normal;color:{accent}}}
.in{{opacity:0;transform:translateY(16px);animation:in .7s cubic-bezier(.2,.7,.2,1) forwards}}
.d1{{animation-delay:.15s}}.d2{{animation-delay:.45s}}.d3{{animation-delay:.75s}}.d4{{animation-delay:1.05s}}.d5{{animation-delay:1.35s}}
@keyframes in{{to{{opacity:1;transform:none}}}}
.steps{{display:grid;grid-template-columns:repeat(3,1fr);gap:28px;max-width:1300px;width:100%;margin-top:14px}}
.step{{background:#fff;border-radius:24px;padding:30px 30px 34px;text-align:left;box-shadow:0 10px 30px rgba(80,50,30,.08)}}
.step .tag{{display:inline-block;font-size:17px;font-weight:900;color:#fff;border-radius:8px;padding:4px 12px}}
.step h3{{font-size:30px;margin:16px 0 10px;font-weight:900}}
.step p{{font-size:20px;line-height:1.6;margin:0;color:#5d5149}}
.foot{{display:inline-block;background:#2a2220;color:#fff;font-weight:800;font-size:22px;padding:12px 30px;border-radius:999px;margin-top:22px}}
.foot y{{color:#ffc857}}
</style></head><body><div class="wrap">{html_body}</div></body></html>"""
