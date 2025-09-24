from flask import Blueprint, render_template, redirect, url_for
from flask_login import login_required, current_user
from ..models import User, Book, Loan

dashboard = Blueprint('dashboard', __name__)

@dashboard.route('/dashboard')
@login_required
def main_menu():
    return render_template('dashboard/main_menu.html')