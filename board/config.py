import os


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-ad-board-key")
    SQLALCHEMY_DATABASE_URI = "sqlite:///board.db"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
