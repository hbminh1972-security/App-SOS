import os
import re
from datetime import datetime, timezone
from flask import Flask, jsonify, render_template_string, request

app = Flask(__name__)

ALERTS = []
SAFE_FONT_RE = re.compile(r"^[A-Za-z0-9 _\-]+$")


def sanitize_font(value: object, fallback: str) -> str:
    name = str(value or "").strip()
    if not name or len(name) > 80 or not SAFE_FONT_RE.match(name):
        return fallback
    return name


HTML_TEMPLATE = """
<!doctype html>
<html lang="vi">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Thông báo SOS</title>
  <style>
    :root {
      --bg: #f7faff;
      --blue-pill: #7ec0ff;
      --blue-box: #74bcff;
      --blue-decor: #99ccff;
      --blue-decor-soft: #deeefc;
      --sos-card: #ffb5b5;
      --sos-text: #8f1402;
      --ink: #132030;
      --muted: #51657a;
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      min-height: 100vh;
      background: var(--bg);
      color: var(--ink);
      font-family: "Google Sans", "Segoe UI", Arial, sans-serif;
      position: relative;
      overflow-x: hidden;
    }
    .page {
      position: relative;
      z-index: 1;
      max-width: 960px;
      margin: 0 auto;
      padding: 28px 28px 110px;
    }
    .header-bar {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 14px;
      margin-bottom: 24px;
    }
    .title-group { display: flex; align-items: center; gap: 12px; }
    .title-pill {
      background: var(--blue-pill);
      color: #0f172a;
      font-size: 1.35rem;
      font-weight: 700;
      padding: 9px 26px;
      border-radius: 16px;
    }
    .status-chip {
      display: inline-flex;
      align-items: center;
      gap: 8px;
      padding: 7px 14px;
      border-radius: 999px;
      background: #ffffff;
      border: 1px solid var(--blue-decor-soft);
      font-size: 0.85rem;
      font-weight: 600;
      color: var(--muted);
    }
    .dot { width: 9px; height: 9px; border-radius: 50%; background: #16a34a; }
    .clear-btn {
      border: 1px solid #d5e5f5;
      background: #ffffff;
      color: var(--ink);
      padding: 9px 15px;
      border-radius: 12px;
      cursor: pointer;
      font-size: 0.9rem;
      font-weight: 600;
    }
    .list-wrap { display: grid; gap: 22px; }
    .sos-card {
      position: relative;
      max-width: 720px;
      width: 100%;
      background: var(--sos-card);
      border-radius: 30px;
      padding: 22px 26px 24px 56px;
      overflow: hidden;
    }
    .badge-num {
      position: absolute;
      top: 0;
      left: 0;
      width: 44px;
      height: 44px;
      background: var(--blue-pill);
      color: #0f172a;
      font-weight: 800;
      font-size: 1.1rem;
      display: flex;
      align-items: center;
      justify-content: center;
      border-bottom-right-radius: 18px;
    }
    .sos-head {
      display: flex;
      align-items: baseline;
      flex-wrap: wrap;
      gap: 12px;
      margin-bottom: 14px;
    }
    .sos-tag {
      color: var(--sos-text);
      font-weight: 900;
      font-size: 1.9rem;
      line-height: 1.05;
    }
    .sos-subtitle {
      font-size: 1rem;
      color: #2a1d1d;
      font-weight: 600;
    }
    .content-box {
      background: var(--blue-box);
      border-radius: 22px;
      padding: 16px 20px;
      color: #0f172a;
      min-height: 110px;
      white-space: pre-wrap;
      word-break: break-word;
      font-size: 1.05rem;
      line-height: 1.5;
    }
    .content-label { font-weight: 700; margin-bottom: 6px; color: #0b2545; }
    .meta { margin-top: 12px; font-size: 0.85rem; font-weight: 600; color: #4a1c18; }
    .empty {
      background: #ffffff;
      border: 1px dashed var(--blue-decor);
      border-radius: 22px;
      padding: 24px;
      color: var(--muted);
      max-width: 720px;
    }
  </style>
</head>
<body>
  <div class="page">
    <div class="header-bar">
      <div class="title-group">
        <div class="title-pill">Thông báo</div>
        <div class="status-chip"><span class="dot"></span><span id="count">0 cảnh báo</span></div>
      </div>
      <button class="clear-btn" onclick="clearAlerts()">Xóa danh sách</button>
    </div>
    <div id="list" class="list-wrap"></div>
  </div>
  <script>
    let lastSignature = '';
    function escapeHtml(text) {
      const div = document.createElement('div');
      div.textContent = text ?? '';
      return div.innerHTML;
    }
    function fontCss(name, fallback) {
      const safe = String(name || '').replace(/[^A-Za-z0-9 _-]/g, '').trim();
      return safe ? `"${safe}", ${fallback}` : fallback;
    }
    async function loadAlerts() {
      const res = await fetch('/api/alerts', { cache: 'no-store' });
      const data = await res.json();
      const signature = JSON.stringify(data);
      if (signature === lastSignature) return;
      lastSignature = signature;

      const list = document.getElementById('list');
      const count = document.getElementById('count');
      count.textContent = `${data.length} cảnh báo`;

      if (!data.length) {
        list.innerHTML = '<div class="empty">Chưa có cảnh báo SOS nào.</div>';
        return;
      }

      list.innerHTML = data.map(a => {
        const titleFont = fontCss(a.title_font, '"Montserrat", "Segoe UI", sans-serif');
        const bodyFont = fontCss(a.body_font, '"Google Sans", "Segoe UI", sans-serif');
        return `
          <div class="sos-card">
            <div class="badge-num">${escapeHtml(String(a.id))}</div>
            <div class="sos-head">
              <span class="sos-tag" style="font-family:${escapeHtml(titleFont)};">${escapeHtml(a.title || 'SOS')}</span>
              <span class="sos-subtitle" style="font-family:${escapeHtml(bodyFont)};">${escapeHtml(a.subtitle || 'Cảnh báo khẩn đến từ server hosting')}</span>
            </div>
            <div class="content-box" style="font-family:${escapeHtml(bodyFont)};">
              <div class="content-label">Nội dung:</div>
              <div>${escapeHtml(a.content)}</div>
            </div>
            <div class="meta">Nguồn: ${escapeHtml(a.sender)} • ${escapeHtml(a.time)}</div>
          </div>
        `;
      }).join('');
    }
    async function clearAlerts() {
      await fetch('/api/clear', { method: 'POST' });
      lastSignature = '';
      loadAlerts();
    }
    loadAlerts();
    setInterval(loadAlerts, 2000);
  </script>
</body>
</html>
"""


@app.get("/")
def index():
    return render_template_string(HTML_TEMPLATE)


@app.get("/api/alerts")
def get_alerts():
    return jsonify(list(reversed(ALERTS)))


@app.post("/api/sos")
def receive_sos():
    payload = request.get_json(silent=True) or {}
    content = str(payload.get("content", "")).strip() or "Không có nội dung chi tiết."
    title = str(payload.get("title", "SOS")).strip() or "SOS"
    subtitle = str(payload.get("subtitle", "Cảnh báo khẩn đến từ server hosting")).strip() or "Cảnh báo khẩn đến từ server hosting"
    alert = {
        "id": len(ALERTS) + 1,
        "sender": str(payload.get("sender", "python-desktop")).strip() or "python-desktop",
        "title": title,
        "subtitle": subtitle,
        "content": content,
        "title_font": sanitize_font(payload.get("title_font"), "Montserrat"),
        "body_font": sanitize_font(payload.get("body_font"), "Google Sans"),
        "time": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC"),
    }
    ALERTS.append(alert)
    return jsonify({"status": "ok", "alert": alert}), 201


@app.post("/api/clear")
def clear_alerts():
    ALERTS.clear()
    return jsonify({"status": "cleared"})


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
