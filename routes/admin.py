from flask import Blueprint, render_template, request, redirect, url_for, flash
from werkzeug.security import generate_password_hash
from db import get_db, get_dict_cursor
from auth import login_required, role_required
admin_bp = Blueprint('admin', __name__, url_prefix='/admin')
@admin_bp.route('/dashboard')
@login_required
@role_required('admin')
def dashboard():
    db = get_db()
    cursor = get_dict_cursor(db)
    
    cursor.execute("SELECT COUNT(*) as count FROM users WHERE role = 'student'")
    student_count = cursor.fetchone()['count']
    
    cursor.execute("SELECT COUNT(*) as count FROM users WHERE role = 'teacher'")
    teacher_count = cursor.fetchone()['count']
    
    cursor.execute("SELECT COUNT(*) as count FROM subjects")
    subject_count = cursor.fetchone()['count']
    
    return render_template('admin_dashboard.html', 
                           student_count=student_count, 
                           teacher_count=teacher_count, 
                           subject_count=subject_count)
@admin_bp.route('/users', methods=['GET', 'POST'])
@login_required
@role_required('admin')
def manage_users():
    db = get_db()
    cursor = get_dict_cursor(db)
    
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']
        role = request.form['role']
        
        hashed_pw = generate_password_hash(password)
        
        try:
            cursor.execute("INSERT INTO users (name, email, password_hash, role) VALUES (%s, %s, %s, %s)",
                           (name, email, hashed_pw, role))
            db.commit()
            flash('User created successfully!', 'success')
        except Exception as e:
            flash(f'Error creating user: {e}', 'danger')
        
    cursor.execute("SELECT * FROM users ORDER BY created_at DESC")
    users = cursor.fetchall()
    return render_template('admin_users.html', users=users)
@admin_bp.route('/subjects', methods=['GET', 'POST'])
@login_required
@role_required('admin')
def manage_subjects():
    db = get_db()
    cursor = get_dict_cursor(db)
    
    if request.method == 'POST':
        if 'create_subject' in request.form:
            name = request.form['name']
            code = request.form['code']
            desc = request.form['description']
            try:
                cursor.execute("INSERT INTO subjects (name, code, description) VALUES (%s, %s, %s)", (name, code, desc))
                db.commit()
                flash('Subject created!', 'success')
            except Exception as e:
                flash(f'Error: {e}', 'danger')
        
        elif 'assign_teacher' in request.form:
            teacher_id = request.form['teacher_id']
            subject_id = request.form['subject_id']
            try:
                cursor.execute("INSERT INTO teacher_subjects (teacher_id, subject_id) VALUES (%s, %s)", (teacher_id, subject_id))
                db.commit()
                flash('Teacher assigned!', 'success')
            except Exception as e:
                flash(f'Error: {e}', 'danger')
            
        elif 'enroll_student' in request.form:
            student_id = request.form['student_id']
            subject_id = request.form['subject_id']
            try:
                cursor.execute("INSERT INTO enrollments (student_id, subject_id) VALUES (%s, %s)", (student_id, subject_id))
                db.commit()
                flash('Student enrolled!', 'success')
            except Exception as e:
                flash(f'Error: {e}', 'danger')
    cursor.execute("SELECT * FROM subjects")
    subjects = cursor.fetchall()
    
    cursor.execute("SELECT * FROM users WHERE role='teacher'")
    teachers = cursor.fetchall()
    
    cursor.execute("SELECT * FROM users WHERE role='student'")
    students = cursor.fetchall()
    
    return render_template('admin_subjects.html', subjects=subjects, teachers=teachers, students=students)
