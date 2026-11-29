import logging
from pathlib import Path

# Dossier du backend Python
BASE_DIR = Path(__file__).resolve().parent

# Dossier des logs
LOG_DIR = BASE_DIR / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)

LOG_FILE = LOG_DIR / "requests.log"

# Logger dédié
logger = logging.getLogger("myplugin")

logger.setLevel(logging.DEBUG)

# Éviter les handlers en double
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

    # Empêcher la propagation vers le logger racine
    logger.propagate = False


def log_request(data):
    """Enregistrer une requête JSON reçue."""

    logger.info(
        "REQUEST: %s",
        data
    )


def log_response(data):
    """Enregistrer une réponse JSON envoyée."""

    logger.info(
        "RESPONSE: %s",
        data
    )


def log_error(message):
    """Enregistrer une erreur."""

    logger.error(message)


def log_exception(message):
    """Enregistrer une exception avec sa traceback."""

    logger.exception(message)
