"""
Main Flask application for Online Examination Platform
MongoDB-based implementation
"""
from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from pymongo import MongoClient
from bson import ObjectId
from datetime import datetime, timedelta
import os
import json

from config import Config
from utils.pdf_question_extractor import extract_questions_from_file
try:
    from utils.ai_extractor import extract_questions_hybrid
    AI_AVAILABLE = True
except ImportError:
    AI_AVAILABLE = False

app = Flask(__name__)
app.config.from_object(Config)

# Initialize Flask-Login
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
login_manager.login_message = 'Please log in to access this page.'

# MongoDB Connection
mongo_uri = app.config['MONGO_URI']
client = MongoClient(mongo_uri)

# Extract database name from URI or use default
if '/' in mongo_uri.split('@')[-1]:
    db_name = mongo_uri.split('/')[-1].split('?')[0]
else:
    db_name = 'online_exam_system'

db = client[db_name]

# Ensure upload directory exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# User class for Flask-Login
class User:
    def __init__(self, user_data):
        self.id = str(user_data['_id'])
        self.username = user_data['username']
        self.role = user_data['role']
    
    def is_authenticated(self):
        return True
    
    def is_active(self):
        return True
    
    def is_anonymous(self):
        return False
    
    def get_id(self):
        return self.id

@login_manager.user_loader
def load_user(user_id):
    """Load user from MongoDB"""
    user_data = db.users.find_one({'_id': ObjectId(user_id)})
    if user_data:
        return User(user_data)
    return None

def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

# ==================== ROUTES ====================

@app.route('/')
def index():
    """Home page - role selection"""
    if current_user.is_authenticated:
        if current_user.role == 'admin':
            return redirect(url_for('admin_dashboard'))
        else:
            return redirect(url_for('student_dashboard'))
    return redirect(url_for('home'))

