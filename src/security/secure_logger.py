import logging
import sys
import os
from src.security.anonymizer import AnonymizerService

LOG_FILE = os.path.join("logs", "security_audit.log")

if not os.path.exists("logs"):
    os.makedirs("logs")

log_anonymizer = AnonymizerService()

class PIIMaskingFilter(logging.Filter):
    def filter(self, record):
        if isinstance(record.msg, str):
            record.msg = log_anonymizer.mask_pii(record.msg)
        return True


def get_secure_logger(name: str = "security_logger"):
    logger = logging.getLogger(name)

    if logger.handlers:
        return logger

    logger.setLevel(logging.INFO)
    file_handler = logging.FileHandler(LOG_FILE)
    file_handler.setLevel(logging.INFO)

    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)

    formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
    file_handler.setFormatter(formatter)
    console_handler.setFormatter(formatter)

    pii_filter = PIIMaskingFilter()
    file_handler.addFilter(pii_filter)
    console_handler.addFilter(pii_filter)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    return logger

security_logger = get_secure_logger()