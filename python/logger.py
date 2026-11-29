import logging
from pathlib import Path

# Dossier du backend Python
BASE_DIR = Path(__file__).resolve().parent

# Dossier des logs
LOG_DIR = BASE_DIR / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)

LOG_FILE = LOG_DIR / "requests.log"

logger = logging.getLogger("nvim_llm")

logger.setLevel(logging.DEBUG)

if not logger.handlers:

    handler = logging.FileHandler(
        LOG_FILE,
        encoding="utf-8"
    )

    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )

    handler.setFormatter(formatter)

    logger.addHandler(handler)

    logger.propagate = False

    logger.info("STARTED")

def log_stop():
    """Log end of service"""
    logger.info(
        "STOPPED"
    )

def log_request(data):
    """Log received JSON request."""

    logger.info(
        "REQUEST: %s",
        data
    )

def log_response(data):
    """Log sent JSON response."""

    logger.info(
        "RESPONSE: %s",
        data
    )


def log_error(message):
    """Log an error message."""

    logger.error(message)

