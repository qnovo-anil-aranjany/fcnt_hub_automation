import logging
from pathlib import Path
from dotenv import load_dotenv
import os


class Logger:
    _logger = None

    @classmethod
    def initialize(cls):
        if cls._logger is None:
            load_dotenv()

            log_level = os.getenv("LOG_LEVEL", "INFO").upper()

            if log_level == "OFF":
                logging.disable(logging.CRITICAL)
                return None

            logging.disable(logging.NOTSET)

            level = getattr(logging, log_level, logging.INFO)

        if cls._logger is None:
            log_dir = Path("logs")
            log_dir.mkdir(exist_ok=True)

            logger = logging.getLogger("usb_hub")
            logger.setLevel(level)

            formatter = logging.Formatter(
                "\n %(asctime)s | %(message)s"
            )

            file_handler = logging.FileHandler(
                log_dir / "usb_hub.log",
                encoding="utf-8"
            )
            file_handler.setFormatter(formatter)

            console_handler = logging.StreamHandler()
            console_handler.setFormatter(formatter)

            logger.addHandler(file_handler)
            logger.addHandler(console_handler)

            cls._logger = logger

        return cls._logger

    @classmethod
    def get_logger(cls):
        if cls._logger is None:
            cls.initialize()
        return cls._logger