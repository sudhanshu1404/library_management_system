from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from .. import db
from ..forms import RegisterForm, LoginForm
from ..models import User, UserRole


auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/")
def index():
	return render_template("index.html")


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
	if current_user.is_authenticated:
		return redirect(url_for("user.dashboard"))
	form = RegisterForm()
	if form.validate_on_submit():
		existing = User.query.filter_by(email=form.email.data.lower()).first()
		if existing:
			flash("Email already registered", "warning")
			return redirect(url_for("auth.login"))
		user = User(name=form.name.data.strip(), email=form.email.data.lower(), role=UserRole.MEMBER)
		user.set_password(form.password.data)
		db.session.add(user)
		db.session.commit()
		flash("Registration successful. Please log in.", "success")
		return redirect(url_for("auth.login"))
	return render_template("auth/register.html", form=form)


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
	if current_user.is_authenticated:
		return redirect(url_for("user.dashboard"))
	form = LoginForm()
	if form.validate_on_submit():
		user = User.query.filter_by(email=form.email.data.lower()).first()
		if user and user.check_password(form.password.data):
			login_user(user, remember=form.remember.data)
			flash("Logged in successfully", "success")
			next_url = request.args.get("next")
			return redirect(next_url or (url_for("admin.dashboard") if user.is_admin() else url_for("user.dashboard")))
		flash("Invalid credentials", "danger")
	return render_template("auth/login.html", form=form)


@auth_bp.route("/logout")
@login_required
def logout():
	logout_user()
	flash("You have been logged out.", "info")
	return redirect(url_for("auth.login"))
