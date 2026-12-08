from flask import Blueprint, render_template, request, redirect, url_for, flash, session, current_app
from db import get_db, get_dict_cursor
from auth import login_required, role_required
import os
from werkzeug.utils import secure_filename
student_bp = Blueprint('student', __name__, url_prefix='/student')
@student_bp.route('/dashboard')
@login_required
@role_required('student')
def dashboard():
    student_id = session['user_id']
    db = get_db()
    cursor = get_dict_cursor(db)
    
    # Get subjects
    cursor.execute("""
        SELECT s.id, s.name, s.code 
        FROM subjects s
        JOIN enrollments e ON s.id = e.subject_id
        WHERE e.student_id = %s
    """, (student_id,))
    subjects = cursor.fetchall()
    
    # Get recent attendance
    cursor.execute("""
        SELECT a.date, a.status, s.name as subject_name
        FROM attendance a
        JOIN subjects s ON a.subject_id = s.id
        WHERE a.student_id = %s
        ORDER BY a.date DESC LIMIT 5
    """, (student_id,))
    attendance = cursor.fetchall()
    
    return render_template('student_dashboard.html', subjects=subjects, attendance=attendance)
@student_bp.route('/marks')
@login_required
@role_required('student')
def view_marks():
    student_id = session['user_id']
    db = get_db()
    cursor = get_dict_cursor(db)
    
    cursor.execute("""
        SELECT m.marks_obtained, a.total_marks, a.title, s.name as subject_name, a.type
        FROM marks m
        JOIN assessments a ON m.assessment_id = a.id
        JOIN subjects s ON a.subject_id = s.id
        WHERE m.student_id = %s
    """, (student_id,))
    marks = cursor.fetchall()
    
    return render_template('student_marks.html', marks=marks)
@student_bp.route('/upload/<int:subject_id>', methods=['GET', 'POST'])
@login_required
@role_required('student')
def upload_assignment(subject_id):
    db = get_db()
    cursor = get_dict_cursor(db)
    student_id = session['user_id']
    if request.method == 'POST':
        if 'file' not in request.files:
            flash('No file part', 'danger')
            return redirect(request.url)
        
        file = request.files['file']
        assessment_id = request.form['assessment_id']
        
        if file.filename == '':
            flash('No selected file', 'danger')
            return redirect(request.url)
            
        if file:
            filename = secure_filename(file.filename)
            # Create a unique path
            save_path = os.path.join(current_app.config['UPLOAD_FOLDER'], f"{student_id}_{assessment_id}_{filename}")
            file.save(save_path)
            
            cursor.execute("""
                INSERT INTO submissions (assessment_id, student_id, file_path)
                VALUES (%s, %s, %s)
            """, (assessment_id, student_id, save_path))
            db.commit()
            flash('Assignment uploaded successfully!', 'success')
            
    # Get pending assessments for this subject
    cursor.execute("""
        SELECT a.id, a.title, a.due_date 
        FROM assessments a
        WHERE a.subject_id = %s AND a.type = 'Assignment'
    """, (subject_id,))
    assessments = cursor.fetchall()
    
    cursor.execute("SELECT name FROM subjects WHERE id=%s", (subject_id,))
    subject = cursor.fetchone()
    
    return render_template('student_upload.html', assessments=assessments, subject=subject)