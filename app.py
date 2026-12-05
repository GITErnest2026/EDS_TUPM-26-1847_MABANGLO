from analysis.pipeline import run_pipeline
from flask import send_from_directory
from flask import Flask, render_template, redirect, url_for, request, flash
from flask_login import LoginManager, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from forms import RegisterForm, LoginForm, UpdateProfileForm
from models import db, User, Student
import os

app = Flask(__name__, instance_relative_config=True)
app.config['SECRET_KEY'] = 'my-secret-key'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(app.instance_path, 'app.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False


app.config['UPLOAD_FOLDER'] = os.path.join(app.root_path, 'static', 'uploads')

db.init_app(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


@app.route('/')
def home():
    return render_template('home.html', name="Gigabyte", section="BSECE 1st Year")

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/contact')
def contact():
    return render_template('contact.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    form = RegisterForm()
    if form.validate_on_submit():
        existing_user = User.query.filter_by(email=form.email.data).first()
        if existing_user:
            flash("Email already registered.")
            return redirect(url_for('register'))
            
        hashed_pw = generate_password_hash(form.password.data)
        
        user = User(email=form.email.data, password=hashed_pw, role=form.role.data)
        db.session.add(user)
        db.session.commit()
        flash("Registration successful! Please log in.")
        return redirect(url_for('login'))
    return render_template('register.html', form=form)

@app.route('/login', methods=['GET', 'POST'])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        if user and check_password_hash(user.password, form.password.data):
            login_user(user)
            return redirect(url_for('students'))
        else:
            flash("Invalid email or password.")
    return render_template('login.html', form=form)

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash("You have been logged out.")
    return redirect(url_for('home'))


@app.route('/students')
@login_required
def students():
    student_list = Student.query.order_by(Student.full_name).all()
    return render_template('students.html', students=student_list)

@app.route('/add-student', methods=['POST'])
@login_required
def add_student():
    
    if current_user.role != 'admin':
        flash("Permission denied: Only Admins can add students.")
        return redirect(url_for('students'))
        
    name = request.form['name']
    email = request.form['email']
    student = Student(full_name=name, email=email)
    db.session.add(student)
    db.session.commit()
    return redirect(url_for('students'))

@app.route('/delete-student/<int:id>')
@login_required
def delete_student(id):
    
    if current_user.role != 'admin':
        flash("Permission denied: Only Admins can delete students.")
        return redirect(url_for('students'))
        
    student = Student.query.get_or_404(id)
    db.session.delete(student)
    db.session.commit()
    return redirect(url_for('students'))

@app.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    form = UpdateProfileForm()
    if form.validate_on_submit():
        if form.picture.data:
            
            picture_file = secure_filename(form.picture.data.filename)
            picture_path = os.path.join(app.config['UPLOAD_FOLDER'], picture_file)
            form.picture.data.save(picture_path)
            
            
            current_user.image_file = picture_file
            
        if form.display_name.data:
            current_user.display_name = form.display_name.data
            
        db.session.commit()
        flash("Your profile has been updated!")
        return redirect(url_for('profile'))
        
    
    elif request.method == 'GET':
        form.display_name.data = current_user.display_name
        
    
    image_file = current_user.image_file if current_user.image_file else 'default.jpg'
    return render_template('profile.html', form=form, image_file=image_file)

@app.route('/dashboard', methods=['GET', 'POST'])
@login_required  
def dashboard():
    stats = None
    if request.method == 'POST':
        
        stats = run_pipeline() 
        flash('Analysis completed successfully!', 'success')
        
    return render_template('dashboard.html', stats=stats)

@app.route('/outputs/<path:filename>')
@login_required
def output_files(filename):
    
    return send_from_directory('outputs', filename)

if __name__ == '__main__':
    if not os.path.exists(os.path.join(app.instance_path, 'app.db')):
        os.makedirs(app.instance_path, exist_ok=True)
        with app.app_context():
            db.create_all()
    app.run(debug=True)