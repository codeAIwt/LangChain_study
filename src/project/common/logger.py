import logging
import sys


LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

def setup_logging():
    logging.basicConfig(
        level=logging.INFO, 
        format=LOG_FORMAT,
        handlers=[
            logging.StreamHandler(sys.stdout),
            # logging.FileHandler("app.log", encoding="utf-8"),
        ],
    )
logger = logging.getLogger("personal_chief")
