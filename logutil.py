import datetime
import logging
import os
import sys
import time

sys.path.append(os.path.join(os.path.dirname(__file__)))
from dotenv import load_dotenv
load_dotenv()

logger = logging.getLogger("execution_log")
LOG_LEVEL = {
    "debug": logging.DEBUG,
    "info": logging.INFO,
    "warning": logging.WARNING,
    "error": logging.ERROR,
}
if not logger.handlers:
    logFormatter = logging.Formatter(
        "%(asctime)s [%(threadName)-12.12s] [%(levelname)-5.5s]  %(message)s"
    )
    level = os.getenv("LOG_LEVEL", "").lower()

    fileHandler = logging.FileHandler("./execution_log.txt", mode="a")
    fileHandler.setFormatter(logFormatter)
    logger.addHandler(fileHandler)

    logger.setLevel(LOG_LEVEL[level])
    ch = logging.StreamHandler()
    ch.setLevel(LOG_LEVEL[level])
    logger.addHandler(ch)


class DefaultFormatter(logging.Formatter):
    short_level_names = {
        logging.FATAL: "ftl",
        logging.ERROR: "err",
        logging.WARN: "wrn",
        logging.INFO: "inf",
        logging.DEBUG: "dbg",
    }
    format_string = (
        "%(filename)2s:%(lineno)2s %(funcName)20s() %(levelshortname)2ls -al"
        "s: %(message)s"
    )

    def __init__(self):
        logging.Formatter.__init__(self, DefaultFormatter.format_string)
        self._start = time.time()

    def formatTime(self, record, datefmt=None):
        ct = record.created - self._start
        dt = datetime.datetime.utcfromtimestamp(ct)
        return dt.strftime("%M:%S.%f")[:-3]  # omit useconds, leave mseconds

    def format(self, record):
        record.levelshortname = DefaultFormatter.short_level_names.get(
            record.levelno, "l%s" % record.levelno
        )
        return logging.Formatter.format(self, record)
