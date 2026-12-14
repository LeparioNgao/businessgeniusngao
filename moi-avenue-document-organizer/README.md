# Moi Avenue Document Organizer

A local Flask filing desk and command-line utility for sorting incoming documents by file extension and recording every completed move in `sort_log.txt`.

## Setup

Install the web dependencies from the workspace root:

```bash
./.venv/bin/python -m pip install -r moi-avenue-document-organizer/requirements.txt
```

## Web App

The app is configured to use the bundled synthetic inbox by default. To use a different local folder, set `FILE_ORGANIZER_ROOT` to its absolute path. The path is server configuration, not a value accepted from browser requests.

Start the app with Gunicorn, bound to this computer only:

```bash
cd moi-avenue-document-organizer
export FLASK_SECRET_KEY="$(../.venv/bin/python -c 'import secrets; print(secrets.token_hex(32))')"
export FILE_ORGANIZER_ROOT="$PWD/sample_inbox"
../.venv/bin/python -m gunicorn --preload --workers 2 --bind 127.0.0.1:8000 app:app
```

Open `http://127.0.0.1:8000`. The home page previews the configured folder. A staff member must review the list, check the confirmation box, and select **Apply sort** before any files move. The app exposes `GET /api/preview` as JSON and `POST /api/apply` for the confirmed action. The apply route requires a session CSRF token and an explicit confirmation header.

To configure a real folder, stop the server and restart it with its absolute path:

```bash
export FILE_ORGANIZER_ROOT="/absolute/path/to/client-documents"
../.venv/bin/python -m gunicorn --preload --workers 2 --bind 127.0.0.1:8000 app:app
```

Keep `FLASK_SECRET_KEY` private and set the same value for every worker. The server is intentionally bound to `127.0.0.1`; do not expose this first version to a network or public hosting service. Public deployment requires authentication, persistent storage, and an agreed privacy/access-control design. Gunicorn serves the Flask app; pushing code to GitHub is a separate step.

## Command-Line Use

From the workspace root, preview a folder without changing it:

```bash
./.venv/bin/python file_automation.py "/path/to/client-documents"
```

Apply the sort after reviewing the output:

```bash
./.venv/bin/python file_automation.py "/path/to/client-documents" --apply
```

## Categories

The organizer creates these folders when needed:

| Folder | File extensions |
| --- | --- |
| `Contracts/` | `.doc`, `.docx` |
| `Evidence/` | `.jpg`, `.jpeg`, `.png` |
| `Filings/` | `.pdf` |
| `Correspondence/` | `.txt`, `.eml` |
| `Other/` | All other file types |

Files with the same name are preserved; the incoming copy receives a numbered suffix. Existing subfolders are left alone. The log is append-only JSON Lines with a local timestamp and absolute original and destination paths. The organizer handles files directly inside the selected folder, not nested folders. Classification uses extensions only; the bundled sample files are synthetic placeholders, not actual documents or images.

## Test

The tests use synthetic files in temporary directories and cover CLI behavior, web routes, preview safety, confirmation, collisions, and logging. No client documents are needed:

```bash
./.venv/bin/python -m unittest discover -s moi-avenue-document-organizer -p "test_*.py" -v
```

## Client Estimate

For 200 weekly downloads, manually reviewing and filing each document at an estimated 30 seconds per file takes about 100 minutes. Allowing for a short preview and spot-check, this tool could save roughly **1.5 hours per week**. Actual savings depend on the firm's current filing process and exception rate.

Estimated one-time build and setup charge: **KES 22,000**, including the local web interface, one configured folder, a handover session, and basic verification. This estimate assumes one workstation and the listed extension rules. Public hosting, multi-user authentication, deployment to multiple computers, content-based classification, and integrations are outside this estimate.

## Limitations

Sorting is based on file extensions, not document contents. The local web app does not upload documents or accept folder paths from the browser. Preview each target folder before applying; retain the firm's normal backup and records-retention procedures. The current log records paths and timestamps but does not include file contents or cryptographic checksums.