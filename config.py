class Config:
    SECRET_KEY = "supersecret"
    JWT_SECRET_KEY = "jwtsecret"
    SQLALCHEMY_DATABASE_URI = "sqlite:///database.db"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
