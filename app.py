from flask import Flask, render_template, session, redirect, url_for
import os
from db import init_app
from auth import auth_bp
# Import other blueprints later
from routes.admin import admin_bp
from routes.teacher import teacher_bp
from routes.student import student_bp
app = Flask(__name__)
app.config['SECRET_KEY'] = 'dev_secret_key_change_in_production'
app.config['UPLOAD_FOLDER'] = os.path.join(app.root_path, 'static/uploads')
# Ensure upload directory exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
# Initialize Database
init_app(app)
# Register Blueprints
app.register_blueprint(auth_bp)
app.register_blueprint(admin_bp)
app.register_blueprint(teacher_bp)
app.register_blueprint(student_bp)
@app.route('/index')
def index():
    if 'role' in session:
        if session['role'] == 'admin':
            return redirect(url_for('admin.dashboard'))
        elif session['role'] == 'teacher':
            return redirect(url_for('teacher.dashboard'))
        elif session['role'] == 'student':
            return redirect(url_for('student.dashboard'))
    return redirect(url_for('auth.login'))
if __name__ == '__main__':
    app.run(debug=True)
