from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, IntegerField, BooleanField, SelectField, DateTimeLocalField
from wtforms.validators import DataRequired, Email, EqualTo, Length, NumberRange, Optional
from datetime import datetime, timedelta


class RegisterForm(FlaskForm):
	name = StringField("Name", validators=[DataRequired(), Length(max=120)])
	email = StringField("Email", validators=[DataRequired(), Email(), Length(max=120)])
	password = PasswordField("Password", validators=[DataRequired(), Length(min=6, max=128)])
	confirm = PasswordField("Confirm Password", validators=[DataRequired(), EqualTo("password")])
	submit = SubmitField("Register")


class LoginForm(FlaskForm):
	email = StringField("Email", validators=[DataRequired(), Email(), Length(max=120)])
	password = PasswordField("Password", validators=[DataRequired()])
	remember = BooleanField("Remember me")
	submit = SubmitField("Login")


class BookForm(FlaskForm):
	title = StringField("Title", validators=[DataRequired(), Length(max=200)])
	author = StringField("Author", validators=[DataRequired(), Length(max=200)])
	category = StringField("Category", validators=[Optional(), Length(max=120)])
	isbn = StringField("ISBN", validators=[DataRequired(), Length(max=32)])
	total_copies = IntegerField("Total Copies", validators=[DataRequired(), NumberRange(min=1, max=10000)])
	submit = SubmitField("Save")


class BookIssueForm(FlaskForm):
    book_id = SelectField("Enter Book Name", validators=[DataRequired()], coerce=int)
    user_id = SelectField("Enter Author", validators=[DataRequired()], coerce=int)
    issue_date = DateTimeLocalField("Issue Date & Time", format="%Y-%m-%dT%H:%M", validators=[DataRequired()], default=datetime.utcnow)
    return_date = DateTimeLocalField("Due Date & Time", format="%Y-%m-%dT%H:%M", validators=[DataRequired()], default=lambda: datetime.utcnow() + timedelta(days=14))
    submit = SubmitField("Confirm")
