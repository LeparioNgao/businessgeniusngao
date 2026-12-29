import io
import os
import unittest
from unittest.mock import Mock, patch

from docx import Document
from app import DOCUMENTS_BY_WORKSPACE, app
from pipeline import answer_question, extract_document, retrieve_relevant_chunks


def make_text_pdf():
    stream = b"BT /F1 12 Tf 20 100 Td (Track cargo using airway bill) Tj ET"
    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 300 144] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
        f"<< /Length {len(stream)} >>\nstream\n".encode() + stream + b"\nendstream",
    ]
    pdf = bytearray(b"%PDF-1.4\n")
    offsets = [0]
    for index, content in enumerate(objects, 1):
        offsets.append(len(pdf))
        pdf.extend(f"{index} 0 obj\n".encode() + content + b"\nendobj\n")
    xref_offset = len(pdf)
    pdf.extend(f"xref\n0 {len(offsets)}\n0000000000 65535 f \n".encode())
    for offset in offsets[1:]:
        pdf.extend(f"{offset:010} 00000 n \n".encode())
    pdf.extend(f"trailer << /Size {len(offsets)} /Root 1 0 R >>\nstartxref\n{xref_offset}\n%%EOF".encode())
    return bytes(pdf)


class FakeClient:
    def __init__(self, answer="Shipments are tracked with the airway bill number. [S1]"):
        self.chat = Mock()
        self.chat.completions = Mock()
        self.chat.completions.create.return_value = Mock(
            choices=[Mock(message=Mock(content=answer))]
        )


class PipelineTests(unittest.TestCase):
    def test_text_file_is_extracted_and_retrieved(self):
        chunks = extract_document("tracking.txt", b"Track each shipment using its airway bill number.")
        documents = [{"name": "tracking.txt", "chunks": chunks}]

        sources = retrieve_relevant_chunks("How do I track a shipment?", documents)

        self.assertEqual(sources[0]["filename"], "tracking.txt")
        self.assertIn("airway bill", sources[0]["excerpt"])

    def test_pdf_and_docx_text_is_extracted(self):
        word = Document()
        word.add_paragraph("Track cargo using the airway bill number.")
        word_buffer = io.BytesIO()
        word.save(word_buffer)

        pdf_chunks = extract_document("guide.pdf", make_text_pdf())
        docx_chunks = extract_document("guide.docx", word_buffer.getvalue())

        self.assertIn("Track cargo", pdf_chunks[0]["text"])
        self.assertEqual(pdf_chunks[0]["location"], "Page 1")
        self.assertIn("airway bill", docx_chunks[0]["text"])

    def test_unrelated_question_returns_no_sources(self):
        documents = [{"name": "guide.txt", "chunks": extract_document("guide.txt", b"Track cargo with the airway bill.")}]

        self.assertEqual(retrieve_relevant_chunks("How do I bake bread?", documents), [])

    def test_model_receives_retrieved_evidence_and_returns_citation(self):
        documents = [{"name": "guide.txt", "chunks": extract_document("guide.txt", b"Track cargo with the airway bill number.")}]
        client = FakeClient()

        result = answer_question("How do I track cargo?", documents, client)

        self.assertEqual(result["mode"], "ai")
        self.assertEqual(result["sources"][0]["id"], "S1")
        self.assertIn("[S1]", result["answer"])
        prompt = client.chat.completions.create.call_args.kwargs["messages"][1]["content"]
        self.assertIn("airway bill", prompt)

    def test_configured_model_name_is_used(self):
        documents = [{"name": "guide.txt", "chunks": extract_document("guide.txt", b"Track cargo with the airway bill number.")}]
        client = FakeClient()

        with patch.dict(os.environ, {"OPENAI_MODEL": "configured-model"}):
            answer_question("How do I track cargo?", documents, client)

        self.assertEqual(client.chat.completions.create.call_args.kwargs["model"], "configured-model")

    def test_offline_answer_includes_matching_excerpt(self):
        documents = [{"name": "guide.txt", "chunks": extract_document("guide.txt", b"Track cargo with the airway bill number.")}]

        with patch.dict(os.environ, {"OPENAI_API_KEY": ""}):
            result = answer_question("How do I track cargo?", documents)

        self.assertEqual(result["mode"], "offline")
        self.assertIn("airway bill", result["answer"])

    def test_empty_and_unsupported_documents_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "No readable text"):
            extract_document("empty.txt", b"   ")
        with self.assertRaisesRegex(ValueError, "PDF, DOCX, or TXT"):
            extract_document("image.png", b"not text")


class FlaskApiTests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()
        DOCUMENTS_BY_WORKSPACE.clear()
        self.api_key_patch = patch.dict(os.environ, {"OPENAI_API_KEY": ""})
        self.api_key_patch.start()

    def tearDown(self):
        self.api_key_patch.stop()

    def test_upload_and_chat_offline(self):
        response = self.client.post(
            "/api/documents",
            data={"file": (io.BytesIO(b"Track cargo with the airway bill number."), "guide.txt")},
            content_type="multipart/form-data",
        )
        self.assertEqual(response.status_code, 201)

        answer = self.client.post("/api/chat", json={"question": "How do I track cargo?"})

        self.assertEqual(answer.status_code, 200)
        self.assertEqual(answer.json["mode"], "offline")
        self.assertEqual(answer.json["sources"][0]["filename"], "guide.txt")

    def test_sample_documents_load_once(self):
        first = self.client.post("/api/sample")
        second = self.client.post("/api/sample")

        self.assertEqual(first.status_code, 200)
        self.assertEqual(len(first.json["documents"]), 2)
        self.assertEqual(len(second.json["documents"]), 2)

    def test_unsupported_upload_and_blank_question_fail_cleanly(self):
        upload = self.client.post(
            "/api/documents",
            data={"file": (io.BytesIO(b"x"), "image.png")},
            content_type="multipart/form-data",
        )
        self.assertEqual(upload.status_code, 400)
        self.assertEqual(self.client.post("/api/chat", json={"question": "   "}).status_code, 400)


if __name__ == "__main__":
    unittest.main()