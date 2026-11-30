import logging
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

LOG_DIR = BASE_DIR / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)

LOG_FILE = LOG_DIR / "requests.log"

# The logger is global and set 
# at server launch :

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
    """Log end of service

    Logs the termination of the service.
    """
    logger.info("STOPPED")

def log_request(data:dict[str, any]):
    """Log received JSON request

    Args:
        data (dict): The JSON data received.

    """
    logger.info("REQUEST: %s", data)

def log_response(data:dict[str, any]):
    """Log sent JSON response

    Args:
        data (dict): The JSON data sent.

    """
    logger.info("RESPONSE: %s", data)

def log_error(message:str):
    """Log an error message

    Args:
        message (str): The error message to log.

    """
    logger.error(message)
