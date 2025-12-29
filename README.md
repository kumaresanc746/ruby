# 🎓 Enhanced Online Examination Platform

A comprehensive **MongoDB-based** web application for conducting online examinations with AI-powered question extraction, university-based organization, and support for multiple question types.

## ✨ Key Features

### 🔐 Dual User Roles
- **Admin Dashboard** (Blue Theme)
  - Create and manage exams by university/subject
  - Upload PDF/DOC/TXT files for automatic question extraction
  - Add questions manually with 4 different types
  - Track PDF upload history with extraction status
  - View all student results and analytics

- **Student Dashboard** (Green Theme)
  - Filter exams by university and subject
  - Take exams with multiple question types
  - View instant results with detailed feedback
  - Track personal exam history

### 📝 Multiple Question Types
1. **Multiple Choice (MCQ)** - 4 options with single correct answer
2. **True/False** - Binary choice questions
3. **Short Answer** - Text-based answers with case-insensitive matching
4. **Fill in the Blank** - Single word/phrase answers

### 🤖 AI-Powered PDF Extraction
- **Automatic question detection** from PDF/DOC/TXT files
- **AI integration** (optional) using OpenAI API
- **Regex fallback** for reliable extraction without AI
- **Auto-detection** of question types
- **Source tracking** - Questions linked to their source PDF

### 🏛️ University-Based Organization
- Filter and organize exams by university
- Categorize by subject and difficulty level
- Track exam metadata (university, subject, difficulty)

### 📊 Advanced Features
- ⏱️ Timed exams with countdown timer
- 🔒 One-time exam attempts
- 📄 PDF upload history with extraction status
- 🎨 Role-based color themes (Admin: Blue, Student: Green)
- 📱 Responsive design for mobile devices
- ✅ Instant automatic grading
- 📈 Pass/Fail status calculation

---

## 🛠️ Technology Stack

### Backend
- **Python 3.8+** with Flask framework
- **MongoDB** for database (NoSQL)
- **Flask-Login** for authentication
- **PyMongo** for MongoDB integration
- **PyPDF2** for PDF processing
- **python-docx** for Word document processing

### Frontend
- **HTML5** with Jinja2 templating
- **CSS3** with role-based themes
- **Vanilla JavaScript** for interactivity

### Optional
- **OpenAI API** for enhanced PDF extraction

---

## 📦 Installation

### Prerequisites
- Python 3.8 or higher
- MongoDB Community Edition
- pip (Python package manager)

### Step 1: Clone/Download Project
```bash
cd C:\Users\madur\Downloads\AESO\AESO
```

### Step 2: Create Virtual Environment (Recommended)
```bash
# Windows
python -m venv venv
.\venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies
```bash
pip install flask flask-login pymongo PyPDF2 python-docx werkzeug

# Optional: For AI-powered extraction
pip install openai
```

### Step 4: Install and Start MongoDB

**Windows:**
```bash
# Download from: https://www.mongodb.com/try/download/community
# Install as Windows Service
# Or start manually:
net start MongoDB
```

**Linux:**
```bash
sudo systemctl start mongod
```

**Mac:**
```bash
brew services start mongodb-community
```

**Docker (Alternative):**
```bash
docker run -d -p 27017:27017 --name mongodb mongo:latest
```

---

## 🚀 Running the Application

### Step 1: Start MongoDB
```bash
# Windows
net start MongoDB

# Linux/Mac
sudo systemctl start mongod

