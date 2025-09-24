from datetime import datetime
from flask import Blueprint, render_template, flash
from flask_login import login_required, current_user
from ..models import Loan, Book, User


reports_bp = Blueprint("reports", __name__)


@reports_bp.route("/reports")
@login_required
def reports():
	if not current_user.is_admin():
		flash("Admin access required", "warning")
		return render_template("reports.html", metrics={}, overdue=[])
	overdue = Loan.query.filter(Loan.returned_at.is_(None), Loan.due_at < datetime.utcnow()).all()
	metrics = {
		"overdue_count": len(overdue),
	}
	return render_template("reports.html", metrics=metrics, overdue=overdue)

@reports_bp.route("/master-lists")
@login_required
def master_lists():
    if not current_user.is_admin():
        flash("Admin access required", "warning")
        return render_template("dashboard/main_menu.html")
    return render_template("reports/master_lists.html")

@reports_bp.route("/books-list")
@login_required
def books_list():
    if not current_user.is_admin():
        flash("Admin access required", "warning")
        return render_template("dashboard/main_menu.html")
    books = Book.query.all()
    return render_template("reports/books_list.html", books=books)

@reports_bp.route("/memberships")
@login_required
def memberships():
    if not current_user.is_admin():
        flash("Admin access required", "warning")
        return render_template("dashboard/main_menu.html")
    users = User.query.filter_by(is_admin=False).all()
    return render_template("reports/memberships.html", users=users)

@reports_bp.route("/issue-requests")
@login_required
def issue_requests():
    if not current_user.is_admin():
        flash("Admin access required", "warning")
        return render_template("dashboard/main_menu.html")
    loans = Loan.query.filter_by(status="pending").all()
    return render_template("reports/issue_requests.html", loans=loans)

@reports_bp.route("/overdue-returns")
@login_required
def overdue_returns():
    if not current_user.is_admin():
        flash("Admin access required", "warning")
        return render_template("dashboard/main_menu.html")
    overdue = Loan.query.filter(Loan.returned_at.is_(None), Loan.due_at < datetime.utcnow()).all()
    return render_template("reports/overdue_returns.html", loans=overdue)
