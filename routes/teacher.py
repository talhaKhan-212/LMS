from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from db import get_db, get_dict_cursor
from auth import login_required, role_required
import datetime
teacher_bp = Blueprint('teacher', __name__, url_prefix='/teacher')
@teacher_bp.route('/dashboard')
@login_required
@role_required('teacher')
def dashboard():
    teacher_id = session['user_id']
    db = get_db()
    cursor = get_dict_cursor(db)
    
    # Get subjects assigned to this teacher
    cursor.execute("""
        SELECT s.id, s.name, s.code 
        FROM subjects s
        JOIN teacher_subjects ts ON s.id = ts.subject_id
        WHERE ts.teacher_id = %s
    """, (teacher_id,))
    subjects = cursor.fetchall()
    
    return render_template('teacher_dashboard.html', subjects=subjects)
@teacher_bp.route('/attendance/<int:subject_id>', methods=['GET', 'POST'])
@login_required
@role_required('teacher')
def attendance(subject_id):
    db = get_db()
    cursor = get_dict_cursor(db)
    
    # Verify teacher teaches this subject
    cursor.execute("SELECT * FROM teacher_subjects WHERE teacher_id=%s AND subject_id=%s", 
                   (session['user_id'], subject_id))
    if not cursor.fetchone():
        flash('You are not assigned to this subject.', 'danger')
        return redirect(url_for('teacher.dashboard'))
    if request.method == 'POST':
        date = request.form['date']
        
        # Get all students enrolled
        cursor.execute("""
            SELECT u.id, u.name 
            FROM users u
            JOIN enrollments e ON u.id = e.student_id
            WHERE e.subject_id = %s
        """, (subject_id,))
        students = cursor.fetchall()
        
        for student in students:
            status = request.form.get(f"status_{student['id']}")
            if status:
                # Check if record exists
                cursor.execute("""
                    SELECT id FROM attendance 
                    WHERE student_id=%s AND subject_id=%s AND date=%s
                """, (student['id'], subject_id, date))
                existing = cursor.fetchone()
                
                if existing:
                    cursor.execute("""
                        UPDATE attendance SET status=%s, recorded_by=%s
                        WHERE id=%s
                    """, (status, session['user_id'], existing['id']))
                else:
                    cursor.execute("""
                        INSERT INTO attendance (student_id, subject_id, date, status, recorded_by)
                        VALUES (%s, %s, %s, %s, %s)
                    """, (student['id'], subject_id, date, status, session['user_id']))
                    
        db.commit()
        flash('Attendance updated successfully.', 'success')
    # Get students for list view
    cursor.execute("""
        SELECT u.id, u.name 
        FROM users u
        JOIN enrollments e ON u.id = e.student_id
        WHERE e.subject_id = %s
    """, (subject_id,))
    students = cursor.fetchall()
    
    return render_template('take_attendance.html', subject_id=subject_id, students=students, date=datetime.date.today())
@teacher_bp.route('/marks', methods=['GET', 'POST'])
@login_required
@role_required('teacher')
def marks_entry():
    db = get_db()
    cursor = get_dict_cursor(db)
    teacher_id = session['user_id']
    
    # Create Assessment
    if request.method == 'POST' and 'create_assessment' in request.form:
        subject_id = request.form['subject_id']
        title = request.form['title']
        type_ = request.form['type']
        total = request.form['total_marks']
        
        cursor.execute("""
            INSERT INTO assessments (subject_id, teacher_id, title, type, total_marks)
            VALUES (%s, %s, %s, %s, %s)
        """, (subject_id, teacher_id, title, type_, total))
        db.commit()
        flash('Assessment created.', 'success')
        
    # Get subjects
    cursor.execute("""
        SELECT s.id, s.name 
        FROM subjects s
        JOIN teacher_subjects ts ON s.id = ts.subject_id
        WHERE ts.teacher_id = %s
    """, (teacher_id,))
    subjects = cursor.fetchall()
    
    # Get assessments created by this teacher
    cursor.execute("""
        SELECT a.id, a.title, s.name as subject_name, a.type
        FROM assessments a
        JOIN subjects s ON a.subject_id = s.id
        WHERE a.teacher_id = %s
        ORDER BY a.created_at DESC
    """, (teacher_id,))
    assessments = cursor.fetchall()
    
    return render_template('teacher_marks.html', subjects=subjects, assessments=assessments)
@teacher_bp.route('/marks/enter/<int:assessment_id>', methods=['GET', 'POST'])
@login_required
@role_required('teacher')
def enter_marks(assessment_id):
    db = get_db()
    cursor = get_dict_cursor(db)
    
    if request.method == 'POST':
        for key, value in request.form.items():
            if key.startswith('mark_'):
                student_id = key.split('_')[1]
                marks = value
                
                cursor.execute("""
                    REPLACE INTO marks (assessment_id, student_id, marks_obtained, graded_by)
                    VALUES (%s, %s, %s, %s)
                """, (assessment_id, student_id, marks, session['user_id']))
        db.commit()
        flash('Marks updated.', 'success')
        
    cursor.execute("SELECT * FROM assessments WHERE id=%s", (assessment_id,))
    assessment = cursor.fetchone()
    
    # Get students enrolled in the subject of this assessment
    cursor.execute("""
        SELECT u.id, u.name, m.marks_obtained
        FROM users u
        JOIN enrollments e ON u.id = e.student_id
        LEFT JOIN marks m ON u.id = m.student_id AND m.assessment_id = %s
        WHERE e.subject_id = %s
    """, (assessment_id, assessment['subject_id']))
    students = cursor.fetchall()
    
    return render_template('enter_marks.html', assessment=assessment, students=students)
