import logging
import re
from urllib.parse import quote


_BOT_URL_TOKEN = re.compile(
    r"(api\.telegram\.org/bot)\d+(?::|%3a)[\w-]+",
    re.IGNORECASE | re.ASCII,
)


class TelegramLogFormatter(logging.Formatter):
    def __init__(self, token: str | None):
        super().__init__(
            "%(asctime)s [%(levelname)s] %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
        self.token = token

    def format(self, record: logging.LogRecord) -> str:
        message = _BOT_URL_TOKEN.sub(r"\1[REDACTED]", super().format(record))
        if self.token:
            message = message.replace(self.token, "[REDACTED]")
            message = message.replace(quote(self.token, safe=""), "[REDACTED]")
        return message


def configure_logging(token: str | None) -> None:
    handler = logging.StreamHandler()
    handler.setFormatter(TelegramLogFormatter(token))
    logging.basicConfig(level=logging.INFO, handlers=[handler], force=True)
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("httpcore").setLevel(logging.WARNING)
