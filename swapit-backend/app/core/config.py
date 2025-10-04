import os

class Settings:
    PROJECT_NAME: str = "Swapit Backend"
    API_V1_STR: str = "/api/v1"

    # Database settings for SQLite
    SQLALCHEMY_DATABASE_URL: str = "sqlite:///./sql_app.db"

    SECRET_KEY: str = os.getenv("SECRET_KEY", "your-secret-key") # TODO: Change this in production

settings = Settings()


