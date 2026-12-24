# HTTP errors carry the full URL: no credential in a query string may reach the logs.
import logging

import pytest
import requests

from quantsys.utils import RedactingFormatter

FMT = RedactingFormatter("%(levelname)s %(message)s")


@pytest.mark.parametrize("name", ["client_id", "client_secret", "api_key", "apikey", "refresh_token", "signature"])
def test_failed_request_is_redacted_message_and_traceback(name):
    resp = requests.Response()
    resp.status_code, resp.reason = 401, "Unauthorized"
    resp.url = f"https://venue.test/public/auth?grant_type=x&{name}=S3CR%2BET&series_id=DFF"
    try:
        resp.raise_for_status()
    except requests.HTTPError as e:
        rec = logging.getLogger("t").makeRecord("t", logging.ERROR, "f", 1, f"tick failed: {e}", (), __import__("sys").exc_info())
    out = FMT.format(rec)
    assert "Traceback" in out and "S3CR" not in out and out.count(f"{name}=<redacted>") == 2
    assert "series_id=DFF" in out and "401" in out


def test_connection_error_repr_is_redacted():
    msg = "Max retries exceeded with url: /auth?client_secret=S3CRET (Caused by X)"
    out = FMT.format(logging.LogRecord("t", logging.ERROR, "f", 1, "%s", (msg,), None))
    assert out == "ERROR Max retries exceeded with url: /auth?client_secret=<redacted> (Caused by X)"


def test_ordinary_lines_are_unchanged():
    msg = "tick 2026-12-24: rv_pred=6.7e-04 edge=-0.273 n_tokens=40"
    assert FMT.format(logging.LogRecord("t", logging.INFO, "f", 1, msg, (), None)) == f"INFO {msg}"


def test_setup_logging_uses_it(tmp_path, monkeypatch):
    from quantsys.utils import setup_logging
    root = logging.getLogger()
    monkeypatch.setattr(root, "handlers", [])
    level = root.level
    setup_logging(log_dir=str(tmp_path))
    try:
        assert len(root.handlers) == 2 and all(isinstance(h.formatter, RedactingFormatter) for h in root.handlers)
    finally:
        for h in root.handlers:
            h.close()
        root.setLevel(level)
