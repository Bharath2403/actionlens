"""Lightweight local HTTP server for the ActionLens interactive mobile simulator and pitch deck."""

from __future__ import annotations

from dataclasses import asdict
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import sys

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from prototype.actionlens_parser import (
    SensorSnapshot,
    evaluate_sensor_state,
    fuse_capture_to_action,
)

DECK_PATH = ROOT_DIR / "docs" / "pitch_deck.html"

INDEX_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>ActionLens — Live Interactive Simulator</title>
  <style>
    :root {
      --bg: #0b1020;
      --panel: #131a31;
      --border: rgba(148, 163, 184, 0.22);
      --accent: #6366f1;
      --cyan: #22d3ee;
      --text: #f8fafc;
      --muted: #94a3b8;
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      font-family: Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      background: var(--bg);
      color: var(--text);
      padding: 28px 20px;
    }
    .wrap { max-width: 1020px; margin: 0 auto; }
    header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 12px;
      margin-bottom: 24px;
    }
    h1 { margin: 0; font-size: 28px; }
    .sub { color: var(--muted); font-size: 14px; margin-top: 4px; }
    .nav-btn {
      color: var(--cyan);
      text-decoration: none;
      border: 1px solid var(--border);
      padding: 8px 14px;
      border-radius: 10px;
      font-size: 14px;
      font-weight: 600;
      background: var(--panel);
    }
    .grid {
      display: grid;
      grid-template-columns: 1.05fr 0.95fr;
      gap: 22px;
    }
    @media (max-width: 820px) { .grid { grid-template-columns: 1fr; } }
    .card {
      background: var(--panel);
      border: 1px solid var(--border);
      border-radius: 18px;
      padding: 22px;
    }
    label { display: block; font-size: 13px; color: var(--cyan); font-weight: 600; margin: 14px 0 6px; }
    textarea, select {
      width: 100%;
      background: #0b1122;
      color: var(--text);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 10px 12px;
      font-family: inherit;
      font-size: 14px;
    }
    .row { display: flex; gap: 12px; align-items: center; flex-wrap: wrap; margin-top: 12px; }
    .btn {
      background: linear-gradient(135deg, var(--accent), #4f46e5);
      color: #fff;
      border: none;
      border-radius: 10px;
      padding: 11px 18px;
      font-size: 14px;
      font-weight: 600;
      cursor: pointer;
    }
    .btn-ghost {
      background: rgba(255,255,255,0.05);
      color: var(--text);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 6px 10px;
      font-size: 12px;
      cursor: pointer;
    }
    .phone {
      background: #070b17;
      border: 2px solid #2a3454;
      border-radius: 28px;
      padding: 20px;
      min-height: 440px;
    }
    .pill {
      display: inline-block;
      padding: 4px 10px;
      border-radius: 999px;
      font-size: 12px;
      font-weight: 700;
      background: rgba(34, 211, 238, 0.14);
      color: var(--cyan);
      margin-bottom: 12px;
    }
    .item-box {
      background: rgba(255,255,255,0.04);
      border: 1px solid var(--border);
      border-radius: 14px;
      padding: 14px;
      margin-bottom: 12px;
    }
    pre {
      background: #070b17;
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 12px;
      font-size: 12px;
      overflow-x: auto;
      color: #cbd5e1;
    }
  </style>
</head>
<body>
  <div class="wrap">
    <header>
      <div>
        <h1>ActionLens — Live Interactive Simulator</h1>
        <div class="sub">Test offline Camera OCR + Voice fusion and live Phone Sensor triggers</div>
      </div>
      <a class="nav-btn" href="/deck">Open 7-Slide Pitch Deck &rarr;</a>
    </header>

    <div class="grid">
      <div class="card">
        <div class="row" style="margin-top:0">
          <button class="btn-ghost" onclick="loadPreset('desk')">Preset: Budget Sticky Note</button>
          <button class="btn-ghost" onclick="loadPreset('campus')">Preset: Campus Lab Badge</button>
          <button class="btn-ghost" onclick="loadPreset('walk')">Preset: Quick Call</button>
        </div>

        <label for="ocr">1. Camera OCR Text (Sticky note / Whiteboard / Flyer)</label>
        <textarea id="ocr" rows="3">Submit project budget &amp; timeline
Review lab specs</textarea>

        <label for="voice">2. Spoken Voice Intent</label>
        <textarea id="voice" rows="2">Schedule 45 minutes by Friday and draft an email to Alex</textarea>

        <label for="activity">3. Phone Motion Sensor (Activity Recognition)</label>
        <select id="activity">
          <option value="stationary">Stationary (At Desk)</option>
          <option value="walking">Walking (On the Go)</option>
        </select>

        <label for="location">4. Geofence Location</label>
        <select id="location">
          <option value="">None / Unspecified</option>
          <option value="office">Office</option>
          <option value="campus">Campus</option>
          <option value="home">Home</option>
        </select>

        <div class="row">
          <label style="margin:0; display:flex; align-items:center; gap:8px; cursor:pointer;">
            <input type="checkbox" id="facedown" checked />
            Phone Placed Face-Down (Flip-to-Focus)
          </label>
        </div>

        <div class="row" style="margin-top:16px">
          <button class="btn" onclick="runSim()">Run On-Device Fusion &amp; Sensors</button>
        </div>
      </div>

      <div class="phone">
        <div id="modePill" class="pill">Mode: loading...</div>
        <div id="phoneBody"></div>
        <label style="margin-top:14px">Raw Structured Output</label>
        <pre id="rawJson"></pre>
      </div>
    </div>
  </div>

  <script>
    function loadPreset(kind) {
      if (kind === 'desk') {
        ocr.value = 'Submit project budget & timeline\\nReview lab specs';
        voice.value = 'Schedule 45 minutes by Friday and draft an email to Alex';
        activity.value = 'stationary';
        location.value = '';
        facedown.checked = true;
      } else if (kind === 'campus') {
        ocr.value = 'Pick up lab badge';
        voice.value = 'Remind me when I reach campus';
        activity.value = 'walking';
        location.value = 'campus';
        facedown.checked = false;
      } else {
        ocr.value = 'Call Sara about sprint demo';
        voice.value = 'Quick call while walking';
        activity.value = 'walking';
        location.value = '';
        facedown.checked = false;
      }
      runSim();
    }

    async function runSim() {
      const res = await fetch('/api/process', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          ocr_text: ocr.value,
          voice_text: voice.value,
          activity: activity.value,
          location_name: location.value || null,
          phone_face_down: facedown.checked
        })
      });
      const data = await res.json();
      modePill.textContent = 'Sensor Mode: ' + data.sensor_decision.mode;
      const item = data.action_item;
      const autos = item.automations.map(a => `<li>${a.summary}</li>`).join('');
      phoneBody.innerHTML = `
        <div class="item-box">
          <strong>${item.title}</strong><br/>
          <small style="color:#94a3b8">Due: ${item.due_hint || 'none'} | Est: ${item.duration_minutes}m | Context: ${item.context_tag}</small>
          <ul style="margin:8px 0 0; padding-left:18px; font-size:13px">${autos}</ul>
        </div>
        <div class="item-box">
          <strong style="color:#22d3ee">Active Focus / Queue</strong>
          <p style="margin:6px 0 0; font-size:13px; color:#cbd5e1">${data.sensor_decision.reason}</p>
          <p style="margin:6px 0 0; font-size:13px"><strong>Surfaced:</strong> ${(data.sensor_decision.visible_tasks || []).join(', ') || 'None'}</p>
        </div>
      `;
      rawJson.textContent = JSON.stringify(data, null, 2);
    }

    runSim();
  </script>
