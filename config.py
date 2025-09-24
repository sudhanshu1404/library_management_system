import os


class Config:
	SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-key-change-me")
	SQLALCHEMY_DATABASE_URI = os.environ.get(
		"DATABASE_URL", f"sqlite:///{os.path.join(os.getcwd(), 'library.db')}"
	)
	SQLALCHEMY_TRACK_MODIFICATIONS = False
	REMEMBER_COOKIE_DURATION_DAYS = int(os.environ.get("REMEMBER_COOKIE_DAYS", "14"))