@app.route('/home')
def home():
    """Home page with role selection"""
    if current_user.is_authenticated:
        if current_user.role == 'admin':
            return redirect(url_for('admin_dashboard'))
        else:
            return redirect(url_for('student_dashboard'))
    return render_template('home.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    """Legacy login - redirect to home"""
    return redirect(url_for('home'))

@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    """Admin login"""
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        if not username or not password:
            flash('Please provide both username and password', 'error')
            return render_template('admin_login.html')
        
        # Find user in MongoDB
        user_data = db.users.find_one({'username': username})
        
        if user_data and check_password_hash(user_data['password'], password):
            # Check if user is admin
            if user_data['role'] != 'admin':
                flash('Access denied. Admin credentials required.', 'error')
                return render_template('admin_login.html')
            
            user = User(user_data)
            login_user(user)
            return redirect(url_for('admin_dashboard'))
        else:
            flash('Invalid username or password', 'error')
    
    return render_template('admin_login.html')

@app.route('/student/login', methods=['GET', 'POST'])
def student_login():
    """Student login"""
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        if not username or not password:
            flash('Please provide both username and password', 'error')
            return render_template('student_login.html')
        
        # Find user in MongoDB
        user_data = db.users.find_one({'username': username})
        
        if user_data and check_password_hash(user_data['password'], password):
            # Check if user is student
            if user_data['role'] != 'student':
                flash('Access denied. Student credentials required.', 'error')
                return render_template('student_login.html')
            
            user = User(user_data)
            login_user(user)
            return redirect(url_for('student_dashboard'))
        else:
            flash('Invalid username or password', 'error')
    
    return render_template('student_login.html')

@app.route('/logout')
@login_required
def logout():
    """User logout"""
    logout_user()
    flash('You have been logged out successfully', 'success')
    return redirect(url_for('login'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    """Legacy register - redirect to student register"""
    return redirect(url_for('student_register'))

@app.route('/student/register', methods=['GET', 'POST'])
def student_register():
    """Student registration"""
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        email = request.form.get('email', '')
        
        if not username or not password:
            flash('Please provide both username and password', 'error')
            return render_template('student_register.html')
        
        # Check password length
        if len(password) < 6:
            flash('Password must be at least 6 characters long', 'error')
            return render_template('student_register.html')
        
        # Check password confirmation
        if password != confirm_password:
            flash('Passwords do not match', 'error')
            return render_template('student_register.html')
        
        # Check if user already exists
        if db.users.find_one({'username': username}):
            flash('Username already exists. Please choose a different username.', 'error')
            return render_template('student_register.html')
        
        # Create new student user
        user_data = {
            'username': username,
            'password': generate_password_hash(password),
            'email': email,
            'role': 'student',
            'created_at': datetime.utcnow()
        }
        
        db.users.insert_one(user_data)
        flash('Registration successful! Please login with your credentials.', 'success')
        return redirect(url_for('student_login'))
    
    return render_template('student_register.html')

# ==================== ADMIN ROUTES ====================

@app.route('/admin/dashboard')
@login_required
def admin_dashboard():
    """Admin dashboard"""
    if current_user.role != 'admin':
        flash('Access denied. Admin only.', 'error')
        return redirect(url_for('student_dashboard'))
    
    # Get all exams
    exams = list(db.exams.find().sort('created_at', -1))
    
    # Add question count to each exam
    for exam in exams:
        exam['question_count'] = db.questions.count_documents({'exam_id': exam['_id']})
    
    # Get statistics
    total_exams = db.exams.count_documents({})
    total_questions = db.questions.count_documents({})
    total_students = db.users.count_documents({'role': 'student'})
    total_results = db.results.count_documents({})
    
    return render_template('admin_dashboard.html', 
                         exams=exams,
                         total_exams=total_exams,
                         total_questions=total_questions,
                         total_students=total_students,
                         total_results=total_results)

@app.route('/admin/exam/create', methods=['GET', 'POST'])
@login_required
def create_exam():
    """Create new exam"""
    if current_user.role != 'admin':
        flash('Access denied. Admin only.', 'error')
        return redirect(url_for('student_dashboard'))
    
    if request.method == 'POST':
        title = request.form.get('title')
        duration = int(request.form.get('duration', 60))
        total_marks = int(request.form.get('total_marks', 100))
        university = request.form.get('university', '')
        subject = request.form.get('subject', '')
        difficulty_level = request.form.get('difficulty_level', 'medium')
        
        if not title:
            flash('Exam title is required', 'error')
            return redirect(url_for('create_exam'))
        
        # Check for duplicate exam title
        if db.exams.find_one({'title': title}):
            flash('Exam with this title already exists', 'error')
            return redirect(url_for('create_exam'))
        
        exam_data = {
            'title': title,
            'duration': duration,
            'total_marks': total_marks,
            'university': university,
            'subject': subject,
            'difficulty_level': difficulty_level,
            'created_by': ObjectId(current_user.id),
            'created_at': datetime.utcnow()
        }
        
        exam_id = db.exams.insert_one(exam_data).inserted_id
        flash('Exam created successfully!', 'success')
        return redirect(url_for('manage_exam_questions', exam_id=str(exam_id)))
    
    return render_template('create_exam.html')

@app.route('/admin/exam/<exam_id>/questions', methods=['GET', 'POST'])
@login_required
def manage_exam_questions(exam_id):
    """Manage questions for an exam"""
    if current_user.role != 'admin':
        flash('Access denied. Admin only.', 'error')
        return redirect(url_for('student_dashboard'))
    
    exam = db.exams.find_one({'_id': ObjectId(exam_id)})
    if not exam:
        flash('Exam not found', 'error')
        return redirect(url_for('admin_dashboard'))
    
    if request.method == 'POST':
        # Handle question upload
        if 'file' in request.files:
            file = request.files['file']
            if file and file.filename and allowed_file(file.filename):
                original_filename = file.filename
                filename = secure_filename(file.filename)
                # Add timestamp to avoid conflicts
                timestamp = datetime.utcnow().strftime('%Y%m%d_%H%M%S')
                filename = f"{timestamp}_{filename}"
                filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                file.save(filepath)
                
                # Track PDF upload
                pdf_upload_data = {
                    'filename': filename,
                    'original_filename': original_filename,
                    'exam_id': ObjectId(exam_id),
                    'uploaded_by': ObjectId(current_user.id),
                    'uploaded_at': datetime.utcnow(),
                    'extraction_status': 'pending',
                    'questions_extracted': 0,
                    'file_size': os.path.getsize(filepath)
                }
                pdf_id = db.pdf_uploads.insert_one(pdf_upload_data).inserted_id
                
                try:
                    # Extract questions from file using AI if available
                    if AI_AVAILABLE and app.config.get('USE_AI_EXTRACTION'):
                        api_key = app.config.get('OPENAI_API_KEY')
                        from utils.pdf_question_extractor import extract_text_from_pdf, extract_text_from_docx
                        
                        # Extract text first
                        file_ext = os.path.splitext(filepath)[1].lower()
                        if file_ext == '.pdf':
                            text = extract_text_from_pdf(filepath)
                        elif file_ext in ['.doc', '.docx']:
                            text = extract_text_from_docx(filepath)
                        else:
                            with open(filepath, 'r', encoding='utf-8') as f:
                                text = f.read()
                        
                        questions = extract_questions_hybrid(text, api_key, use_ai=True)
                    else:
                        questions = extract_questions_from_file(filepath)
                    
                    # Insert questions into MongoDB
                    inserted_count = 0
                    for q in questions:
                        if q is None:  # Skip None questions
                            continue
                        q['exam_id'] = ObjectId(exam_id)
                        q['source_pdf'] = pdf_id
                        
                        # Set default question_type if not present
                        if 'question_type' not in q:
                            q['question_type'] = 'mcq'
                        
                        # Check for duplicate question
                        if not db.questions.find_one({
                            'exam_id': ObjectId(exam_id),
                            'question_text': q['question_text']
                        }):
                            db.questions.insert_one(q)
                            inserted_count += 1
                    
                    # Update PDF upload status
                    db.pdf_uploads.update_one(
                        {'_id': pdf_id},
                        {'$set': {
                            'extraction_status': 'success',
                            'questions_extracted': inserted_count
                        }}
                    )
                    
                    flash(f'Successfully extracted and added {inserted_count} questions from {original_filename}!', 'success')
                except Exception as e:
                    # Update PDF upload status to failed
                    db.pdf_uploads.update_one(
                        {'_id': pdf_id},
                        {'$set': {'extraction_status': 'failed'}}
                    )
                    flash(f'Error extracting questions: {str(e)}', 'error')
                finally:
                    # Keep the uploaded file for reference (don't delete)
                    pass
        
        # Handle manual question addition
        elif request.form.get('action') == 'add_question':
            question_text = request.form.get('question_text')
            question_type = request.form.get('question_type', 'mcq')
            
            # Check for duplicate
            if db.questions.find_one({
                'exam_id': ObjectId(exam_id),
                'question_text': question_text
            }):
                flash('This question already exists for this exam', 'error')
            else:
                question_data = {
                    'exam_id': ObjectId(exam_id),
                    'question_text': question_text,
                    'question_type': question_type
                }
                
                if question_type == 'mcq':
                    option_a = request.form.get('option_a')
                    option_b = request.form.get('option_b')
                    option_c = request.form.get('option_c')
                    option_d = request.form.get('option_d')
                    correct_option = request.form.get('correct_option', 'A').upper()
                    
                    if not all([question_text, option_a, option_b, option_c, option_d]):
                        flash('All fields are required for MCQ', 'error')
                        return redirect(url_for('manage_exam_questions', exam_id=exam_id))
                    
                    question_data['options'] = {
                        'A': option_a,
                        'B': option_b,
                        'C': option_c,
                        'D': option_d
                    }
                    question_data['correct_option'] = correct_option
                
                elif question_type == 'true_false':
                    correct_option = request.form.get('correct_option', 'A').upper()
                    question_data['options'] = {'A': 'True', 'B': 'False'}
                    question_data['correct_option'] = correct_option
                
                elif question_type in ['short_answer', 'fill_blank']:
                    correct_answer = request.form.get('correct_answer', '')
                    if not correct_answer:
                        flash('Correct answer is required', 'error')
                        return redirect(url_for('manage_exam_questions', exam_id=exam_id))
                    question_data['correct_answer'] = correct_answer
                
                db.questions.insert_one(question_data)
                flash('Question added successfully!', 'success')
        
        return redirect(url_for('manage_exam_questions', exam_id=exam_id))
    
    # Get all questions for this exam
    questions = list(db.questions.find({'exam_id': ObjectId(exam_id)}))
    
    # Get PDF upload history for this exam
    pdf_uploads = list(db.pdf_uploads.find({'exam_id': ObjectId(exam_id)}).sort('uploaded_at', -1))
    
    return render_template('manage_questions.html', 
                         exam=exam, 
                         questions=questions, 
                         pdf_uploads=pdf_uploads,
                         universities=app.config['DEFAULT_UNIVERSITIES'],
                         question_types=app.config['QUESTION_TYPES'])

@app.route('/admin/exam/<exam_id>/delete', methods=['POST'])
@login_required
def delete_exam(exam_id):
    """Delete an exam"""
    if current_user.role != 'admin':
        return jsonify({'success': False, 'message': 'Access denied'}), 403
    
    # Delete exam, questions, responses, and results
    db.exams.delete_one({'_id': ObjectId(exam_id)})
    db.questions.delete_many({'exam_id': ObjectId(exam_id)})
    db.responses.delete_many({'exam_id': ObjectId(exam_id)})
    db.results.delete_many({'exam_id': ObjectId(exam_id)})
    
    flash('Exam deleted successfully', 'success')
    return jsonify({'success': True})

@app.route('/admin/question/<question_id>/delete', methods=['POST'])
@login_required
def delete_question(question_id):
    """Delete a question"""
    if current_user.role != 'admin':
        return jsonify({'success': False, 'message': 'Access denied'}), 403
    
    question = db.questions.find_one({'_id': ObjectId(question_id)})
    if question:
        exam_id = str(question['exam_id'])
        db.questions.delete_one({'_id': ObjectId(question_id)})
        db.responses.delete_many({'question_id': ObjectId(question_id)})
        flash('Question deleted successfully', 'success')
        return jsonify({'success': True, 'exam_id': exam_id})
    
    return jsonify({'success': False, 'message': 'Question not found'}), 404

@app.route('/admin/results')
@login_required
def admin_results():
    """View all exam results"""
    if current_user.role != 'admin':
        flash('Access denied. Admin only.', 'error')
        return redirect(url_for('student_dashboard'))
    
    results = list(db.results.find().sort('submitted_at', -1))
    
    # Populate exam and student details
    for result in results:
        exam = db.exams.find_one({'_id': result['exam_id']})
        student = db.users.find_one({'_id': result['student_id']})
        result['exam_title'] = exam['title'] if exam else 'N/A'
        result['student_name'] = student['username'] if student else 'N/A'
    
    return render_template('admin_results.html', results=results)

# ==================== STUDENT ROUTES ====================

@app.route('/student/dashboard')
@login_required
def student_dashboard():
    """Student dashboard"""
    if current_user.role != 'student':
        flash('Access denied. Student only.', 'error')
        return redirect(url_for('admin_dashboard'))
    
    # Get filter parameters
    filter_university = request.args.get('university', '')
    filter_subject = request.args.get('subject', '')
    
    # Build query
    query = {}
    if filter_university:
        query['university'] = filter_university
    if filter_subject:
        query['subject'] = filter_subject
    
    # Get all available exams with filters
    exams = list(db.exams.find(query).sort('created_at', -1))
    
    # Check which exams the student has already attempted
    attempted_exams = set()
    student_results = db.results.find({'student_id': ObjectId(current_user.id)})
    for result in student_results:
        attempted_exams.add(str(result['exam_id']))
    
    # Add attempt status to each exam
    for exam in exams:
        exam['attempted'] = str(exam['_id']) in attempted_exams
        exam['question_count'] = db.questions.count_documents({'exam_id': exam['_id']})
    
    # Get unique universities and subjects for filters
    all_universities = db.exams.distinct('university')
    all_subjects = db.exams.distinct('subject')
    
    return render_template('student_dashboard.html', 
                         exams=exams,
                         universities=all_universities,
                         subjects=all_subjects,
                         filter_university=filter_university,
                         filter_subject=filter_subject)

@app.route('/student/exam/<exam_id>/start', methods=['GET', 'POST'])
@login_required
def start_exam(exam_id):
    """Start exam attempt"""
    if current_user.role != 'student':
        flash('Access denied. Student only.', 'error')
        return redirect(url_for('admin_dashboard'))
    
    exam = db.exams.find_one({'_id': ObjectId(exam_id)})
    if not exam:
        flash('Exam not found', 'error')
        return redirect(url_for('student_dashboard'))
    
    # Check if student has already attempted this exam
    existing_result = db.results.find_one({
        'student_id': ObjectId(current_user.id),
        'exam_id': ObjectId(exam_id)
    })
    
    if existing_result:
        flash('You have already attempted this exam', 'error')
        return redirect(url_for('view_result', result_id=str(existing_result['_id'])))
    
    if request.method == 'POST':
        # Start exam - redirect to exam page
        return redirect(url_for('take_exam', exam_id=exam_id))
    
    # Get questions for this exam
    questions = list(db.questions.find({'exam_id': ObjectId(exam_id)}))
    
    if not questions:
        flash('This exam has no questions yet', 'error')
        return redirect(url_for('student_dashboard'))
    
    return render_template('exam_start.html', exam=exam, question_count=len(questions))

@app.route('/student/exam/<exam_id>/take', methods=['GET', 'POST'])
@login_required
def take_exam(exam_id):
    """Take exam"""
    if current_user.role != 'student':
        flash('Access denied. Student only.', 'error')
        return redirect(url_for('admin_dashboard'))
    
    exam = db.exams.find_one({'_id': ObjectId(exam_id)})
    if not exam:
        flash('Exam not found', 'error')
        return redirect(url_for('student_dashboard'))
    
    # Check if already attempted
    existing_result = db.results.find_one({
        'student_id': ObjectId(current_user.id),
        'exam_id': ObjectId(exam_id)
    })
    
    if existing_result:
        flash('You have already attempted this exam', 'error')
        return redirect(url_for('view_result', result_id=str(existing_result['_id'])))
    
    if request.method == 'POST':
        # Submit exam
        answers = request.get_json()
        
        # Get all questions for this exam
        questions = list(db.questions.find({'exam_id': ObjectId(exam_id)}))
        
        # Calculate score
        score = 0
        total_marks = len(questions)
        marks_per_question = exam['total_marks'] / total_marks if total_marks > 0 else 0
        
        # Save responses and calculate score
        for question in questions:
            question_id = str(question['_id'])
            student_answer = answers.get(question_id, '')
            
            # Save response
            response_data = {
                'student_id': ObjectId(current_user.id),
                'exam_id': ObjectId(exam_id),
                'question_id': question['_id'],
                'selected_option': student_answer if question.get('question_type') in ['mcq', 'true_false'] else None,
                'answer_text': student_answer if question.get('question_type') in ['short_answer', 'fill_blank'] else None
            }
            db.responses.insert_one(response_data)
            
            # Check if correct based on question type
            question_type = question.get('question_type', 'mcq')
            is_correct = False
            
            if question_type in ['mcq', 'true_false']:
                # For MCQ and True/False, compare option letters
                selected_option = student_answer.upper() if student_answer else ''
                correct_option = question.get('correct_option', '')
                is_correct = (selected_option == correct_option)
            
            elif question_type in ['short_answer', 'fill_blank']:
                # For text answers, do case-insensitive comparison
                correct_answer = question.get('correct_answer', '').strip().lower()
                student_ans = student_answer.strip().lower()
                # Simple matching - can be enhanced with fuzzy matching
                is_correct = (student_ans == correct_answer)
            
            if is_correct:
                score += marks_per_question
        
        # Round score
        score = round(score, 2)
        
        # Determine pass/fail (assuming 50% is passing)
        passing_percentage = 50
        status = 'Pass' if (score / exam['total_marks'] * 100) >= passing_percentage else 'Fail'
        
        # Save result
        result_data = {
            'student_id': ObjectId(current_user.id),
            'exam_id': ObjectId(exam_id),
            'score': score,
            'total_marks': exam['total_marks'],
            'status': status,
            'submitted_at': datetime.utcnow()
        }
        
        result_id = db.results.insert_one(result_data).inserted_id
        
        return jsonify({
            'success': True,
            'result_id': str(result_id),
            'score': score,
            'total_marks': exam['total_marks'],
            'status': status
        })
    
    # Get questions (randomized)
    questions = list(db.questions.find({'exam_id': ObjectId(exam_id)}))
    import random
    random.shuffle(questions)
    
    # Remove correct_option from questions sent to frontend
    for q in questions:
        q['_id'] = str(q['_id'])
        del q['correct_option']
    
    return render_template('exam_page.html', exam=exam, questions=questions)

@app.route('/student/result/<result_id>')
@login_required
def view_result(result_id):
    """View exam result"""
    result = db.results.find_one({'_id': ObjectId(result_id)})
    
    if not result:
        flash('Result not found', 'error')
        return redirect(url_for('student_dashboard'))
    
    # Check if student owns this result or is admin
    if current_user.role == 'student' and str(result['student_id']) != current_user.id:
        flash('Access denied', 'error')
        return redirect(url_for('student_dashboard'))
    
    # Get exam details
    exam = db.exams.find_one({'_id': result['exam_id']})
    
    # Get all questions and responses
    questions = list(db.questions.find({'exam_id': result['exam_id']}))
    responses = {}
    for resp in db.responses.find({
        'student_id': result['student_id'],
        'exam_id': result['exam_id']
    }):
        responses[str(resp['question_id'])] = resp['selected_option']
    
    # Add response and correct answer to each question
    for q in questions:
        q['_id'] = str(q['_id'])
        q['selected_option'] = responses.get(str(q['_id']), '')
        q['is_correct'] = q['selected_option'] == q['correct_option']
    
    return render_template('result.html', result=result, exam=exam, questions=questions)

@app.route('/student/my-results')
@login_required
def my_results():
    """View student's own results"""
    if current_user.role != 'student':
        flash('Access denied. Student only.', 'error')
        return redirect(url_for('admin_dashboard'))
    
    results = list(db.results.find({'student_id': ObjectId(current_user.id)}).sort('submitted_at', -1))
    
    # Populate exam details
    for result in results:
        exam = db.exams.find_one({'_id': result['exam_id']})
        result['exam_title'] = exam['title'] if exam else 'N/A'
    
    return render_template('my_results.html', results=results)

if __name__ == '__main__':
    # Create default admin user if not exists
    if not db.users.find_one({'username': 'admin'}):
        admin_user = {
            'username': 'admin',
            'password': generate_password_hash('admin123'),
            'role': 'admin',
            'created_at': datetime.utcnow()
        }
        db.users.insert_one(admin_user)
        print("Default admin user created: username='admin', password='admin123'")
    
    app.run(debug=True, host='0.0.0.0', port=5000)