# Docker
docker start mongodb
```

### Step 2: Run Flask Application
```bash
cd C:\Users\madur\Downloads\AESO\AESO
python app.py
```

### Step 3: Access Application
Open your browser and navigate to:
```
http://localhost:5000
```

### Default Login Credentials
- **Username:** `admin`
- **Password:** `admin123`

⚠️ **Important:** Change the default password after first login!

---

## 📁 Project Structure

```
AESO/
│
├── app.py                          # Main Flask application
├── config.py                       # Configuration settings
├── requirements.txt                # Python dependencies
├── README.md                       # This file
│
├── utils/
│   ├── pdf_question_extractor.py  # Enhanced PDF extraction
│   └── ai_extractor.py             # AI-powered extraction (optional)
│
├── templates/                      # HTML templates
│   ├── login.html                  # Login page
│   ├── register.html               # Registration page
│   ├── admin_dashboard.html        # Admin dashboard
│   ├── create_exam.html            # Create exam (enhanced)
│   ├── manage_questions.html       # Manage questions (rewritten)
│   ├── student_dashboard.html      # Student dashboard (rewritten)
│   ├── exam_page.html              # Exam taking page (rewritten)
│   ├── exam_start.html             # Exam instructions
│   ├── result.html                 # Result display
│   ├── my_results.html             # Student results
│   └── admin_results.html          # Admin results view
│
├── static/
│   ├── css/
│   │   └── style.css               # Enhanced styles with themes
│   └── js/
│       ├── admin.js                # Admin functionality
│       └── exam.js                 # Exam timer and submission
│
└── uploads/                        # Uploaded PDF files (auto-created)
```

---

## 🗄️ Database Schema

### Collections

#### 1. `users`
```json
{
  "_id": ObjectId,
  "username": "string",
  "password": "hashed_string",
  "role": "admin | student",
  "created_at": ISODate
}
```

#### 2. `exams`
```json
{
  "_id": ObjectId,
  "title": "string",
  "duration": "number (minutes)",
  "total_marks": "number",
  "university": "string",
  "subject": "string",
  "difficulty_level": "easy | medium | hard",
  "created_by": ObjectId,
  "created_at": ISODate
}
```

#### 3. `questions`
```json
{
  "_id": ObjectId,
  "exam_id": ObjectId,
  "question_text": "string",
  "question_type": "mcq | true_false | short_answer | fill_blank",
  "options": {"A": "...", "B": "...", "C": "...", "D": "..."},
  "correct_option": "A",
  "correct_answer": "string",
  "source_pdf": ObjectId
}
```

#### 4. `pdf_uploads` (NEW)
```json
{
  "_id": ObjectId,
  "filename": "string",
  "original_filename": "string",
  "exam_id": ObjectId,
  "uploaded_by": ObjectId,
  "uploaded_at": ISODate,
  "extraction_status": "pending | success | failed",
  "questions_extracted": "number",
  "file_size": "number"
}
```

#### 5. `responses`
```json
{
  "_id": ObjectId,
  "student_id": ObjectId,
  "exam_id": ObjectId,
  "question_id": ObjectId,
  "selected_option": "A",
  "answer_text": "string"
}
```

#### 6. `results`
```json
{
  "_id": ObjectId,
  "student_id": ObjectId,
  "exam_id": ObjectId,
  "score": "number",
  "total_marks": "number",
  "status": "Pass | Fail",
  "submitted_at": ISODate
}
```

---

## 📖 Usage Guide

### For Administrators

#### 1. Create Exam with Metadata
1. Login as admin
2. Click **"Create New Exam"**
3. Fill in:
   - Exam title
   - University (select from dropdown)
   - Subject name
   - Difficulty level (Easy/Medium/Hard)
   - Duration (minutes)
   - Total marks
4. Click **"Create Exam"**

#### 2. Upload PDF with Questions
1. Navigate to **"Manage Questions"** for your exam
2. Upload PDF/DOC/TXT file
3. System automatically extracts questions
4. View extraction status in **PDF History** table
5. Questions are automatically categorized by type

#### 3. Add Questions Manually
1. Select question type from dropdown
2. Form fields change dynamically based on type
3. Enter question text and answer options
4. Submit to add question

#### 4. View Results
- Navigate to **"Results"** in admin dashboard
- View all student attempts and scores
- Filter by exam or student

### For Students

#### 1. Filter Exams
1. Login as student
2. Use **University** dropdown to filter
3. Use **Subject** dropdown to filter
4. View exam metadata (university, subject, difficulty)

#### 2. Take Exam
1. Click **"Start Exam"**
2. Read instructions
3. Answer all questions:
   - Radio buttons for MCQ/True-False
   - Text area for Short Answer
   - Text input for Fill-in-blank
4. Watch the countdown timer
5. Submit before time expires

#### 3. View Results
- Instant result after submission
- Detailed answer review
- Pass/Fail status
- Access **"My Results"** for all attempts

---

## 🎨 PDF Question Format

For best extraction results, format your PDF files as follows:

### MCQ Format
```
Q1. What is the capital of France?
A) London
B) Berlin
C) Paris
D) Madrid
Answer: C

Q2. Which programming language is used for web development?
A) Python
B) JavaScript
C) C++
D) Java
Answer: B
```

### True/False Format
```
Q3. Python is a compiled language. True or False?
Answer: False

Q4. MongoDB is a NoSQL database.
Answer: True
```

### Short Answer Format
```
Q5. Explain the concept of inheritance in OOP.
Answer: Inheritance is a mechanism where a new class inherits properties and methods from an existing class.
```

### Fill in the Blank Format
```
Q6. Python is a _____ programming language.
Answer: high-level

