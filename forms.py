from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, SelectField, FileField
from wtforms.validators import InputRequired, Email, Length, ValidationError
from flask_wtf.file import FileAllowed

class RegisterForm(FlaskForm):
    email = StringField('Email', description="person@tup.edu.ph", validators=[InputRequired(), Email(), Length(max=50)])
    password = PasswordField('Password', validators=[InputRequired(), Length(min=4)])
    
    role = SelectField('Role', choices=[('viewer', 'Viewer'), ('admin', 'Admin')], validators=[InputRequired()])
    submit = SubmitField('Register')

class LoginForm(FlaskForm):
    email = StringField('Email', description="person@tup.edu.ph", validators=[InputRequired(), Email()])
    password = PasswordField('Password', validators=[InputRequired()])
    submit = SubmitField('Login')


class UpdateProfileForm(FlaskForm):
    display_name = StringField('Display Name', validators=[Length(max=100)])
    picture = FileField('Update Profile Picture', validators=[FileAllowed(['jpg', 'png', 'jpeg'])])
    submit = SubmitField('Update')