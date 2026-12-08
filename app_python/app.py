import os
import logging
from socket import gethostname
import platform as pl
import datetime as dt
import importlib
from zoneinfo import ZoneInfo
from flask import Flask, request, jsonify, abort, send_from_directory
from pathlib import Path

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent
# Logger settings
LOG_FORMAT = "%(asctime)-15s %(levelname)s %(message)s"
logging.basicConfig(format=LOG_FORMAT, level=logging.INFO)
logger = logging.getLogger(__name__)


# Application instance
app = Flask(__name__)


def get_uptime_seconds():
    """Return system uptime in seconds"""

    tz = ZoneInfo(os.getenv("TIMEZONE")) if os.getenv("TIMEZONE") else dt.timezone.utc

    try:
        timedelta = dt.datetime.now(tz) - dt.datetime.fromisoformat(
            os.getenv("START_TIME")
        )
        return timedelta.seconds

    except Exception as e:
        logger.error(f"Could not read uptime: {e}")
        abort(500)


def get_uptime_human(uptime_secs: int):
    """Return system uptime in human-readable format"""

    data = []
    # calculate spent hours
    hours = uptime_secs // 3600
    data.append(f"{hours} hours" if hours > 1 else f"{hours} hour")

    # calculate spent minutes
    mins = (uptime_secs - hours * 3600) // 60
    data.append(f"{mins} minutes" if mins > 1 else f"{mins} minute")

    # add left seconds
    secs = uptime_secs - (hours * 3600 + mins * 60)
    data.append(f"{secs} seconds")

    return ", ".join(data)


@app.route("/", methods=["GET"])
def get_info():
    """Returns the host runtime info"""

    tz = ZoneInfo(os.getenv("TIMEZONE")) if os.getenv("TIMEZONE") else dt.timezone.utc

    uptime_seconds = get_uptime_seconds()

    response_data = {
        "service": {
            "name": "My App",
            "version": "0.0.1",
            "description": "Simple web-application with two endpoints",
            "framework": f"Flask {importlib.metadata.version("flask")}",
        },
        "system": {
            "hostname": gethostname(),
            "platform": pl.system(),
            "platform_version": pl.platform().removeprefix("Linux-"),
            "architecture": pl.machine(),
            "cpu_count": os.cpu_count(),
            "python_version": pl.python_version(),
        },
        "runtime": {
            "uptime_seconds": uptime_seconds,
            "uptime_human": get_uptime_human(uptime_seconds),
            "current_time": dt.datetime.now(tz).isoformat(timespec="seconds"),
            "timezone": str(tz),
        },
        "request": {
            "client_ip": request.remote_addr,
            "user_agent": request.headers.get("User-Agent"),
            "method": request.method,
            "path": request.path,
        },
        "endpoints": [
            {
                "path": "/",
                "method": "GET",
                "description": "Getting full system information",
            },
            {
                "path": "/health",
                "method": "GET",
                "description": "Getting a health check status",
            },
        ],
    }
    return jsonify(response_data)


@app.route("/health", methods=["GET"])
def get_health():
    """Return a health check status"""

    tz = ZoneInfo(os.getenv("TIMEZONE")) if os.getenv("TIMEZONE") else dt.timezone.utc

    response_data = {
        "status": "healthy",
        "timestamp": dt.datetime.now(tz).isoformat(timespec="seconds"),
        "uptime_seconds": get_uptime_seconds(),
    }
    return jsonify(response_data)


@app.route("/favicon.ico", methods=["GET"])
def favicon():
    return send_from_directory(
        os.path.join(app.root_path, "static"),
        "favicon.ico",
        mimetype="image/vnd.microsoft.icon",
    )


@app.errorhandler(404)
def handle_404_error(e):
    """Return JSON instead of HTML for 404 errors."""

    return {
        "success": False,
        "error": e.name,
        "message": e.description,
    }, 404


@app.errorhandler(500)
def handle_500_error(e):
    """Return JSON instead of HTML for 500 errors."""

    return {
        "success": False,
        "error": e.name,
        "message": e.description,
    }, 500


if __name__ == "__main__":

    import dotenv

    dotenv.load_dotenv(BASE_DIR / ".env")

    is_debug = os.getenv("DEBUG", "False").lower() == "true"
    tz_name = (
        ZoneInfo(os.getenv("TIMEZONE")) if os.getenv("TIMEZONE") else dt.timezone.utc
    )

    os.environ["START_TIME"] = dt.datetime.now(tz_name).isoformat(timespec="seconds")

    app.run(
        debug=is_debug,
        host=os.getenv("HOST", "0.0.0.0"),
        port=int(os.getenv("PORT", 8080)),
    )
