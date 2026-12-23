import json
import os
import secrets
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from analyzer import AnalysisError, OpenAIService, read_pdf
from interface import HTML

MAX_FILE = 25 * 1024 * 1024


def make_server(service, port=8501):
    token = secrets.token_urlsafe(32)
    documents = {}

    class Handler(BaseHTTPRequestHandler):
        def send_data(self, status, data, content_type):
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("X-Frame-Options", "DENY")
            self.send_header("Referrer-Policy", "no-referrer")
            self.end_headers()
            self.wfile.write(data)

        def send_json(self, status, data):
            self.send_data(status, json.dumps(data, ensure_ascii=False).encode(), "application/json; charset=utf-8")

        def local_host(self):
            return self.headers.get("Host") == f"127.0.0.1:{self.server.server_port}"

        def do_GET(self):
            if not self.local_host():
                return self.send_json(403, {"error": "Use the local PaperScope address."})
            if self.path == "/":
                return self.send_data(200, HTML.replace("__TOKEN__", token).encode(), "text/html; charset=utf-8")
            self.send_json(404, {"error": "Page not found."})

        def do_POST(self):
            if not self.local_host() or self.headers.get("X-PaperScope-Token") != token:
                return self.send_json(403, {"error": "Request not authorized."})
            origin = self.headers.get("Origin")
            if origin and origin != f"http://127.0.0.1:{self.server.server_port}":
                return self.send_json(403, {"error": "Request not authorized."})
            path = urlsplit(self.path)
            try:
                size = int(self.headers.get("Content-Length", 0))
                if size < 1 or size > (MAX_FILE if path.path == "/api/upload" else 16000):
                    return self.send_json(400, {"error": "Invalid request size."})
                data = self.rfile.read(size)
                if path.path == "/api/upload":
                    if not data.startswith(b"%PDF-"):
                        return self.send_json(400, {"error": "Choose a valid PDF."})
                    name = parse_qs(path.query).get("name", ["Paper.pdf"])[0][:250]
                    try:
                        pages = read_pdf(data)
                    except ValueError as exc:
                        return self.send_json(400, {"error": str(exc)})
                    except Exception:
                        return self.send_json(400, {"error": "The PDF could not be read."})
                    summary = service.summarize(pages)
                    document_id = secrets.token_urlsafe(24)
                    documents[document_id] = pages
                    if len(documents) > 8:
                        documents.pop(next(iter(documents)))
                    return self.send_json(200, {"id": document_id, "name": name, "pages": pages,
                                                "size": size, "words": sum(len(p.split()) for p in pages),
                                                "summary": summary})
                if path.path in ("/api/ask", "/api/remove"):
                    body = json.loads(data)
                    document_id = body.get("id")
                    if not isinstance(document_id, str):
                        raise ValueError
                    if path.path == "/api/remove":
                        documents.pop(document_id, None)
                        return self.send_json(200, {"removed": True})
                    if document_id not in documents:
                        return self.send_json(404, {"error": "Upload the document again."})
                    question = body.get("question", "")
                    if not isinstance(question, str) or not 0 < len(question.strip()) <= 2000:
                        return self.send_json(400, {"error": "Enter a question under 2,000 characters."})
                    return self.send_json(200, {"answer": service.answer(documents[document_id], question.strip())})
                self.send_json(404, {"error": "Request not found."})
            except AnalysisError as exc:
                self.send_json(502, {"error": str(exc)})
            except (ValueError, TypeError, AttributeError):
                self.send_json(400, {"error": "Invalid request."})

        def log_message(self, format, *args):
            pass

    return ThreadingHTTPServer(("127.0.0.1", port), Handler)


def load_api_key(path=None):
    path = Path(path) if path is not None else Path(__file__).resolve().with_name("api_key.txt")
    try:
        key = path.read_text(encoding="utf-8").strip()
    except (OSError, UnicodeError):
        raise ValueError("Create api_key.txt beside main.py and add your OpenAI API key.") from None
    if not key or key == "PASTE_YOUR_OPENAI_API_KEY_HERE":
        raise ValueError("api_key.txt is empty. Add your OpenAI API key.")
    if any(character.isspace() for character in key):
        raise ValueError("api_key.txt must contain only the API key on one line.")
    return key


def main():
    try:
        key = load_api_key()
    except ValueError as exc:
        print("ERROR: " + str(exc), file=sys.stderr)
        return 1
    service = OpenAIService(key, os.getenv("OPENAI_MODEL", "gpt-5.4-mini").strip() or "gpt-5.4-mini")
    try:
        service.validate()
    except AnalysisError as exc:
        print("ERROR: " + str(exc), file=sys.stderr)
        return 1
    try:
        server = make_server(service)
    except OSError:
        print("ERROR: Port 8501 is unavailable.", file=sys.stderr)
        return 1
    print("PaperScope is running at http://127.0.0.1:8501")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
