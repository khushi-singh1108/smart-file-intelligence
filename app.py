"""
Flask web backend for Smart File Intelligence.

Run: python app.py
Then open: http://127.0.0.1:5000
"""

from __future__ import annotations

import shutil
import uuid
from pathlib import Path

from flask import Flask, Response, jsonify, render_template, request
from werkzeug.utils import secure_filename

from smart_file_intelligence.config import WEB_UPLOAD_ROOT
from smart_file_intelligence.logger import setup_logging
from smart_file_intelligence.organizer import RunStats, organize

# Max total upload size per request (bytes) — adjust if needed
MAX_UPLOAD_BYTES = 50 * 1024 * 1024  # 50 MB

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = MAX_UPLOAD_BYTES

# In-memory registry of finished jobs: job_id -> path to zip file
# (Fine for local use; use Redis/DB if you scale to multiple servers.)
_jobs: dict[str, Path] = {}

# Ensure logging writes to logs/app.log before first request
setup_logging()


def _stats_dict(stats: RunStats) -> dict:
    return {
        "scanned": stats.scanned,
        "moved": stats.moved,
        "skipped": stats.skipped,
        "errors": stats.errors,
        "dry_run": stats.dry_run,
        "details": stats.details,
    }


def _safe_job_id(raw: str) -> bool:
    """Only allow UUID strings so paths cannot escape web_uploads."""
    try:
        uuid.UUID(raw)
    except (ValueError, TypeError):
        return False
    return True


@app.route("/")
def index():
    return render_template("index.html")


@app.post("/organize")
def organize_upload():
    """
    Accept multiple files, save to a temp job folder, run organize(),
    build a zip of the organized tree, return JSON with stats + download URL.
    """
    files = request.files.getlist("files")
    # Filter empty slots (browser may send empty filenames)
    files = [f for f in files if f and f.filename]

    if not files:
        return (
            jsonify(
                {
                    "ok": False,
                    "error": "No files uploaded. Choose one or more files first.",
                }
            ),
            400,
        )

    job_id = str(uuid.uuid4())
    job_dir = WEB_UPLOAD_ROOT / job_id

    try:
        WEB_UPLOAD_ROOT.mkdir(parents=True, exist_ok=True)
        job_dir.mkdir(parents=True, exist_ok=False)
    except OSError as e:
        return (
            jsonify(
                {
                    "ok": False,
                    "error": f"Could not create upload folder: {e}",
                }
            ),
            500,
        )

    saved = 0
    for upload in files:
        name = secure_filename(upload.filename or "")
        if not name:
            continue
        try:
            upload.save(job_dir / name)
            saved += 1
        except OSError as e:
            shutil.rmtree(job_dir, ignore_errors=True)
            return (
                jsonify(
                    {
                        "ok": False,
                        "error": f"Failed to save {name!r}: {e}",
                    }
                ),
                500,
            )

    if saved == 0:
        shutil.rmtree(job_dir, ignore_errors=True)
        return (
            jsonify(
                {
                    "ok": False,
                    "error": "No valid filenames after sanitizing. Try different files.",
                }
            ),
            400,
        )

    try:
        stats = organize(source=job_dir, dry_run=False)
    except Exception as e:
        shutil.rmtree(job_dir, ignore_errors=True)
        return (
            jsonify(
                {
                    "ok": False,
                    "error": f"Organizing failed: {e}",
                }
            ),
            500,
        )

    # Zip the entire organized directory (category folders + structure)
    zip_base = WEB_UPLOAD_ROOT / f"{job_id}_organized"
    try:
        shutil.make_archive(str(zip_base), "zip", root_dir=str(job_dir))
    except OSError as e:
        shutil.rmtree(job_dir, ignore_errors=True)
        return (
            jsonify(
                {
                    "ok": False,
                    "error": f"Could not create zip: {e}",
                }
            ),
            500,
        )

    zip_path = Path(str(zip_base) + ".zip")
    if not zip_path.is_file():
        shutil.rmtree(job_dir, ignore_errors=True)
        return (
            jsonify({"ok": False, "error": "Zip file was not created."}),
            500,
        )

    _jobs[job_id] = zip_path

    return jsonify(
        {
            "ok": True,
            "job_id": job_id,
            "stats": _stats_dict(stats),
            "download_url": f"/download/{job_id}",
            "message": "Organizing complete. You can download the zip.",
        }
    )


@app.get("/download/<job_id>")
def download(job_id: str):
    if not _safe_job_id(job_id):
        return jsonify({"error": "Invalid job id"}), 400

    zip_path = _jobs.pop(job_id, None)
    if zip_path is None or not zip_path.is_file():
        return (
            jsonify(
                {
                    "error": "Download link expired or already used. Run organizing again.",
                }
            ),
            404,
        )

    job_dir = WEB_UPLOAD_ROOT / job_id

    # Read zip into memory first, then delete files (avoids deleting before send completes)
    try:
        data = zip_path.read_bytes()
    except OSError as e:
        return jsonify({"error": f"Could not read zip: {e}"}), 500
    finally:
        shutil.rmtree(job_dir, ignore_errors=True)
        try:
            zip_path.unlink(missing_ok=True)
        except OSError:
            pass

    return Response(
        data,
        mimetype="application/zip",
        headers={
            "Content-Disposition": "attachment; filename=organized_files.zip",
        },
    )


@app.errorhandler(413)
def too_large(_e):
    return (
        jsonify(
            {
                "ok": False,
                "error": f"Upload too large. Maximum size is {MAX_UPLOAD_BYTES // (1024 * 1024)} MB total.",
            }
        ),
        413,
    )


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
