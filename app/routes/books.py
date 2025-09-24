from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from .. import db
from ..models import Book, User, Loan
from ..forms import BookForm, BookIssueForm


books_bp = Blueprint("books", __name__, url_prefix="/books")


def require_admin():
	if not current_user.is_authenticated or not current_user.is_admin():
		flash("Admin access required", "warning")
		return False
	return True


@books_bp.route("/", methods=["GET"])  # supports /books and /books/
@books_bp.route("", methods=["GET"])  # list
@login_required
def list_books():
	q = request.args.get("q", "").strip()
	query = Book.query
	if q:
		like = f"%{q}%"
		query = query.filter((Book.title.ilike(like)) | (Book.author.ilike(like)) | (Book.category.ilike(like)))
	books = query.order_by(Book.title.asc()).all()
	return render_template("books/list.html", books=books, q=q)

@books_bp.route("/availability", methods=["GET", "POST"])
@login_required
def book_availability():
	is_available = None
	book = None
	if request.method == "POST":
		book_id = request.form.get("book_id")
		if book_id:
			book = Book.query.get(book_id)
			if book:
				is_available = book.is_available()
	books = Book.query.order_by(Book.title.asc()).all()
	return render_template("books/availability.html", books=books, is_available=is_available, book=book)

@books_bp.route("/transactions", methods=["GET"])
@login_required
def transactions():
	loans = Loan.query.order_by(Loan.issued_at.desc()).all()
	return render_template("books/transactions.html", loans=loans)

@books_bp.route("/issue", methods=["GET", "POST"])
@login_required
def issue_book():
	if not require_admin():
		return redirect(url_for("books.list_books"))
	
	form = BookIssueForm()
	form.book_id.choices = [(b.id, f"{b.title} by {b.author}") for b in Book.query.filter(Book.available_copies > 0).all()]
	form.user_id.choices = [(u.id, u.name) for u in User.query.filter_by(role="member").all()]
	
	if form.validate_on_submit():
		book = Book.query.get(form.book_id.data)
		if not book or not book.is_available():
			flash("Book is not available for issue", "danger")
			return redirect(url_for("books.issue_book"))
		
		loan = Loan(
			user_id=form.user_id.data,
			book_id=form.book_id.data,
			issued_at=form.issue_date.data,
			due_at=form.return_date.data
		)
		
		book.available_copies -= 1
		db.session.add(loan)
		db.session.commit()
		flash("Book issued successfully", "success")
		return redirect(url_for("books.list_books"))
	
	return render_template("books/issue.html", form=form)


@books_bp.route("/add", methods=["GET", "POST"])
@login_required
def add_book():
	if not require_admin():
		return redirect(url_for("books.list_books"))
	form = BookForm()
	if form.validate_on_submit():
		if Book.query.filter_by(isbn=form.isbn.data.strip()).first():
			flash("A book with this ISBN already exists.", "warning")
			return redirect(url_for("books.add_book"))
		book = Book(
			title=form.title.data.strip(),
			author=form.author.data.strip(),
			category=form.category.data.strip() if form.category.data else None,
			isbn=form.isbn.data.strip(),
			total_copies=form.total_copies.data,
			available_copies=form.total_copies.data,
		)
		db.session.add(book)
		db.session.commit()
		flash("Book added successfully", "success")
		return redirect(url_for("books.list_books"))
	return render_template("books/add.html", form=form)


@books_bp.route("/<int:book_id>/edit", methods=["GET", "POST"])
@login_required
def edit_book(book_id: int):
	if not require_admin():
		return redirect(url_for("books.list_books"))
	book = Book.query.get_or_404(book_id)
	form = BookForm(obj=book)
	if form.validate_on_submit():
		if form.isbn.data.strip() != book.isbn and Book.query.filter_by(isbn=form.isbn.data.strip()).first():
			flash("Another book with this ISBN exists.", "warning")
			return redirect(url_for("books.edit_book", book_id=book.id))
		book.title = form.title.data.strip()
		book.author = form.author.data.strip()
		book.category = form.category.data.strip() if form.category.data else None
		# Adjust available when total changes
		delta = form.total_copies.data - book.total_copies
		book.total_copies = form.total_copies.data
		book.available_copies = max(0, book.available_copies + delta)
		book.isbn = form.isbn.data.strip()
		db.session.commit()
		flash("Book updated", "success")
		return redirect(url_for("books.list_books"))
	return render_template("books/edit.html", form=form, book=book)


@books_bp.route("/<int:book_id>/delete", methods=["POST"]) 
@login_required
def delete_book(book_id: int):
	if not require_admin():
		return redirect(url_for("books.list_books"))
	book = Book.query.get_or_404(book_id)
	db.session.delete(book)
	db.session.commit()
	flash("Book deleted", "info")
	return redirect(url_for("books.list_books"))
