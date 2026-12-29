"""Flask API for a private, document-grounded freight operations assistant."""

import logging
import os
import uuid
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request, session
from werkzeug.utils import secure_filename

from pipeline import answer_question, extract_document

BASE_DIR = Path(__file__).resolve().parent
ALLOWED_EXTENSIONS = {"pdf", "docx", "txt"}
MAX_UPLOAD_BYTES = 10 * 1024 * 1024
DOCUMENTS_BY_WORKSPACE: dict[str, list[dict[str, Any]]] = {}


def create_app() -> Flask:
    load_dotenv(BASE_DIR / ".env")
    (BASE_DIR / "logs").mkdir(exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler(BASE_DIR / "logs" / "app.log", encoding="utf-8"),
        ],
    )

    app = Flask(__name__)
    app.config.update(
        SECRET_KEY=os.getenv("FLASK_SECRET_KEY", "local-development-only-change-me"),
        MAX_CONTENT_LENGTH=MAX_UPLOAD_BYTES,
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
    )

    def workspace_id() -> str:
        if "workspace_id" not in session:
            session["workspace_id"] = uuid.uuid4().hex
        return session["workspace_id"]

    def workspace_documents() -> list[dict[str, Any]]:
        return DOCUMENTS_BY_WORKSPACE.setdefault(workspace_id(), [])

    @app.get("/")
    def index():
        return render_template("index.html")

    @app.get("/api/documents")
    def list_documents():
        documents = workspace_documents()
        return jsonify({
            "documents": [
                {"id": document["id"], "name": document["name"], "chunk_count": len(document["chunks"])}
                for document in documents
            ]
        })

    @app.post("/api/sample")
    def load_sample_documents():
        documents = workspace_documents()
        existing_names = {document["name"] for document in documents}
        sample_dir = BASE_DIR / "sample_docs"
        for sample_path in sorted(sample_dir.glob("*.txt")):
            if sample_path.name in existing_names:
                continue
            sample_chunks = extract_document(sample_path.name, sample_path.read_bytes())
            documents.append({
                "id": uuid.uuid4().hex,
                "name": sample_path.name,
                "chunks": sample_chunks,
            })
        logging.info("Sample document set loaded: count=%s", len(documents))
        return jsonify({
            "documents": [
                {"id": document["id"], "name": document["name"], "chunk_count": len(document["chunks"])}
                for document in documents
            ]
        })

    @app.post("/api/documents")
    def upload_document():
        uploaded = request.files.get("file")
        if uploaded is None or not uploaded.filename:
            return jsonify({"error": "Choose a document to upload."}), 400
        filename = secure_filename(uploaded.filename)
        suffix = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
        if suffix not in ALLOWED_EXTENSIONS:
            return jsonify({"error": "Supported formats are PDF, DOCX, and TXT."}), 400
        content = uploaded.read(MAX_UPLOAD_BYTES + 1)
        if len(content) > MAX_UPLOAD_BYTES:
            return jsonify({"error": "Each document must be smaller than 10 MB."}), 413
        try:
            chunks = extract_document(filename, content)
        except ValueError as exc:
            return jsonify({"error": str(exc)}), 400
        except Exception:
            logging.exception("Document extraction failed for %s", filename)
            return jsonify({"error": "This file could not be read. Check that it is not damaged or password-protected."}), 400

        document = {"id": uuid.uuid4().hex, "name": filename, "chunks": chunks}
        workspace_documents().append(document)
        logging.info("Document added: filename=%s chunks=%s", filename, len(chunks))
        return jsonify({"document": {"id": document["id"], "name": filename, "chunk_count": len(chunks)}}), 201

    @app.delete("/api/documents/<document_id>")
    def delete_document(document_id: str):
        documents = workspace_documents()
        remaining = [document for document in documents if document["id"] != document_id]
        if len(remaining) == len(documents):
            return jsonify({"error": "Document not found."}), 404
        DOCUMENTS_BY_WORKSPACE[workspace_id()] = remaining
        return jsonify({"documents": [{"id": doc["id"], "name": doc["name"], "chunk_count": len(doc["chunks"])} for doc in remaining]})

    @app.post("/api/chat")
    def chat():
        body = request.get_json(silent=True) or {}
        question = body.get("question", "")
        if not isinstance(question, str):
            return jsonify({"error": "Question must be text."}), 400
        if not workspace_documents():
            return jsonify({"error": "Add at least one document before asking a question."}), 400
        try:
            result = answer_question(question, workspace_documents())
        except ValueError as exc:
            return jsonify({"error": str(exc)}), 400
        except Exception:
            logging.exception("Question answering failed")
            return jsonify({"error": "The assistant could not complete that answer. Check the API key or try again."}), 502
        logging.info("Question answered: mode=%s sources=%s", result["mode"], len(result["sources"]))
        return jsonify(result)

    @app.errorhandler(413)
    def request_too_large(_error):
        return jsonify({"error": "The upload is too large. Keep each request under 10 MB."}), 413

    return app


app = create_app()


if __name__ == "__main__":
    app.run(debug=False)