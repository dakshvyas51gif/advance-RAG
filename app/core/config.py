import os 
from dotenv import load_dotenv
import logging
from logging.handlers import RotatingFileHandler , TimedRotatingFileHandler

load_dotenv()
Log_level = os.getenv("LOG_LEVEL", "INFO").upper()

class Config:
    LOG_LEVEL = Log_level
    logger = logging.getLogger("My_app")
    logger.setLevel(LOG_LEVEL)
    formatter = logging.Formatter("%(asctime)s - %(levelname)s - %(message)s")
    handler = RotatingFileHandler("app.log", maxBytes=1024*1024, backupCount=5)
    handler.setFormatter(formatter)
    logger.addHandler(handler)
    Time_handler = TimedRotatingFileHandler("app_timed.log", when="midnight", interval=1, backupCount=7)
    Time_handler.setFormatter(formatter)
    logger.addHandler(Time_handler)
    try:
        GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
    except Exception as e:
        logging.error("Error occurred while fetching GEMINI_API_KEY: %s", e)
    try:
        Model_URl = os.getenv("Model_URl")
    except Exception as e:
        logging.error("Error occurred while fetching Model_URl: %s", e)
    try:
        Db_URL = os.getenv("Db_URL")
    except Exception as e:
        logging.error("Error occurred while fetching Db_URL: %s", e)
A = Config()