</body>
</html>
"""


class ActionLensHandler(BaseHTTPRequestHandler):
    """Serves the interactive ActionLens web simulator, JSON API, and pitch deck."""

    def _send(self, status: int, content_type: str, body: bytes) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        if self.path in ("/", "/index.html"):
            self._send(HTTPStatus.OK, "text/html; charset=utf-8", INDEX_HTML.encode("utf-8"))
        elif self.path == "/deck":
            html = DECK_PATH.read_bytes()
            self._send(HTTPStatus.OK, "text/html; charset=utf-8", html)
        else:
            self._send(HTTPStatus.NOT_FOUND, "text/plain; charset=utf-8", b"Not Found")

    def do_POST(self) -> None:
        if self.path != "/api/process":
            self._send(HTTPStatus.NOT_FOUND, "text/plain; charset=utf-8", b"Not Found")
            return
        length = int(self.headers.get("Content-Length", "0"))
        payload = json.loads(self.rfile.read(length) or b"{}")
        item = fuse_capture_to_action(
            payload.get("ocr_text", ""),
            payload.get("voice_text", ""),
        )
        decision = evaluate_sensor_state(
            SensorSnapshot(
                activity=payload.get("activity", "stationary"),
                phone_face_down=bool(payload.get("phone_face_down", False)),
                location_name=payload.get("location_name") or None,
            ),
            [item],
        )
        response = json.dumps(
            {"action_item": item.to_dict(), "sensor_decision": asdict(decision)}
        ).encode("utf-8")
        self._send(HTTPStatus.OK, "application/json; charset=utf-8", response)

    def log_message(self, format: str, *args: object) -> None:
        return


def main() -> None:
    port = 8000
    server = ThreadingHTTPServer(("127.0.0.1", port), ActionLensHandler)
    print(f"ActionLens simulator running at http://127.0.0.1:{port}/ (deck at /deck)")
    server.serve_forever()


if __name__ == "__main__":
    main()
