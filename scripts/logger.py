"""Simple logging wrapper"""
import logging


def setup_logging():
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
        datefmt="%Y-%m-%dT%H:%M:%SZ",
    )
    logging.getLogger("requests").setLevel(logging.WARNING)


def info(msg: str, *args, **kwargs):
    logging.info(msg, *args, **kwargs)


def error(msg: str, *args, **kwargs):
    logging.error(msg, *args, **kwargs)


def warn(msg: str, *args, **kwargs):
    logging.warning(msg, *args, **kwargs)
