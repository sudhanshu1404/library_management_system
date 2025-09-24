from datetime import timedelta
from flask import Blueprint, redirect, url_for, flash
from flask_login import login_required, current_user
from .. import db
from ..models import Book, Loan


user_bp = Blueprint("user", __name__, url_prefix="/user")


@user_bp.route("/dashboard")
@login_required
def dashboard():
	try:
		loans = Loan.query.filter_by(user_id=current_user.id).order_by(Loan.issued_at.desc()).all()
		return_url = url_for("user.dashboard")
		return __import__("flask").render_template("dashboard/user.html", loans=loans, return_url=return_url)
	except Exception as e:
		flash(f"An error occurred: {str(e)}", "danger")
		return redirect(url_for("auth.login"))


@user_bp.route("/borrow/<int:book_id>")
@login_required
def borrow(book_id: int):
	book = Book.query.get_or_404(book_id)
	if not book.is_available():
		flash("Book is not available to borrow.", "warning")
		return redirect(url_for("books.list_books"))
	# Check existing open loan for this user/book
	existing = Loan.query.filter_by(user_id=current_user.id, book_id=book.id, returned_at=None).first()
	if existing:
		flash("You already borrowed this book.", "info")
		return redirect(url_for("user.dashboard"))
	loan = Loan(user_id=current_user.id, book_id=book.id, due_at=Loan.default_due_date(14))
	book.available_copies = max(0, book.available_copies - 1)
	db.session.add(loan)
	db.session.commit()
	flash("Book borrowed successfully.", "success")
	return redirect(url_for("user.dashboard"))


@user_bp.route("/return/<int:loan_id>")
@login_required
def return_book(loan_id: int):
	loan = Loan.query.get_or_404(loan_id)
	if loan.user_id != current_user.id and not current_user.is_admin():
		flash("Not authorized to return this loan.", "danger")
		return redirect(url_for("user.dashboard"))
	if loan.returned_at is not None:
		flash("This loan is already returned.", "info")
		return redirect(url_for("user.dashboard"))
	loan.mark_returned()
	loan.book.available_copies += 1
	db.session.commit()
	flash("Book returned. Thank you!", "success")
	return redirect(url_for("user.dashboard"))
