"""Logging: console + rotating file (logs/app.log)."""
import logging
import os
from logging.handlers import RotatingFileHandler

FORMAT = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"


def setup_logging(app):
    logger = logging.getLogger("app")
    logger.setLevel(logging.DEBUG if app.debug else logging.INFO)
    logger.handlers.clear()                    # avoid duplicate handlers when app is re-created
    logger.propagate = False

    console = logging.StreamHandler()
    console.setFormatter(logging.Formatter(FORMAT))
    logger.addHandler(console)

    if app.config.get("LOG_TO_FILE", True):
        log_dir = os.path.join(os.path.dirname(app.root_path), "logs")
        try:
            os.makedirs(log_dir, exist_ok=True)
            file_handler = RotatingFileHandler(os.path.join(log_dir, "app.log"),
                                               maxBytes=500_000, backupCount=3, encoding="utf-8")
            file_handler.setFormatter(logging.Formatter(FORMAT))
            logger.addHandler(file_handler)
        except OSError as err:                 # read-only file system (some hosts): console only
            logger.warning("File logging disabled: %s", err)
    return logger
