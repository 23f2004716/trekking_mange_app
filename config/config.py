import os

class Config:
    SECRET_KEY = "your-secret-key" 

    SQLALCHEMY_DATABASE_URI = "sqlite:///trekking.db"
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    JWT_SECRET_KEY = "jwt-secret-key"

    REDIS_URL = "redis://localhost:6379/0"