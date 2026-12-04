import logging
import subprocess
import sys
from urllib.parse import quote

from bot.utils.logging import TelegramLogFormatter


def test_redacts_credentials_in_message_and_traceback():
    token = "123456:example-token"
    formatted_token = quote(token, safe="")
    try:
        raise RuntimeError(f"request failed for bot {token}")
    except RuntimeError:
        record = logging.LogRecord(
            "httpx", logging.ERROR, __file__, 1,
            "GET https://api.telegram.org/bot%s/getUpdates",
            (formatted_token,), sys.exc_info(),
        )

    message = TelegramLogFormatter(token).format(record)

    assert token not in message
    assert formatted_token not in message
    assert "https://api.telegram.org/bot[REDACTED]/getUpdates" in message
    assert "RuntimeError: request failed for bot [REDACTED]" in message


def test_redacts_a_telegram_url_without_configured_token():
    record = logging.LogRecord(
        "telegram", logging.WARNING, __file__, 1,
        "Request failed: https://api.telegram.org/bot654321:another-token/getMe",
        (), None,
    )

    message = TelegramLogFormatter(None).format(record)

    assert "another-token" not in message
    assert "Request failed: https://api.telegram.org/bot[REDACTED]/getMe" in message


def test_configured_logging_suppresses_request_urls_and_sanitizes_errors():
    result = subprocess.run(
        [sys.executable, "-c", """
import logging
from bot.utils.logging import configure_logging

configure_logging("123456:example-token")
logging.getLogger("httpx").info("routine request")
logging.getLogger("httpcore").info("routine transport event")
logging.getLogger("telegram").error(
    "Request failed: https://api.telegram.org/bot123456:example-token/getUpdates"
)
"""],
        capture_output=True,
        text=True,
        check=True,
    )

    assert "routine request" not in result.stderr
    assert "routine transport event" not in result.stderr
    assert "example-token" not in result.stderr
    assert "https://api.telegram.org/bot[REDACTED]/getUpdates" in result.stderr
