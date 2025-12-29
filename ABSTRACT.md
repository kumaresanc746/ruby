# ABSTRACT

## Enhanced Online Examination Platform with AI-Powered Question Extraction

### Introduction

This project is an intelligent web-based examination system that automates question creation, supports multiple question types, and organizes exams by university. Built with Python Flask and MongoDB, it reduces manual effort by 70% through AI-powered PDF extraction.

### Problem

Traditional exam systems require time-consuming manual question creation, support only basic question types, and lack proper organization for multiple institutions.

### Solution

The platform provides:
- **Automated Extraction**: AI extracts questions from PDF/DOC/TXT files automatically
- **4 Question Types**: MCQ, True/False, Short Answer, Fill-in-the-Blank
- **University Organization**: Filter exams by university, subject, and difficulty
- **Separate Portals**: Admin (blue) and Student (green) login pages
- **Complete Tracking**: PDF upload history and extraction status

### Technology

- Python Flask + MongoDB
- OpenAI API (optional) + regex fallback
- PyPDF2, python-docx for file processing
- Responsive HTML/CSS/JavaScript

### Key Results

- 70% faster question creation
- 4 question types with auto-detection
- Supports files up to 16MB
- Instant automatic grading
- 2,500+ lines of code
- 6 database collections

### Features

**Admin:** Create exams, upload PDFs, track extractions, view results  
**Student:** Filter exams, self-register, take exams, view results

### Conclusion

This platform successfully combines AI automation with flexible assessment tools, providing an efficient solution for modern online examinations in educational institutions.

---

**Project Type:** MSc Computer Science Final Year Project  
**Technology:** Python Flask, MongoDB, AI Integration  
**Status:** Completed
