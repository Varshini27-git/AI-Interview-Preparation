"""
Utility functions for the AI Interview System.
Handles PDF text extraction and other helper operations.
"""

import logging
import pdfplumber

logger = logging.getLogger(__name__)


def extract_text_from_pdf(file_obj):
    """
    Extract text content from an uploaded PDF file.
    
    Uses pdfplumber for reliable text extraction, including
    handling of multi-page documents and various PDF formats.
    
    Args:
        file_obj: A Django UploadedFile or file-like object.
        
    Returns:
        str: Extracted text from all pages, concatenated with newlines.
        
    Raises:
        ValueError: If the PDF cannot be read or contains no extractable text.
    """
    try:
        text_parts = []
        with pdfplumber.open(file_obj) as pdf:
            if len(pdf.pages) == 0:
                raise ValueError("The uploaded PDF has no pages.")
            
            for page_num, page in enumerate(pdf.pages, 1):
                page_text = page.extract_text()
                if page_text:
                    text_parts.append(page_text.strip())
                else:
                    logger.warning(f"No text extracted from page {page_num}")

        if not text_parts:
            raise ValueError(
                "Could not extract any text from the PDF. "
                "Please ensure the PDF contains selectable text (not scanned images)."
            )

        full_text = '\n\n'.join(text_parts)
        logger.info(f"Successfully extracted {len(full_text)} characters from PDF")
        return full_text

    except ValueError:
        raise
    except Exception as e:
        logger.error(f"PDF extraction error: {e}")
        raise ValueError(f"Failed to read the PDF file: {str(e)}")


# Available interview topics with display names and icons
INTERVIEW_TOPICS = [
    {'id': 'python', 'name': 'Python', 'icon': '🐍', 'description': 'Core Python, OOP, data structures, decorators, generators'},
    {'id': 'java', 'name': 'Java', 'icon': '☕', 'description': 'Core Java, OOP, collections, multithreading, JVM'},
    {'id': 'django', 'name': 'Django', 'icon': '🎸', 'description': 'Django ORM, views, templates, middleware, REST framework'},
    {'id': 'javascript', 'name': 'JavaScript', 'icon': '⚡', 'description': 'ES6+, closures, promises, async/await, DOM manipulation'},
    {'id': 'react', 'name': 'React', 'icon': '⚛️', 'description': 'Components, hooks, state management, virtual DOM, Redux'},
    {'id': 'sql', 'name': 'SQL', 'icon': '🗃️', 'description': 'Queries, joins, indexing, normalization, transactions'},
    {'id': 'dsa', 'name': 'Data Structures & Algorithms', 'icon': '🧮', 'description': 'Arrays, trees, graphs, sorting, dynamic programming'},
    {'id': 'system_design', 'name': 'System Design', 'icon': '🏗️', 'description': 'Scalability, load balancing, caching, microservices'},
    {'id': 'docker', 'name': 'Docker & DevOps', 'icon': '🐳', 'description': 'Containers, Docker Compose, CI/CD, Kubernetes basics'},
    {'id': 'rest_api', 'name': 'REST APIs', 'icon': '🔌', 'description': 'HTTP methods, status codes, authentication, best practices'},
    {'id': 'git', 'name': 'Git & Version Control', 'icon': '📦', 'description': 'Branching, merging, rebasing, workflows, conflict resolution'},
    {'id': 'machine_learning', 'name': 'Machine Learning', 'icon': '🤖', 'description': 'Supervised/unsupervised learning, neural networks, model evaluation'},
]
