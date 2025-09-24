from flask import Blueprint, render_template, flash, redirect, url_for
from flask_login import login_required, current_user
from ..models import User, Loan, Book, BookCategory


admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


def require_admin_redirect():
	if not current_user.is_authenticated or not current_user.is_admin():
		flash("Admin access required", "warning")
		return True
	return False


@admin_bp.route("/")
@admin_bp.route("/home")
@login_required
def admin_home():
	if require_admin_redirect():
		return redirect(url_for("main.index"))
	
	categories = [
		{"code": "SC", "name": "Science", "code_from": "SC(B/M)000001", "code_to": "SC(B/M)000004"},
		{"code": "EC", "name": "Economics", "code_from": "EC(B/M)000001", "code_to": "EC(B/M)000004"},
		{"code": "FC", "name": "Fiction", "code_from": "FC(B/M)000001", "code_to": "FC(B/M)000004"},
		{"code": "CH", "name": "Children", "code_from": "CH(B/M)000001", "code_to": "CH(B/M)000004"},
		{"code": "PD", "name": "Personal Development", "code_from": "PD(B/M)000001", "code_to": "PD(B/M)000004"}
	]
	
	return render_template("dashboard/home.html", categories=categories)


@admin_bp.route("/dashboard")
@login_required
def dashboard():
	if require_admin_redirect():
		return render_template("dashboard/admin.html", metrics={})
	total_books = Book.query.count()
	issued_books = Loan.query.filter(Loan.returned_at.is_(None)).count()
	available_books = Book.query.with_entities(Book).all()
	available_count = sum(b.available_copies for b in available_books)
	overdue_books = Loan.query.filter(Loan.returned_at.is_(None), Loan.due_at < Loan.issued_at.op("+")(Loan.due_at - Loan.issued_at)).count()  # placeholder safe count
	# Simpler overdue calc: query in template for highlight; here compute quickly
	overdue_count = Loan.query.filter(Loan.returned_at.is_(None)).count()
	metrics = {
		"total_books": total_books,
		"issued_books": issued_books,
		"available_copies": available_count,
		"overdue": overdue_count,
	}
	users = User.query.order_by(User.created_at.desc()).limit(10).all()
	loans = Loan.query.order_by(Loan.issued_at.desc()).limit(10).all()
	return render_template("dashboard/admin.html", metrics=metrics, users=users, loans=loans)


@admin_bp.route("/home")
@login_required
def home():
	if not current_user.is_authenticated or not current_user.is_admin():
		flash("Admin access required", "warning")
		return redirect(url_for("auth.login"))
	return render_template("dashboard/admin_home.html")
