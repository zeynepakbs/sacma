
from pathlib import Path
import os

from dotenv import load_dotenv


# --------------------------------------------------
# PROJECT ROOT
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent


# --------------------------------------------------
# ENVIRONMENT
# --------------------------------------------------

ENV_FILE = BASE_DIR / ".env"
load_dotenv(ENV_FILE)


# --------------------------------------------------
# AI PROVIDERS
# --------------------------------------------------

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
TTS_API_KEY = os.getenv("TTS_API_KEY", "")
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY", "")


# --------------------------------------------------
# APPLICATION
# --------------------------------------------------

APP_NAME = "ChronosAI"
APP_VERSION = "1.0.0"
APP_AUTHOR = "ChronosAI"


# --------------------------------------------------
# DATABASE
# --------------------------------------------------

STORAGE_DIR = BASE_DIR / "storage"
DATABASE_DIR = STORAGE_DIR
DATABASE_PATH = DATABASE_DIR / "chronosai.db"
DATABASE_URL = f"sqlite:///{DATABASE_PATH.as_posix()}"


# --------------------------------------------------
# PROJECT STORAGE
# --------------------------------------------------

PROJECTS_DIR = STORAGE_DIR / "projects"
LOGS_DIR = STORAGE_DIR / "logs"


# --------------------------------------------------
# LANGUAGE SETTINGS
# --------------------------------------------------

DEFAULT_LANGUAGE = "tr"

SUPPORTED_LANGUAGES = {
    "tr": "Türkçe",
    "en": "English",
}


# --------------------------------------------------
# CONTENT SETTINGS
# --------------------------------------------------

SUPPORTED_SCRIPT_LENGTHS = {
    "short": "Short Form",
    "long": "Long Form",
}


# --------------------------------------------------
# DIRECTORY INITIALIZATION
# --------------------------------------------------

def initialize_directories() -> None:
    """
    Creates the application's required storage directories.
    """

    directories = [
        STORAGE_DIR,
        PROJECTS_DIR,
        LOGS_DIR,
    ]

    for directory in directories:
        directory.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# APPLICATION INITIALIZATION
# --------------------------------------------------

def initialize_config() -> None:
    """
    Initializes application configuration and directories.
    """

    initialize_directories()