Q7. The capital of India is _____.
Answer: New Delhi
```

---

## ⚙️ Configuration

### Basic Configuration (`config.py`)

```python
# MongoDB Connection
MONGO_URI = 'mongodb://localhost:27017/online_exam_system'

# File Upload Settings
UPLOAD_FOLDER = 'uploads'
MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max
ALLOWED_EXTENSIONS = {'pdf', 'doc', 'docx', 'txt'}

# Question Types
QUESTION_TYPES = ['mcq', 'true_false', 'short_answer', 'fill_blank']

# Default Universities
DEFAULT_UNIVERSITIES = [
    'Anna University',
    'Bharathiar University',
    'Madras University',
    'Bharathidasan University',
    'Periyar University',
    'Other'
]

# AI Configuration (Optional)
OPENAI_API_KEY = os.environ.get('OPENAI_API_KEY') or None
USE_AI_EXTRACTION = False  # Set to True if you have API key
```

### Enable AI Extraction

1. Get OpenAI API key from: https://platform.openai.com/api-keys
2. Set environment variable:
   ```bash
   # Windows
   set OPENAI_API_KEY=sk-your-key-here
   
   # Linux/Mac
   export OPENAI_API_KEY=sk-your-key-here
   ```
3. Update `config.py`:
   ```python
   USE_AI_EXTRACTION = True
   ```

---

## 🐛 Troubleshooting

### MongoDB Connection Error
```
Error: ServerSelectionTimeoutError
```
**Solution:**
- Ensure MongoDB is running: `net start MongoDB` (Windows) or `sudo systemctl start mongod` (Linux)
- Check MongoDB URI in `config.py`
- Verify MongoDB is listening on port 27017

### Port Already in Use
```
Error: Address already in use
```
**Solution:**
- Change port in `app.py`: `app.run(debug=True, host='0.0.0.0', port=5001)`

### Module Not Found
```
Error: ModuleNotFoundError: No module named 'flask'
```
**Solution:**
- Install dependencies: `pip install flask flask-login pymongo PyPDF2 python-docx werkzeug`

### PDF Extraction Not Working
**Solution:**
- Check file format (supported: .pdf, .doc, .docx, .txt)
- Verify file size (max 16MB)
- Ensure PDF follows the expected format
- Try with `USE_AI_EXTRACTION = False` first

---

## 🔒 Security Features

- ✅ Password hashing using Werkzeug
- ✅ Session-based authentication
- ✅ Role-based access control (Admin/Student)
- ✅ MongoDB injection prevention
- ✅ Form validation & error handling
- ✅ Secure file upload validation
- ✅ One-time exam attempt enforcement

---

## 📊 Features Comparison

| Feature | Before Enhancement | After Enhancement |
|---------|-------------------|-------------------|
| Question Types | 1 (MCQ only) | 4 (MCQ, T/F, Short, Fill) |
| PDF Tracking | ❌ None | ✅ Full history |
| University Filter | ❌ No | ✅ Yes |
| Subject Filter | ❌ No | ✅ Yes |
| AI Extraction | ❌ No | ✅ Optional |
| Role Themes | ❌ Generic | ✅ Blue/Green |
| PDF Filename | ❌ Not shown | ✅ Displayed |
| Source Tracking | ❌ No | ✅ PDF linked |

---

## 🚀 Future Enhancements

- [ ] Question bank for reusing questions
- [ ] Bulk import from Excel/CSV
- [ ] Advanced analytics dashboard
- [ ] Email notifications
- [ ] Certificate generation
- [ ] Multi-language support
- [ ] Question difficulty analysis
- [ ] Plagiarism detection for text answers
- [ ] Video proctoring integration
- [ ] Mobile app (React Native)

---

## 📝 License

This project is created for academic purposes (MSc Computer Science Final Year Project).

---

## 👨‍💻 Support

For issues or questions:
1. Check the troubleshooting section
2. Review the code comments
3. Verify MongoDB connection
4. Check Flask console for error messages

---

## 🎓 Academic Use

This project is designed for:
- **Final Year Projects**
- **Academic Demonstrations**
- **Viva Presentations**
- **Portfolio Projects**

---

## 📞 Contact

For any queries or support, please refer to the documentation or check the inline code comments.

---

**Good luck with your project! 🚀**

Made with ❤️ using Flask, MongoDB, and Python
