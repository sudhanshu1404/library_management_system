from . import db
from .models import User, UserRole, Book


def seed_all() -> None:
	admin_email = "admin@example.com"
	user_email = "user@example.com"

	if not User.query.filter_by(email=admin_email).first():
		admin = User(name="Admin", email=admin_email, role=UserRole.ADMIN)
		admin.set_password("Admin@123")
		db.session.add(admin)

	if not User.query.filter_by(email=user_email).first():
		user = User(name="User", email=user_email, role=UserRole.MEMBER)
		user.set_password("User@123")
		db.session.add(user)

	# Sample books
	books = [
		{"title": "Clean Code", "author": "Robert C. Martin", "category": "Software", "isbn": "9780132350884", "total_copies": 5},
		{"title": "The Pragmatic Programmer", "author": "Andrew Hunt", "category": "Software", "isbn": "9780201616224", "total_copies": 3},
		{"title": "Introduction to Algorithms", "author": "CLRS", "category": "CS", "isbn": "9780262033848", "total_copies": 2},
	]
	for b in books:
		if not Book.query.filter_by(isbn=b["isbn"]).first():
			book = Book(
				title=b["title"],
				author=b["author"],
				category=b.get("category"),
				isbn=b["isbn"],
				total_copies=b["total_copies"],
				available_copies=b["total_copies"],
			)
			db.session.add(book)

	db.session.commit()
