"""
Utility module for extracting MCQ questions from PDF, DOC, and TXT files
"""
import re
import PyPDF2
from docx import Document
import os

def extract_questions_from_file(filepath):
    """
    Extract MCQ questions from PDF, DOC, or TXT files
    
    Args:
        filepath: Path to the file
        
    Returns:
        List of question dictionaries
    """
    file_ext = os.path.splitext(filepath)[1].lower()
    
    if file_ext == '.pdf':
        text = extract_text_from_pdf(filepath)
    elif file_ext in ['.doc', '.docx']:
        text = extract_text_from_docx(filepath)
    elif file_ext == '.txt':
        with open(filepath, 'r', encoding='utf-8') as f:
            text = f.read()
    else:
        raise ValueError(f"Unsupported file format: {file_ext}")
    
    return parse_questions_from_text(text)

def extract_text_from_pdf(filepath):
    """Extract text from PDF file"""
    text = ""
    try:
        with open(filepath, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            for page in pdf_reader.pages:
                text += page.extract_text() + "\n"
    except Exception as e:
        raise Exception(f"Error reading PDF: {str(e)}")
    
    return text

def extract_text_from_docx(filepath):
    """Extract text from DOCX file"""
    try:
        doc = Document(filepath)
        text = "\n".join([paragraph.text for paragraph in doc.paragraphs])
    except Exception as e:
        raise Exception(f"Error reading DOCX: {str(e)}")
    
    return text

def parse_questions_from_text(text):
    """
    Parse questions from text - supports multiple question types
    
    Supported types:
    1. MCQ - Multiple Choice Questions
    2. True/False
    3. Short Answer
    4. Fill in the blank
    
    Expected formats:
    
    MCQ:
    Q1. Question text?
    A) Option A
    B) Option B
    C) Option C
    D) Option D
    Answer: A
    
    True/False:
    Q2. Statement is true or false?
    Answer: True (or False)
    
    Short Answer:
    Q3. Explain something?
    Answer: The explanation text here
    
    Fill in the blank:
    Q4. Python is a _____ language.
    Answer: programming
    """
    questions = []
    
    # Split text into lines
    lines = text.split('\n')
    current_question = None
    current_options = {}
    current_answer = None
    current_type = None
    
    for line in lines:
        line = line.strip()
        if not line:
            continue
        
        # Check if it's a question (starts with number or Q)
        if re.match(r'^(?i)(?:Q\s*\d+|^\d+[\.\)])', line):
            # Save previous question if exists
            if current_question:
                questions.append(_create_question_dict(
                    current_question, current_options, current_answer, current_type
                ))
            
            # Start new question
            current_question = re.sub(r'^(?i)(?:Q\s*\d+|^\d+[\.\)])\s*', '', line)
            current_options = {}
            current_answer = None
            current_type = None
        
        # Check for MCQ options (A), B), etc. or a), b), etc.)
        elif re.match(r'^[A-Da-d][\.\)]\s*(.+)', line):
            match = re.match(r'^([A-Da-d])[\.\)]\s*(.+)', line)
            if match:
                option_letter = match.group(1).upper()
                option_text = match.group(2).strip()
                current_options[option_letter] = option_text
        
        # Check for answer
        elif re.match(r'(?i)(?:answer|correct)[\s:]+(.+)', line):
            match = re.match(r'(?i)(?:answer|correct)[\s:]+(.+)', line)
            if match:
                current_answer = match.group(1).strip()
    
    # Save last question
    if current_question:
        questions.append(_create_question_dict(
            current_question, current_options, current_answer, current_type
        ))
    
    # Add default question_type to all questions
    for q in questions:
        if 'question_type' not in q:
            q['question_type'] = 'mcq'
    
    return questions


def _create_question_dict(question_text, options, answer, question_type=None):
    """
    Create a question dictionary based on detected type
    """
    # Auto-detect question type if not specified
    if not question_type:
        question_type = _detect_question_type(question_text, options, answer)
    
    question_dict = {
        'question_text': question_text,
        'question_type': question_type
    }
    
    if question_type == 'mcq':
        # MCQ with 4 options
        if len(options) == 4:
            question_dict['options'] = options
            # Extract option letter from answer
            if answer and len(answer) == 1 and answer.upper() in 'ABCD':
                question_dict['correct_option'] = answer.upper()
            else:
                question_dict['correct_option'] = 'A'
        else:
            # Not enough options, skip
            return None
    
    elif question_type == 'true_false':
        # True/False question
        question_dict['options'] = {'A': 'True', 'B': 'False'}
        # Determine correct option from answer
        if answer:
            answer_lower = answer.lower()
            if 'true' in answer_lower or answer_lower == 't' or answer_lower == 'a':
                question_dict['correct_option'] = 'A'
            else:
                question_dict['correct_option'] = 'B'
        else:
            question_dict['correct_option'] = 'A'
    
    elif question_type == 'short_answer':
        # Short answer question
        question_dict['correct_answer'] = answer if answer else ''
    
    elif question_type == 'fill_blank':
        # Fill in the blank
        question_dict['correct_answer'] = answer if answer else ''
    
    return question_dict


def _detect_question_type(question_text, options, answer):
    """
    Auto-detect question type based on content
    """
    question_lower = question_text.lower()
    
    # Check for True/False indicators
    if ('true or false' in question_lower or 
        'true/false' in question_lower or
        't/f' in question_lower or
        (answer and answer.lower() in ['true', 'false', 't', 'f'])):
        return 'true_false'
    
    # Check for fill in the blank (contains ___ or _____)
    if '___' in question_text or '_____' in question_text:
        return 'fill_blank'
    
    # Check for MCQ (has 4 options)
    if len(options) == 4:
        return 'mcq'
    
    # Check for short answer indicators
    if any(word in question_lower for word in ['explain', 'describe', 'what is', 'define', 'discuss', 'why']):
        return 'short_answer'
    
    # Default to MCQ if has options, otherwise short answer
    if options:
        return 'mcq'
    else:
        return 'short_answer'


