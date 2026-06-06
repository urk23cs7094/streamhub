# Flask app
from flask import Flask, render_template, request, redirect, flash, session
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
import os

app = Flask(__name__)

app.config['SECRET_KEY'] = 'sipproject'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['UPLOAD_FOLDER'] = 'static/uploads'

db = SQLAlchemy(app)

# =====================
# USER TABLE
# =====================

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True)
    password = db.Column(db.String(200))
    role = db.Column(db.String(20), default='user')

# =====================
# VIDEO TABLE
# =====================

class Video(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100))
    filename = db.Column(db.String(200))

# =====================
# CREATE DATABASE
# =====================

with app.app_context():
    db.create_all()

# =====================
# HOME PAGE
# =====================

@app.route('/')
def home():

    videos = Video.query.all()

    return render_template(
        'index.html',
        videos=videos
    )

# =====================
# REGISTER
# =====================

@app.route('/register', methods=['GET', 'POST'])
def register():

    if request.method == 'POST':

        username = request.form['username']
        password = request.form['password']

        existing_user = User.query.filter_by(
            username=username
        ).first()

        if existing_user:
            flash("Username already exists")
            return redirect('/register')

        hashed_password = generate_password_hash(password)

        role = "admin" if username == "admin" else "user"

        user = User(
            username=username,
            password=hashed_password,
            role=role
        )

        db.session.add(user)
        db.session.commit()

        flash("Registration Successful")

        return redirect('/login')

    return render_template('register.html')

# =====================
# LOGIN
# =====================

@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        username = request.form['username']
        password = request.form['password']

        user = User.query.filter_by(
            username=username
        ).first()

        if user and check_password_hash(
                user.password,
                password):

            session['username'] = user.username
            session['role'] = user.role

            flash("Login Successful")

            return redirect('/')

        flash("Invalid Username or Password")

    return render_template('login.html')

# =====================
# LOGOUT
# =====================

@app.route('/logout')
def logout():

    session.clear()

    flash("Logged Out Successfully")

    return redirect('/')

# =====================
# UPLOAD PAGE
# =====================

@app.route('/upload')
def upload():

    if 'username' not in session:
        flash("Please Login First")
        return redirect('/login')

    return render_template('upload.html')

# =====================
# UPLOAD VIDEO
# =====================

@app.route('/upload_video', methods=['POST'])
def upload_video():

    if 'username' not in session:
        return redirect('/login')

    title = request.form['title']
    file = request.files['video']

    if file:

        filename = file.filename

        save_path = os.path.join(
            app.config['UPLOAD_FOLDER'],
            filename
        )

        file.save(save_path)

        new_video = Video(
            title=title,
            filename=filename
        )

        db.session.add(new_video)
        db.session.commit()

        flash("Video Uploaded Successfully")

    return redirect('/')

# =====================
# ADMIN DASHBOARD
# =====================

@app.route('/admin')
def admin():

    if session.get('role') != 'admin':
        flash("Access Denied")
        return redirect('/')

    users = User.query.all()
    videos = Video.query.all()

    return render_template(
        'admin_dashboard.html',
        users=users,
        videos=videos
    )

# =====================
# DELETE VIDEO
# =====================

@app.route('/delete_video/<int:id>')
def delete_video(id):

    if session.get('role') != 'admin':
        flash("Access Denied")
        return redirect('/')

    video = Video.query.get_or_404(id)

    file_path = os.path.join(
        app.config['UPLOAD_FOLDER'],
        video.filename
    )

    if os.path.exists(file_path):
        os.remove(file_path)

    db.session.delete(video)
    db.session.commit()

    flash("Video Deleted Successfully")

    return redirect('/admin')

# =====================
# RUN APP
# =====================

if __name__ == '__main__':

    if not os.path.exists(
            app.config['UPLOAD_FOLDER']):
        os.makedirs(
            app.config['UPLOAD_FOLDER']
        )

    app.run(debug=True)
