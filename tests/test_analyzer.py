import io
import json
import tempfile
from pathlib import Path
import threading
import unittest
from unittest.mock import patch
from urllib.request import Request, urlopen
from urllib.error import HTTPError

from pypdf import PdfWriter
from pypdf.generic import DecodedStreamObject, NameObject, DictionaryObject

from analyzer import AnalysisError, OpenAIService, read_pdf
from main import make_server, main, load_api_key


def sample_pdf():
    writer = PdfWriter()
    page = writer.add_blank_page(width=300, height=300)
    font = DictionaryObject({
        NameObject("/Type"): NameObject("/Font"),
        NameObject("/Subtype"): NameObject("/Type1"),
        NameObject("/BaseFont"): NameObject("/Helvetica"),
    })
    page[NameObject("/Resources")] = DictionaryObject({
        NameObject("/Font"): DictionaryObject({NameObject("/F1"): font})
    })
    content = DecodedStreamObject()
    content.set_data(b"BT /F1 12 Tf 20 200 Td (Solar energy research.) Tj ET")
    page[NameObject("/Contents")] = writer._add_object(content)
    data = io.BytesIO()
    writer.write(data)
    return data.getvalue()


class ServiceTests(unittest.TestCase):
    def test_extract(self):
        self.assertEqual(read_pdf(sample_pdf()), ["Solar energy research."])

    def test_blank_rejected(self):
        writer = PdfWriter()
        writer.add_blank_page(width=100, height=100)
        data = io.BytesIO()
        writer.write(data)
        with self.assertRaises(ValueError):
            read_pdf(data.getvalue())

    def test_response_parsing(self):
        service = OpenAIService("test-key", "test-model")
        with patch.object(service, "request", return_value={
            "status": "completed",
            "output": [{"type": "message", "content": [{"type": "output_text", "text": "Summary [Page 1]"}]}]
        }) as request:
            self.assertEqual(service.summarize(["Solar energy research."]), "Summary [Page 1]")
            payload = request.call_args.args[1]
            self.assertFalse(payload["store"])
            self.assertIn("Solar energy research.", payload["input"])

    def test_failed_response(self):
        service = OpenAIService("test-key", "test-model")
        with patch.object(service, "request", return_value={"status": "incomplete"}):
            with self.assertRaises(AnalysisError):
                service.summarize(["Solar energy research."])

    def test_key_file(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "api_key.txt"
            with self.assertRaises(ValueError):
                load_api_key(path)
            path.write_text("PASTE_YOUR_OPENAI_API_KEY_HERE")
            with self.assertRaises(ValueError):
                load_api_key(path)
            path.write_text("  test-key\n")
            self.assertEqual(load_api_key(path), "test-key")

    def test_missing_key(self):
        with patch("main.load_api_key", side_effect=ValueError("Missing API key")):
            with patch("main.make_server") as server:
                self.assertEqual(main(), 1)
                server.assert_not_called()

    def test_rejected_key(self):
        with patch("main.load_api_key", return_value="test-key"):
            with patch("main.OpenAIService.validate", side_effect=AnalysisError("Invalid key")):
                with patch("main.make_server") as server:
                    self.assertEqual(main(), 1)
                    server.assert_not_called()


class MockService:
    def summarize(self, pages):
        return "Research objective\nSolar energy [Page 1]"

    def answer(self, pages, question):
        return "Solar energy [Page 1]"


class ServerTests(unittest.TestCase):
    def test_upload_ask_and_remove(self):
        server = make_server(MockService(), 0)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        base = f"http://127.0.0.1:{server.server_port}"
        html = urlopen(base).read().decode()
        token = html.split('const token = "')[1].split('"')[0]
        self.assertNotIn("Streamlit", html)
        self.assertNotIn("OpenAI API key", html)
        def post(path, data):
            request = Request(base + path, data=data, headers={"X-PaperScope-Token": token})
            return json.load(urlopen(request))
        document = post("/api/upload?name=paper.pdf", sample_pdf())
        self.assertEqual(document["pages"], ["Solar energy research."])
        body = json.dumps({"id": document["id"], "question": "What was studied?"}).encode()
        self.assertIn("Page 1", post("/api/ask", body)["answer"])
        self.assertTrue(post("/api/remove", body)["removed"])
        with self.assertRaises(HTTPError) as error:
            post("/api/ask", body)
        self.assertEqual(error.exception.code, 404)

    def test_rejects_unauthorized_post(self):
        server = make_server(MockService(), 0)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        with self.assertRaises(HTTPError) as error:
            urlopen(Request(f"http://127.0.0.1:{server.server_port}/api/upload", data=sample_pdf()))
        self.assertEqual(error.exception.code, 403)


if __name__ == "__main__":
    unittest.main()
