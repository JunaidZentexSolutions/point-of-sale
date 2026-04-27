# core/config.py
class Settings:
    SECRET_KEY = "your-secret-key-change-this-123456789"
    ALGORITHM = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24 * 7  # 7 days

settings = Settings()