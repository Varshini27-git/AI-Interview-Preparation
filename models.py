"""
Database models for the AI Interview System.
Defines Resume, InterviewSession, Question, Answer, and Result models.
"""

from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator, FileExtensionValidator


class Resume(models.Model):
    """
    Stores uploaded resume PDFs and extracted data.
    Links to the user who uploaded it and caches extracted text/skills.
    """
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='resumes'
    )
    file = models.FileField(
        upload_to='resumes/%Y/%m/',
        validators=[FileExtensionValidator(allowed_extensions=['pdf'])],
        help_text='Upload a PDF resume (max 10MB)'
    )
    original_filename = models.CharField(max_length=255, blank=True)
    extracted_text = models.TextField(
        blank=True,
        help_text='Raw text extracted from the PDF'
    )
    skills = models.JSONField(
        default=list,
        blank=True,
        help_text='List of skills identified by AI from the resume'
    )
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-uploaded_at']
        verbose_name = 'Resume'
        verbose_name_plural = 'Resumes'

    def __str__(self):
        return f"{self.user.username} — {self.original_filename or 'Resume'} ({self.uploaded_at:%Y-%m-%d})"


class InterviewSession(models.Model):
    """
    Represents a single interview session — either resume-based or topic-based.
    Groups all questions, answers, and results for one sitting.
    """
    SESSION_TYPE_CHOICES = [
        ('resume', 'Resume-Based Interview'),
        ('topic', 'Topic-Based Interview'),
        ('mcq', 'MCQ-Based Practice'),
    ]
    STATUS_CHOICES = [
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('evaluated', 'Evaluated'),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='interview_sessions'
    )
    session_type = models.CharField(max_length=10, choices=SESSION_TYPE_CHOICES)
    topic = models.CharField(
        max_length=100,
        blank=True,
        help_text='Topic selected for topic-based interviews'
    )
    resume = models.ForeignKey(
        Resume,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='sessions',
        help_text='Linked resume for resume-based interviews'
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='in_progress'
    )
    overall_score = models.FloatField(
        null=True,
        blank=True,
        validators=[MinValueValidator(0), MaxValueValidator(10)],
        help_text='Average score across all evaluated answers (0-10)'
    )
    total_questions = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Interview Session'
        verbose_name_plural = 'Interview Sessions'

    def __str__(self):
        label = self.topic if self.session_type == 'topic' else 'Resume'
        return f"{self.user.username} — {label} Interview ({self.created_at:%Y-%m-%d %H:%M})"

    def calculate_overall_score(self):
        """Recalculate overall score from all evaluated results."""
        results = Result.objects.filter(answer__question__session=self)
        if results.exists():
            self.overall_score = round(
                results.aggregate(avg=models.Avg('score'))['avg'], 1
            )
            self.save(update_fields=['overall_score'])


class Question(models.Model):
    """
    A single interview question belonging to a session.
    Supports both descriptive and MCQ-based questions.
    """

    session = models.ForeignKey(
        InterviewSession,
        on_delete=models.CASCADE,
        related_name='questions'
    )

    question_text = models.TextField(help_text='The interview question text')

    question_number = models.PositiveIntegerField(
        help_text='Order of this question in the session'
    )

    expected_answer_hint = models.TextField(
        blank=True,
        help_text='AI-generated hint about what a good answer should cover'
    )

    # 🔥 NEW FIELDS FOR MCQ SUPPORT
    is_mcq = models.BooleanField(
        default=False,
        help_text="True if this is a multiple-choice question"
    )

    option_a = models.CharField(max_length=255, blank=True, null=True)
    option_b = models.CharField(max_length=255, blank=True, null=True)
    option_c = models.CharField(max_length=255, blank=True, null=True)
    option_d = models.CharField(max_length=255, blank=True, null=True)

    correct_answer = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        help_text="Stores the correct option text"
    )

    class Meta:
        ordering = ['question_number']
        unique_together = ['session', 'question_number']
        verbose_name = 'Question'
        verbose_name_plural = 'Questions'

    def __str__(self):
        return f"Q{self.question_number}: {self.question_text[:80]}..."


class Answer(models.Model):
    """
    User's submitted answer to an interview question.
    Each question has at most one answer.
    """
    question = models.OneToOneField(
        Question,
        on_delete=models.CASCADE,
        related_name='answer'
    )
    answer_text = models.TextField(help_text="User's answer to the question")
    submitted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Answer'
        verbose_name_plural = 'Answers'

    def __str__(self):
        return f"Answer to Q{self.question.question_number} — {self.answer_text[:50]}..."


class Result(models.Model):
    """
    AI evaluation result for a submitted answer.
    Contains score (0-10) and detailed feedback.
    """
    answer = models.OneToOneField(
        Answer,
        on_delete=models.CASCADE,
        related_name='result'
    )
    score = models.FloatField(
        validators=[MinValueValidator(0), MaxValueValidator(10)],
        help_text='AI-assigned score from 0 to 10'
    )
    feedback = models.TextField(
        help_text='Detailed AI feedback explaining the score'
    )
    evaluated_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Result'
        verbose_name_plural = 'Results'

    def __str__(self):
        return f"Result: {self.score}/10 for Q{self.answer.question.question_number}"


