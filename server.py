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
  <title>Thông báo SOS • 3D Console</title>
  <style>
    :root {
      --bg: #f7faff;
      --surface: #ffffff;
      --blue-pill: #7ec0ff;
      --blue-box: #74bcff;
      --blue-decor: #99ccff;
      --blue-decor-soft: #deeefc;
      --sos-card: #ffb5b5;
      --sos-text: #8f1402;
      --ink: #132030;
      --muted: #51657a;
      --px: 0px;
      --py: 0px;
    }

    * { box-sizing: border-box; }

    body {
      margin: 0;
      min-height: 100vh;
      background:
        radial-gradient(circle at 12% 8%, rgba(126, 192, 255, 0.22), transparent 36%),
        radial-gradient(circle at 88% 18%, rgba(255, 181, 181, 0.22), transparent 34%),
        var(--bg);
      color: var(--ink);
      font-family: "Google Sans", "Segoe UI", Arial, sans-serif;
      position: relative;
      overflow-x: hidden;
    }

    /* Lưới kỹ sư mờ nền */
    .grid-bg {
      position: fixed;
      inset: 0;
      background-image:
        linear-gradient(to right, rgba(37, 150, 190, 0.06) 1px, transparent 1px),
        linear-gradient(to bottom, rgba(37, 150, 190, 0.06) 1px, transparent 1px);
      background-size: 32px 32px;
      mask-image: radial-gradient(circle at 45% 35%, #000 35%, transparent 85%);
      pointer-events: none;
      z-index: 0;
    }

    /* Lớp trang trí 3D parallax */
    .decor-lines {
      position: fixed;
      top: 32px;
      right: 0;
      width: 250px;
      pointer-events: none;
      z-index: 0;
      transform: translate3d(calc(var(--px) * -0.4), calc(var(--py) * -0.4), 0);
      transition: transform 0.2s ease-out;
    }
    .decor-lines span {
      display: block;
      height: 2.5px;
      background: linear-gradient(90deg, transparent, var(--blue-decor));
      margin-bottom: 10px;
      margin-left: auto;
      border-radius: 999px;
    }
    .decor-lines span:nth-child(1) { width: 64px; }
    .decor-lines span:nth-child(2) { width: 126px; }
    .decor-lines span:nth-child(3) { width: 196px; }

    .decor-arc-outer {
      position: fixed;
      right: -150px;
      bottom: -170px;
      width: 540px;
      height: 540px;
      border-radius: 50%;
      background: radial-gradient(circle at 30% 30%, #b8dcff, var(--blue-decor));
      box-shadow: inset 0 12px 32px rgba(255, 255, 255, 0.55);
      transform: translate3d(calc(var(--px) * -0.7), calc(var(--py) * -0.7), 0);
      transition: transform 0.25s ease-out;
      pointer-events: none;
      z-index: 0;
    }

    .decor-arc-inner {
      position: fixed;
      right: -115px;
      bottom: -135px;
      width: 350px;
      height: 350px;
      border-radius: 50%;
      background: radial-gradient(circle at 35% 35%, #ffffff, var(--blue-decor-soft));
      box-shadow: 0 18px 40px rgba(37, 150, 190, 0.16);
      transform: translate3d(calc(var(--px) * -1.2), calc(var(--py) * -1.2), 0);
      transition: transform 0.25s ease-out;
      pointer-events: none;
      z-index: 0;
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
      flex-wrap: wrap;
      gap: 14px;
      margin-bottom: 28px;
    }

    .title-group {
      display: flex;
      align-items: center;
      gap: 12px;
    }

    .title-pill {
      background: linear-gradient(145deg, #93cbff, var(--blue-pill));
      color: #0f172a;
      font-size: 1.4rem;
      font-weight: 700;
      padding: 10px 30px;
      border-radius: 18px;
      box-shadow:
        0 6px 0 #4f9ee8,
        0 14px 26px rgba(79, 158, 232, 0.28);
      transform: translateZ(0);
    }

    .status-chip {
      display: inline-flex;
      align-items: center;
      gap: 8px;
      padding: 8px 14px;
      border-radius: 999px;
      background: rgba(255, 255, 255, 0.85);
      border: 1px solid rgba(126, 192, 255, 0.6);
      font-size: 0.85rem;
      font-weight: 600;
      color: var(--muted);
      backdrop-filter: blur(8px);
    }

    .dot {
      width: 9px;
      height: 9px;
      border-radius: 50%;
      background: #16a34a;
      box-shadow: 0 0 0 4px rgba(22, 163, 74, 0.18);
    }

    .clear-btn {
      border: 1px solid rgba(19, 32, 48, 0.12);
      background: #ffffff;
      color: var(--ink);
      padding: 10px 16px;
      border-radius: 14px;
      cursor: pointer;
      font-size: 0.9rem;
      font-weight: 600;
      box-shadow: 0 4px 0 #dce6f0, 0 8px 18px rgba(15, 23, 42, 0.08);
      transition: transform 0.14s ease, box-shadow 0.14s ease;
    }
    .clear-btn:hover {
      transform: translateY(-2px);
      box-shadow: 0 6px 0 #dce6f0, 0 12px 22px rgba(15, 23, 42, 0.12);
    }
    .clear-btn:active {
      transform: translateY(3px);
      box-shadow: 0 1px 0 #dce6f0;
    }

    .list-wrap {
      display: grid;
      gap: 24px;
      perspective: 1200px;
    }

    .card-scene {
      perspective: 1200px;
      max-width: 720px;
      width: 100%;
    }

    .sos-card {
      --rx: 0deg;
      --ry: 0deg;
      --gx: 50%;
      --gy: 20%;
      position: relative;
      background: linear-gradient(155deg, #ffc6c6 0%, var(--sos-card) 58%, #f89f9f 100%);
      border-radius: 34px;
      padding: 24px 28px 26px 60px;
      border: 1px solid rgba(255, 255, 255, 0.75);
      box-shadow:
        0 10px 0 #d97a7a,
        0 24px 48px rgba(143, 20, 2, 0.18),
        inset 0 2px 0 rgba(255, 255, 255, 0.65);
      transform-style: preserve-3d;
      transform: rotateX(var(--rx)) rotateY(var(--ry));
      transition: transform 0.16s ease-out, box-shadow 0.2s ease-out;
      animation: cardEnter 0.42s cubic-bezier(0.2, 0.9, 0.3, 1) both;
      overflow: hidden;
    }

    /* Ánh sáng phản chiếu 3D theo chuột */
    .sos-card::before {
      content: "";
      position: absolute;
      inset: 0;
      background: radial-gradient(
        circle at var(--gx) var(--gy),
        rgba(255, 255, 255, 0.45),
        transparent 48%
      );
      pointer-events: none;
      z-index: 1;
    }

    .badge-num {
      position: absolute;
      top: 0;
      left: 0;
      width: 48px;
      height: 48px;
      background: linear-gradient(145deg, #98cfff, var(--blue-pill));
      color: #0f172a;
      font-weight: 800;
      font-size: 1.15rem;
      display: flex;
      align-items: center;
      justify-content: center;
      border-top-left-radius: 30px;
      border-bottom-right-radius: 20px;
      box-shadow: 3px 3px 10px rgba(37, 150, 190, 0.28);
      transform: translateZ(26px);
      z-index: 2;
    }

    .sos-head {
      position: relative;
      z-index: 2;
      display: flex;
      align-items: baseline;
      flex-wrap: wrap;
      gap: 14px;
      margin-bottom: 14px;
      transform: translateZ(22px);
    }

    .sos-tag {
      color: var(--sos-text);
      font-weight: 900;
      font-size: 2.05rem;
      letter-spacing: 0.6px;
      line-height: 1;
      text-shadow: 0 2px 0 rgba(255, 255, 255, 0.55);
    }

    .sos-subtitle {
      font-size: 1.04rem;
      color: #1f1b1b;
      font-weight: 600;
    }

    .content-box {
      position: relative;
      z-index: 2;
      background: linear-gradient(160deg, #8cc9ff 0%, var(--blue-box) 100%);
      border-radius: 26px;
      padding: 18px 22px;
      color: #0f172a;
      min-height: 112px;
      white-space: pre-wrap;
      word-break: break-word;
      font-size: 1.05rem;
      line-height: 1.5;
      border: 1px solid rgba(255, 255, 255, 0.55);
      box-shadow:
        inset 0 3px 8px rgba(255, 255, 255, 0.45),
        0 8px 18px rgba(24, 96, 168, 0.18);
      transform: translateZ(34px);
    }

    .content-label {
      font-weight: 700;
      margin-bottom: 6px;
      color: #0b2545;
    }

    .meta {
      position: relative;
      z-index: 2;
      margin-top: 12px;
      font-size: 0.85rem;
      font-weight: 600;
      color: #4a1c18;
      transform: translateZ(16px);
    }

    .empty {
      background: rgba(255, 255, 255, 0.78);
      border: 1px dashed rgba(79, 158, 232, 0.5);
      border-radius: 24px;
      padding: 26px;
      color: var(--muted);
      font-size: 1rem;
      max-width: 720px;
    }

    @keyframes cardEnter {
      from {
        opacity: 0;
        transform: translate3d(0, 26px, -90px) rotateX(8deg);
      }
      to {
        opacity: 1;
        transform: translate3d(0, 0, 0) rotateX(0deg);
      }
    }

    @media (prefers-reduced-motion: reduce) {
      .sos-card, .decor-lines, .decor-arc-outer, .decor-arc-inner {
        transition: none !important;
        animation: none !important;
      }
    }
  </style>
</head>
<body>
  <div class="grid-bg"></div>
  <div class="decor-lines">
    <span></span><span></span><span></span>
  </div>
  <div class="decor-arc-outer"></div>
  <div class="decor-arc-inner"></div>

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

    function bindTiltEvents() {
      document.querySelectorAll('.card-scene').forEach(scene => {
        const card = scene.querySelector('.sos-card');
        if (!card || card.dataset.bound) return;
        card.dataset.bound = '1';

        scene.addEventListener('mousemove', (e) => {
          const rect = scene.getBoundingClientRect();
          const x = (e.clientX - rect.left) / rect.width;
          const y = (e.clientY - rect.top) / rect.height;
          const ry = (x - 0.5) * 14;
          const rx = (0.5 - y) * 12;
          card.style.setProperty('--rx', `${rx.toFixed(2)}deg`);
          card.style.setProperty('--ry', `${ry.toFixed(2)}deg`);
          card.style.setProperty('--gx', `${(x * 100).toFixed(1)}%`);
          card.style.setProperty('--gy', `${(y * 100).toFixed(1)}%`);
        });

        scene.addEventListener('mouseleave', () => {
          card.style.setProperty('--rx', '0deg');
          card.style.setProperty('--ry', '0deg');
          card.style.setProperty('--gx', '50%');
          card.style.setProperty('--gy', '20%');
        });
      });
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
        list.innerHTML = '<div class="empty">Chưa có cảnh báo SOS nào. Bấm SOS từ app Python để đẩy dữ liệu lên.</div>';
        return;
      }

      list.innerHTML = data.map(a => `
        <div class="card-scene">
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
        </div>
      `).join('');

      bindTiltEvents();
    }

    document.addEventListener('mousemove', (e) => {
      const nx = (e.clientX / window.innerWidth - 0.5) * 36;
      const ny = (e.clientY / window.innerHeight - 0.5) * 36;
      document.documentElement.style.setProperty('--px', `${nx.toFixed(1)}px`);
      document.documentElement.style.setProperty('--py', `${ny.toFixed(1)}px`);
    });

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
