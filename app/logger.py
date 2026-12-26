import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path
from app.config import settings


# Create logs directory
LOG_DIR = Path("logs")
LOG_DIR.mkdir(exist_ok=True)


# Configure logging format
LOG_FORMAT = (
    "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)

DATE_FORMAT = "%Y-%m-%d %H:%M:%S"


# Select logging level based on application environment
LOG_LEVELS = {
    "development": logging.DEBUG,
    "testing": logging.WARNING,
    "production": logging.INFO
}

LOG_LEVEL = LOG_LEVELS[settings.APP_ENV]


# Configure logging
logging.basicConfig(
    level=LOG_LEVEL,
    format=LOG_FORMAT,
    datefmt=DATE_FORMAT,
    handlers=[
        logging.StreamHandler(),
        RotatingFileHandler(
    LOG_DIR / "app.log",
    maxBytes=5 * 1024 * 1024,
    backupCount=3,
    encoding="utf-8"
)
    ],
    force=True
)


# Create application logger
logger = logging.getLogger("sales_analytics_api")