from datetime import timedelta
from flask import Flask, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from sqlalchemy import text


db = SQLAlchemy()
login_manager = LoginManager()
login_manager.login_view = "auth.login"


def create_app():
	app = Flask(__name__, template_folder="templates", static_folder="static")
	app.config.from_object("config.Config")

	db.init_app(app)
	login_manager.init_app(app)

	from .models import User  # noqa: F401

	@login_manager.user_loader
	def load_user(user_id):
		return User.query.get(int(user_id))

	# Blueprints
	from .routes.auth import auth_bp
	from .routes.books import books_bp
	from .routes.admin import admin_bp
	from .routes.user import user_bp
	from .routes.reports import reports_bp
	from .routes import root_actions_bp
	from .routes.dashboard import dashboard

	app.register_blueprint(auth_bp)
	app.register_blueprint(books_bp)
	app.register_blueprint(admin_bp)
	app.register_blueprint(user_bp)
	app.register_blueprint(reports_bp)
	app.register_blueprint(root_actions_bp)
	app.register_blueprint(dashboard, url_prefix='/dashboard')

	from .utils import register_template_filters
	register_template_filters(app)

	with app.app_context():
		db.create_all()

			# Lightweight startup migration: ensure new nullable columns exist in SQLite
			# Add books.category_code if missing to avoid OperationalError on SELECT
		try:
			result = db.session.execute(text("PRAGMA table_info(books)"))
			columns = {row[1] for row in result.fetchall()}  # row[1] is column name
			if "category_code" not in columns:
				db.session.execute(text("ALTER TABLE books ADD COLUMN category_code VARCHAR(50) NULL"))
				db.session.commit()
			if "code_no" not in columns:
				db.session.execute(text("ALTER TABLE books ADD COLUMN code_no VARCHAR(20) NULL"))
				db.session.commit()
		except Exception:
			# Do not block app startup if PRAGMA/ALTER fails; continue
			pass

	# Session lifetime (remember me)
	days = app.config.get("REMEMBER_COOKIE_DURATION_DAYS", 14)
	app.permanent_session_lifetime = timedelta(days=days)

	return app
