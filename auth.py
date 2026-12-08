from flask import Blueprint, render_template, request, redirect, url_for, flash, session, g
from werkzeug.security import check_password_hash, generate_password_hash
from functools import wraps
from db import get_db, get_dict_cursor
auth_bp = Blueprint('auth', __name__)
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function
def role_required(required_role):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if 'role' not in session or session['role'] != required_role:
                flash('You do not have permission to access this page.', 'danger')
                return redirect(url_for('index')) # Redirect to home or dashboard
            return f(*args, **kwargs)
        return decorated_function
    return decorator
@auth_bp.route('/', methods=('GET', 'POST'))
@auth_bp.route('/login', methods=('GET', 'POST'))
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        
        db = get_db()
        if db is None:
            flash('Database connection failed. Please check your configuration.', 'danger')
            return render_template('login.html')
        cursor = get_dict_cursor(db)
        cursor.execute('SELECT * FROM users WHERE email = %s', (email,))
        user = cursor.fetchone()
        
        error = None
        if user is None:
            error = 'Incorrect email.'
        elif not check_password_hash(user['password_hash'], password):
            error = 'Incorrect password.'
            
        if error is None:
            session.clear()
            session['user_id'] = user['id']
            session['role'] = user['role']
            session['name'] = user['name']
            
            if user['role'] == 'admin':
                return redirect(url_for('admin.dashboard'))
            elif user['role'] == 'teacher':
                return redirect(url_for('teacher.dashboard'))
            elif user['role'] == 'student':
                return redirect(url_for('student.dashboard'))
                
        flash(error, 'danger')
        
    return render_template('login.html')
@auth_bp.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('auth.login'))
