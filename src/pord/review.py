"""Local review screen. Labels stay in the project folder."""

from __future__ import annotations

from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs

from pord.store import read_jsonl, write_jsonl


def serve_review(project: Path, task_id: str, host: str = "127.0.0.1", port: int = 8765) -> None:
    folder = project / "tasks" / task_id

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self) -> None:
            if self.path != "/":
                self.send_error(404)
                return
            body = _page(folder).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_POST(self) -> None:
            if not _same_origin(self):
                self.send_error(403, "Cross-site writes are refused")
                return
            length = int(self.headers.get("Content-Length", "0"))
            form = parse_qs(self.rfile.read(length).decode("utf-8"))
            trace_id = (form.get("trace_id") or [""])[0]
            value = (form.get("value") or [""])[0].strip()
            labeller = (form.get("labeller") or ["reviewer"])[0].strip() or "reviewer"
            if not trace_id or not value:
                self.send_error(400, "trace_id and value are required")
                return
            _save_label(folder, trace_id, value, labeller)
            self.send_response(303)
            self.send_header("Location", "/")
            self.end_headers()

        def log_message(self, format: str, *args) -> None:
            return

    server = ThreadingHTTPServer((host, port), Handler)
    print(f"Review screen: http://{host}:{port}")
    server.serve_forever()


def _same_origin(handler: BaseHTTPRequestHandler) -> bool:
    site = handler.headers.get("Sec-Fetch-Site")
    return site in (None, "same-origin", "none")


def _save_label(folder: Path, trace_id: str, value: str, labeller: str) -> None:
    path = folder / "labels.jsonl"
    rows = read_jsonl(path) if path.exists() else []
    rows = [row for row in rows if str(row.get("trace_id")) != trace_id]
    rows.append(
        {
            "trace_id": trace_id,
            "value": value,
            "labeller": labeller,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
    )
    write_jsonl(path, rows)


def _page(folder: Path) -> str:
    traces = read_jsonl(folder / "traces.jsonl")
    labels = {str(row.get("trace_id")): row for row in (read_jsonl(folder / "labels.jsonl") if (folder / "labels.jsonl").exists() else [])}
    pending = [trace for trace in traces if trace["id"] not in labels]
    current = pending[0] if pending else None
    if current is None:
        content = "<p>Every trace in this task has a label.</p>"
    else:
        user_text = "\n".join(
            message.get("content", "")
            for message in current.get("input_messages") or []
            if message.get("role") == "user"
        )
        content = f"""
        <p>{len(labels)} labelled, {len(pending)} remaining.</p>
        <p><strong>{_escape(current['id'])}</strong> · {_escape(str(current.get('language')))}</p>
        <pre>{_escape(user_text)}</pre>
        <p>Recorded model output: {_escape(str(current.get('output')))}</p>
        <form method="post">
          <input type="hidden" name="trace_id" value="{_escape(current['id'])}">
          <label>Your label <input name="value" required></label>
          <label>Labeller <input name="labeller" value="reviewer"></label>
          <button type="submit">Save label</button>
        </form>
        """
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Pord review</title>
  <style>
    body {{ font-family: sans-serif; max-width: 720px; margin: 1.5rem auto; padding: 0 1rem; line-height: 1.4; }}
    pre {{ white-space: pre-wrap; background: #f4f4f4; padding: 1rem; }}
    label {{ display: block; margin: 0.8rem 0; }}
    input, button {{ font-size: 1rem; min-height: 44px; padding: 0.4rem 0.6rem; }}
    input {{ width: 100%; box-sizing: border-box; }}
  </style>
</head>
<body>
  <h1>Label this task</h1>
  <p>The label is the answer a careful person would accept. It is stored only in this project folder.</p>
  {content}
</body>
</html>
"""


def _escape(text: str) -> str:
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )
