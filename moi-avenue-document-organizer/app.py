import hmac
import os
import secrets
import sys
from pathlib import Path

from flask import Flask, jsonify, render_template, request, session

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from file_automation import organize_folder

DEFAULT_TARGET_FOLDER = Path(__file__).resolve().parent / "sample_inbox"


def create_app(target_folder: Path | str | None = None) -> Flask:
    app = Flask(__name__)
    app.config.update(
        SECRET_KEY=os.environ.get("FLASK_SECRET_KEY") or secrets.token_hex(32),
        ORGANIZER_TARGET_FOLDER=Path(
            target_folder or os.environ.get("FILE_ORGANIZER_ROOT") or DEFAULT_TARGET_FOLDER
        ).expanduser().resolve(),
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Strict",
    )

    @app.after_request
    def set_security_headers(response):
        response.headers["Cache-Control"] = "no-store"
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Referrer-Policy"] = "no-referrer"
        return response

    @app.get("/")
    def home():
        csrf_token = secrets.token_urlsafe(32)
        session["csrf_token"] = csrf_token
        return render_template(
            "index.html",
            csrf_token=csrf_token,
            target_folder=str(app.config["ORGANIZER_TARGET_FOLDER"]),
        )

    @app.get("/api/preview")
    def preview():
        try:
            actions = organize_folder(
                app.config["ORGANIZER_TARGET_FOLDER"], dry_run=True
            )
        except (OSError, ValueError) as error:
            return jsonify({"error": str(error)}), 400

        files = [
            {
                "name": source.name,
                "category": destination.parent.name,
                "destination_name": destination.name,
            }
            for source, destination in actions
        ]
        return jsonify({"count": len(files), "files": files})

    @app.post("/api/apply")
    def apply_sort():
        expected_token = session.get("csrf_token", "")
        supplied_token = request.headers.get("X-CSRF-Token", "")
        if not expected_token or not hmac.compare_digest(expected_token, supplied_token):
            return jsonify({"error": "Refresh the page and try again."}), 403
        if request.headers.get("X-Confirm-Apply") != "yes":
            return jsonify({"error": "Review the preview and confirm before sorting."}), 400

        try:
            actions = organize_folder(
                app.config["ORGANIZER_TARGET_FOLDER"], dry_run=False
            )
        except (OSError, ValueError) as error:
            return jsonify({"error": str(error)}), 400

        return jsonify({"count": len(actions), "message": "Sort complete."})

    return app


app = create_app()


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.environ.get("PORT", "5000")), debug=False)