from datetime import datetime, timedelta
from enum import Enum
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin
from . import db


class UserRole(str, Enum):
	ADMIN = "admin"
	MEMBER = "member"


class User(UserMixin, db.Model):
	__tablename__ = "users"

	id = db.Column(db.Integer, primary_key=True)
	name = db.Column(db.String(120), nullable=False)
	email = db.Column(db.String(120), unique=True, nullable=False, index=True)
	password_hash = db.Column(db.String(256), nullable=False)
	role = db.Column(db.Enum(UserRole), default=UserRole.MEMBER, nullable=False)
	created_at = db.Column(db.DateTime, default=datetime.utcnow)

	loans = db.relationship("Loan", back_populates="user", cascade="all, delete-orphan")

	def set_password(self, password: str) -> None:
		self.password_hash = generate_password_hash(password)

	def check_password(self, password: str) -> bool:
		return check_password_hash(self.password_hash, password)

	def is_admin(self) -> bool:
		return self.role == UserRole.ADMIN


class BookCategory(str, Enum):
	SCIENCE = "SC"
	ECONOMICS = "EC"
	FICTION = "FC"
	CHILDREN = "CH"
	PERSONAL_DEVELOPMENT = "PD"


class Book(db.Model):
	__tablename__ = "books"

	id = db.Column(db.Integer, primary_key=True)
	title = db.Column(db.String(200), nullable=False, index=True)
	author = db.Column(db.String(200), nullable=False, index=True)
	category = db.Column(db.String(120), nullable=True, index=True)
	category_code = db.Column(db.Enum(BookCategory), nullable=True)
	code_no = db.Column(db.String(20), nullable=True)
	isbn = db.Column(db.String(32), unique=True, nullable=False, index=True)
	total_copies = db.Column(db.Integer, nullable=False, default=1)
	available_copies = db.Column(db.Integer, nullable=False, default=1)
	created_at = db.Column(db.DateTime, default=datetime.utcnow)

	loans = db.relationship("Loan", back_populates="book", cascade="all, delete-orphan")

	def is_available(self) -> bool:
		return self.available_copies > 0


class LoanStatus(str, Enum):
	ISSUED = "issued"
	RETURNED = "returned"
	OVERDUE = "overdue"


class Loan(db.Model):
	__tablename__ = "loans"

	id = db.Column(db.Integer, primary_key=True)
	user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
	book_id = db.Column(db.Integer, db.ForeignKey("books.id"), nullable=False, index=True)
	issued_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
	due_at = db.Column(db.DateTime, nullable=False)
	returned_at = db.Column(db.DateTime, nullable=True)
	status = db.Column(db.Enum(LoanStatus), default=LoanStatus.ISSUED, nullable=False)

	user = db.relationship("User", back_populates="loans")
	book = db.relationship("Book", back_populates="loans")

	__table_args__ = (
		db.UniqueConstraint("user_id", "book_id", "returned_at", name="uq_user_book_open_loan"),
	)

	@staticmethod
	def default_due_date(days: int = 14) -> datetime:
		return datetime.utcnow() + timedelta(days=days)

	def mark_returned(self) -> None:
		self.returned_at = datetime.utcnow()
		self.status = LoanStatus.RETURNED

	def is_overdue(self) -> bool:
		return self.returned_at is None and datetime.utcnow() > self.due_at
