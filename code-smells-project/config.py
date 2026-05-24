import os


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-only-insecure-secret")
    DEBUG = os.environ.get("DEBUG", "false").lower() == "true"
    DB_PATH = os.environ.get("DB_PATH", "loja.db")
    JWT_EXP_HOURS = int(os.environ.get("JWT_EXP_HOURS", "2"))
    ALLOWED_ORIGINS = os.environ.get("ALLOWED_ORIGINS", "*")
    LOG_LEVEL = os.environ.get("LOG_LEVEL", "INFO")
