import json
import logging

from autum.observability.logging import configure_frontend_logging, configure_logging


def test_backend_and_frontend_file_logging_with_levels(tmp_path):
    be_logger = configure_logging(
        level="DEBUG",
        log_format="json",
        log_dir=str(tmp_path),
        log_to_file=True,
        backup_count=7,
    )
    fe_logger = configure_frontend_logging(
        level="DEBUG",
        log_format="json",
        log_dir=str(tmp_path),
        log_to_file=True,
        backup_count=7,
    )

    be_logger.info("backend info event")
    be_logger.warning("backend warning event")
    be_logger.error("backend error event")

    fe_logger.warning("frontend warning event")
    fe_logger.error("frontend error event")
    fe_logger.critical("frontend critical event")

    for handler in logging.getLogger().handlers + fe_logger.handlers:
        handler.flush()

    backend_log = tmp_path / "backend.log"
    frontend_log = tmp_path / "frontend.log"

    assert backend_log.exists()
    assert frontend_log.exists()

    be_records = [json.loads(line) for line in backend_log.read_text(encoding="utf-8").splitlines() if line.strip()]
    fe_records = [json.loads(line) for line in frontend_log.read_text(encoding="utf-8").splitlines() if line.strip()]

    assert [r["level"] for r in be_records] == ["INFO", "WARNING", "ERROR"]
    assert [r["level"] for r in fe_records] == ["WARNING", "ERROR", "CRITICAL"]

    # Restore default stdout-only logging for remaining tests
    configure_logging(level="INFO", log_format="json")
    configure_frontend_logging(level="INFO", log_format="json", log_to_file=False)


def test_ingest_frontend_log_endpoint(client, tmp_path):
    fe_logger = configure_frontend_logging(
        level="DEBUG",
        log_format="json",
        log_dir=str(tmp_path),
        log_to_file=True,
    )

    res = client.post(
        "/logs/frontend",
        json={
            "level": "ERROR",
            "message": "Unhandled UI exception",
            "context": {"component": "ProfileView"},
            "url": "http://localhost:5173/profile",
            "client_timestamp": "2026-12-06T20:00:00Z",
        },
    )
    assert res.status_code == 202
    assert res.json() == {"status": "accepted"}

    res_warn = client.post(
        "/logs/frontend",
        json={"level": "WARN", "message": "Deprecated route accessed"},
    )
    assert res_warn.status_code == 202

    res_bad = client.post(
        "/logs/frontend",
        json={"level": "TRACE", "message": "Invalid level"},
    )
    assert res_bad.status_code == 422

    for handler in fe_logger.handlers:
        handler.flush()

    fe_records = [
        json.loads(line)
        for line in (tmp_path / "frontend.log").read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    assert len(fe_records) == 2
    assert fe_records[0]["level"] == "ERROR"
    assert fe_records[0]["message"] == "Unhandled UI exception"
    assert fe_records[0]["context"] == {"component": "ProfileView"}
    assert fe_records[1]["level"] == "WARNING"

    configure_frontend_logging(level="INFO", log_format="json", log_to_file=False)
