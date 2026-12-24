import os
from datetime import datetime, timezone
from flask import Flask, jsonify, render_template_string, request

app = Flask(__name__)

ALERTS = []

HTML_TEMPLATE = """
<!doctype html>
<html lang="vi">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Thông báo SOS</title>
  <style>
    :root {
      --bg: #ffffff;
      --blue-pill: #7ec0ff;
      --blue-box: #74bcff;
      --blue-decor: #99ccff;
      --blue-decor-soft: #deeeft;
      --sos-card: #ffb5b5;
      --sos-text: #8f1402;
      --ink: #141414;
    }

    * { box-sizing: border-box; }

    body {
      margin: 0;
      min-height: 100vh;
      background: var(--bg);
      color: var(--ink);
      font-family: "Segoe UI", Arial, sans-serif;
      position: relative;
      overflow-x: hidden;
    }

    /* Các mảng trang trí góc phải dưới giống ảnh */
    .decor-lines {
      position: fixed;
      top: 34px;
      right: 0;
      width: 240px;
      pointer-events: none;
      z-index: 0;
    }
    .decor-lines span {
      display: block;
      height: 2px;
      background: var(--blue-decor);
      margin-bottom: 10px;
      margin-left: auto;
      border-radius: 999px;
    }
    .decor-lines span:nth-child(1) { width: 55px; }
    .decor-lines span:nth-child(2) { width: 110px; }
    .decor-lines span:nth-child(3) { width: 185px; }

    .decor-arc-outer {
      position: fixed;
      right: -140px;
      bottom: -160px;
      width: 520px;
      height: 520px;
      border-radius: 50%;
      background: var(--blue-decor);
      pointer-events: none;
      z-index: 0;
    }
    .decor-arc-inner {
      position: fixed;
      right: -110px;
      bottom: -130px;
      width: 340px;
      height: 340px;
      border-radius: 50%;
      background: var(--blue-decor-soft);
      pointer-events: none;
      z-index: 0;
    }

    .page {
      position: relative;
      z-index: 1;
      max-width: 920px;
      margin: 0 auto;
      padding: 26px 28px 90px;
    }

    .header-bar {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      margin-bottom: 24px;
    }

    .title-pill {
      background: var(--blue-pill);
      color: #111;
      font-size: 1.45rem;
      font-weight: 500;
      padding: 10px 34px;
      border-radius: 18px;
      box-shadow: 0 3px 0 rgba(0, 0, 0, 0.14);
    }

    .clear-btn {
      border: none;
      background: #f2f5f8;
      color: #334155;
      padding: 8px 14px;
      border-radius: 12px;
      cursor: pointer;
      font-size: 0.9rem;
    }
    .clear-btn:hover { background: #e2e8f0; }

    .sos-card {
      position: relative;
      background: var(--sos-card);
      border-radius: 34px;
      padding: 22px 26px 24px 56px;
      margin-bottom: 22px;
      max-width: 660px;
      box-shadow: 0 6px 18px rgba(255, 130, 130, 0.25);
    }

    .badge-num {
      position: absolute;
      top: 0;
      left: 0;
      width: 44px;
      height: 44px;
      background: var(--blue-pill);
      color: #111;
      font-weight: 600;
      font-size: 1.15rem;
      display: flex;
      align-items: center;
      justify-content: center;
      border-top-left-radius: 26px;
      border-bottom-right-radius: 18px;
    }

    .sos-head {
      display: flex;
      align-items: baseline;
      flex-wrap: wrap;
      gap: 14px;
      margin-bottom: 14px;
    }

    .sos-tag {
      color: var(--sos-text);
      font-weight: 800;
      font-size: 2rem;
      letter-spacing: 0.5px;
      line-height: 1;
    }

    .sos-subtitle {
      font-size: 1.05rem;
      color: #1d1d1d;
      font-weight: 500;
    }

    .content-box {
      background: var(--blue-box);
      border-radius: 28px;
      padding: 18px 22px;
      color: #111;
      min-height: 110px;
      white-space: pre-wrap;
      word-break: break-word;
      font-size: 1.05rem;
      line-height: 1.45;
    }

    .content-label {
      font-weight: 600;
      margin-bottom: 6px;
    }

    .meta {
      margin-top: 10px;
      font-size: 0.85rem;
      color: #3a1f1f;
    }

    .empty {
      color: #64748b;
      font-size: 1rem;
      padding: 16px 4px;
    }
  </style>
</head>
<body>
  <div class="decor-lines">
    <span></span><span></span><span></span>
  </div>
  <div class="decor-arc-outer"></div>
  <div class="decor-arc-inner"></div>

  <div class="page">
    <div class="header-bar">
      <div class="title-pill">Thông báo</div>
      <button class="clear-btn" onclick="clearAlerts()">Xóa danh sách</button>
    </div>
    <div id="list"></div>
  </div>

  <script>
    function escapeHtml(text) {
      const div = document.createElement('div');
      div.textContent = text ?? '';
      return div.innerHTML;
    }

    async function loadAlerts() {
      const res = await fetch('/api/alerts');
      const data = await res.json();
      const list = document.getElementById('list');

      if (!data.length) {
        list.innerHTML = '<div class="empty">Chưa có cảnh báo SOS nào.</div>';
        return;
      }

      list.innerHTML = data.map(a => `
        <div class="sos-card">
          <div class="badge-num">${escapeHtml(String(a.id))}</div>
          <div class="sos-head">
            <span class="sos-tag">SOS</span>
            <span class="sos-subtitle">Cảnh báo khẩn đến từ server hosting</span>
          </div>
          <div class="content-box">
            <div class="content-label">Nội dung:</div>
            <div>${escapeHtml(a.content)}</div>
          </div>
          <div class="meta">Nguồn: ${escapeHtml(a.sender)} • ${escapeHtml(a.time)}</div>
        </div>
      `).join('');
    }

    async function clearAlerts() {
      await fetch('/api/clear', { method: 'POST' });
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
    content = str(payload.get("content", "")).strip()
    if not content:
        content = "Không có nội dung chi tiết."

    alert = {
        "id": len(ALERTS) + 1,
        "sender": str(payload.get("sender", "python-desktop")).strip() or "python-desktop",
        "content": content,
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
