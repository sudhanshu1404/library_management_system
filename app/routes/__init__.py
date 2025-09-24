from flask import Blueprint, redirect, url_for

root_actions_bp = Blueprint("root_actions", __name__)


@root_actions_bp.route("/borrow/<int:book_id>")
def borrow_redirect(book_id: int):
	return redirect(url_for("user.borrow", book_id=book_id))


@root_actions_bp.route("/return/<int:loan_id>")
def return_redirect(loan_id: int):
	return redirect(url_for("user.return_book", loan_id=loan_id))
