"""Campaign-scoped trusted API. No raw argv, thresholds, or verdict writes."""
from __future__ import annotations

import argparse
import hmac
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import signal
import socketserver
import os
import threading

from .api import dispatch
from .jobs import Jobs
from .lab import Lab

MAX_BODY = 2 * 1024 * 1024


def serve(lab, token, host="127.0.0.1", port=0, socket_path=None):
    if len(token) < 32:
        raise ValueError("Service token must contain at least 32 characters")
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def do_POST(self):
            if self.path != "/request":
                self.send_error(404)
                return
            auth = self.headers.get("Authorization", "")
            if not hmac.compare_digest(auth, "Bearer " + token):
                self.send_error(401)
                return
            try:
                length = int(self.headers.get("Content-Length", "0"))
                if not 0 < length <= MAX_BODY:
                    raise ValueError("Invalid request size")
                command = json.loads(self.rfile.read(length))
                # Reopen validates the frozen contract on every API call.
                lab.workspace.context()
                from kernel.utils import digest
                result = dispatch(lab, command, session_id=digest(token))
                self.reply(200, {"schema_version": 2, "result": result})
            except (ValueError, KeyError, TypeError, OSError) as exc:
                self.reply(400, {"schema_version": 2, "error": str(exc)})
            except Exception as exc:
                self.reply(500, {"schema_version": 2, "error": f"{type(exc).__name__}: {exc}"})

        def reply(self, code, value):
            data = json.dumps(value, ensure_ascii=False, allow_nan=False).encode()
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
    if socket_path:
        class LocalServer(socketserver.ThreadingMixIn, socketserver.UnixStreamServer):
            daemon_threads = True
        socket_path = Path(socket_path)
        socket_path.parent.mkdir(parents=True, exist_ok=True)
        if socket_path.exists():
            import socket
            probe = socket.socket(socket.AF_UNIX)
            try:
                probe.connect(str(socket_path))
            except (ConnectionRefusedError, FileNotFoundError):
                socket_path.unlink(missing_ok=True)
            else:
                raise ValueError("Lab service socket is already active")
            finally:
                probe.close()
        server = LocalServer(str(socket_path), Handler)
        os.chmod(socket_path, 0o600)
    else:
        server = ThreadingHTTPServer((host, port), Handler)
    server.daemon_threads = True
    Jobs(lab).recover()
    return server


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root", type=Path, required=True)
    p.add_argument("--token-file", type=Path, required=True)
    p.add_argument("--host", default="127.0.0.1")
    p.add_argument("--port", type=int, default=0)
    p.add_argument("--socket", type=Path)
    p.add_argument("--address-file", type=Path, required=True)
    args = p.parse_args()
    server = serve(Lab.open(args.root), args.token_file.read_text().strip(), args.host, args.port, args.socket)
    from kernel.utils import write_json
    write_json(args.address_file, {"endpoint": f"unix:{args.socket}" if args.socket else
                                  f"http://{args.host}:{server.server_port}"})
    def stop(*_):
        threading.Thread(target=server.shutdown, daemon=True).start()
    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGINT, stop)
    try:
        server.serve_forever(poll_interval=.2)
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
