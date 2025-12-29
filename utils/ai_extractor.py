"""
AI-powered question extraction using OpenAI API
This is an optional enhancement for better PDF question extraction
"""
import os
import json
from typing import List, Dict, Optional

try:
    import openai
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False


def extract_questions_with_ai(text: str, api_key: Optional[str] = None) -> List[Dict]:
    """
    Extract questions from text using OpenAI GPT
    
    Args:
        text: Raw text from PDF/DOC file
        api_key: OpenAI API key (optional)
        
    Returns:
        List of question dictionaries
    """
    if not OPENAI_AVAILABLE:
        raise ImportError("OpenAI library not installed. Run: pip install openai")
    
    if not api_key:
        raise ValueError("OpenAI API key is required for AI extraction")
    
    # Set API key
    openai.api_key = api_key
    
    # Create prompt for GPT
    prompt = f"""
Extract all questions from the following text and format them as JSON.
Detect the question type automatically (mcq, true_false, short_answer, fill_blank).

For each question, provide:
- question_text: The question text
- question_type: One of [mcq, true_false, short_answer, fill_blank]
- options: For MCQ and True/False, provide options as {{"A": "...", "B": "...", etc}}
- correct_option: For MCQ/True_False, the correct option letter
- correct_answer: For short_answer and fill_blank, the correct answer text

Return ONLY a JSON array of questions, no other text.

Text to extract from:
{text}

Example output format:
[
  {{
    "question_text": "What is the capital of France?",
    "question_type": "mcq",
    "options": {{"A": "London", "B": "Paris", "C": "Berlin", "D": "Madrid"}},
    "correct_option": "B"
  }},
  {{
    "question_text": "Python is a programming language.",
    "question_type": "true_false",
    "options": {{"A": "True", "B": "False"}},
    "correct_option": "A"
  }},
  {{
    "question_text": "Explain the concept of inheritance in OOP.",
    "question_type": "short_answer",
    "correct_answer": "Inheritance is a mechanism where a new class inherits properties and methods from an existing class."
  }}
]
"""
    
    try:
        # Call OpenAI API
        response = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are a helpful assistant that extracts questions from educational content."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.3,
            max_tokens=2000
        )
        
        # Parse response
        content = response.choices[0].message.content.strip()
        
        # Extract JSON from response (in case there's extra text)
        if content.startswith('['):
            questions = json.loads(content)
        else:
            # Try to find JSON array in the response
            start = content.find('[')
            end = content.rfind(']') + 1
            if start != -1 and end > start:
                questions = json.loads(content[start:end])
            else:
                raise ValueError("Could not parse JSON from AI response")
        
        # Validate and normalize questions
        validated_questions = []
        for q in questions:
            if 'question_text' in q and 'question_type' in q:
                validated_questions.append(q)
        
        return validated_questions
        
    except Exception as e:
        raise Exception(f"AI extraction failed: {str(e)}")


def extract_questions_hybrid(text: str, api_key: Optional[str] = None, use_ai: bool = False) -> List[Dict]:
    """
    Hybrid extraction: Try AI first, fallback to regex
    
    Args:
        text: Raw text from PDF/DOC file
        api_key: OpenAI API key (optional)
        use_ai: Whether to attempt AI extraction
        
    Returns:
        List of question dictionaries
    """
    questions = []
    
    # Try AI extraction if enabled and API key available
    if use_ai and api_key and OPENAI_AVAILABLE:
        try:
            questions = extract_questions_with_ai(text, api_key)
            if questions:
                return questions
        except Exception as e:
            print(f"AI extraction failed, falling back to regex: {str(e)}")
    
    # Fallback to regex-based extraction
    from utils.pdf_question_extractor import parse_questions_from_text
    questions = parse_questions_from_text(text)
    
    return questions
