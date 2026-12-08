"""Local demo. Run from the repository root: python -m src.api"""
import json
import os
import sqlite3
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from .bookings import book, setup, Refused

PAGE = """<!doctype html><html lang="uk"><meta charset="utf-8"><title>Gym Class Booking</title>
<h1>Запис на бокс</h1><p>Демонстраційне заняття №1 · Зал 1 · Одне місце</p>
<label>Учасник <select id="member"><option>1</option><option>2</option></select></label>
<button id="book">Записатися</button><p id="out" role="status"></p>
<script>
document.querySelector('#book').onclick = async () => {
  const res = await fetch('/bookings', {method:'POST', headers:{'Content-Type':'application/json'},
    body:JSON.stringify({member_id:Number(document.querySelector('#member').value),class_session_id:1})});
  const data = await res.json();
  document.querySelector('#out').textContent = data.error || ('Запис №' + data.id + ': ' + data.status);
};
</script></html>"""


class Handler(BaseHTTPRequestHandler):
    def reply(self, code, body, kind="application/json"):
        data = (json.dumps(body, ensure_ascii=False) if kind=="application/json" else body).encode()
        self.send_response(code)
        self.send_header("Content-Type", kind+"; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path == "/":
            self.reply(200, PAGE, "text/html")
        else:
            self.reply(404, {"error":"Не знайдено"})

    def do_POST(self):
        if self.path != "/bookings":
            return self.reply(404, {"error":"Не знайдено"})
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= 4096:
                raise ValueError
            data = json.loads(self.rfile.read(length))
            ids = [data[k] for k in ("member_id","class_session_id")]
            if any(type(x) is not int or x < 1 for x in ids):
                raise ValueError
            result = book(self.server.db_path, *ids)
        except Refused as exc:
            return self.reply(409, {"error":str(exc)})
        except LookupError as exc:
            if isinstance(exc, KeyError):
                return self.reply(400, {"error":"Очікуються member_id і class_session_id"})
            return self.reply(404, {"error":str(exc)})
        except (TypeError, ValueError):
            return self.reply(400, {"error":"Некоректний запит"})
        except sqlite3.OperationalError:
            return self.reply(503, {"error":"База тимчасово недоступна"})
        # Local EmailService stand-in, invoked only after the transaction commits.
        result["notification"] = "simulated"
        self.log_message("EmailService demo: booking %s confirmed", result["id"])
        self.reply(201, result)


if __name__ == "__main__":
    path = os.getenv("GYM_DB", "gym.sqlite3")
    setup(path)
    with ThreadingHTTPServer(("127.0.0.1", int(os.getenv("GYM_PORT","8000"))), Handler) as server:
        server.db_path = path
        print("Gym Class Booking: http://127.0.0.1:"+str(server.server_port), flush=True)
        server.serve_forever()
