"""
Admin registration for Interview System models.
Provides a clean admin interface for managing all entities.
"""

from django.contrib import admin
from .models import Resume, InterviewSession, Question, Answer, Result


@admin.register(Resume)
class ResumeAdmin(admin.ModelAdmin):
    list_display = ['user', 'original_filename', 'uploaded_at']
    list_filter = ['uploaded_at']
    search_fields = ['user__username', 'original_filename', 'skills']
    readonly_fields = ['extracted_text', 'skills', 'uploaded_at']


class QuestionInline(admin.TabularInline):
    model = Question
    extra = 0
    readonly_fields = ['question_number', 'question_text', 'expected_answer_hint']


@admin.register(InterviewSession)
class InterviewSessionAdmin(admin.ModelAdmin):
    list_display = ['user', 'session_type', 'topic', 'status', 'overall_score', 'total_questions', 'created_at']
    list_filter = ['session_type', 'status', 'created_at']
    search_fields = ['user__username', 'topic']
    readonly_fields = ['created_at', 'completed_at']
    inlines = [QuestionInline]


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ['session', 'question_number', 'short_question']
    list_filter = ['session__session_type']
    search_fields = ['question_text']

    def short_question(self, obj):
        return obj.question_text[:80] + '...' if len(obj.question_text) > 80 else obj.question_text
    short_question.short_description = 'Question'


@admin.register(Answer)
class AnswerAdmin(admin.ModelAdmin):
    list_display = ['question', 'short_answer', 'submitted_at']
    readonly_fields = ['submitted_at']

    def short_answer(self, obj):
        return obj.answer_text[:80] + '...' if len(obj.answer_text) > 80 else obj.answer_text
    short_answer.short_description = 'Answer'


@admin.register(Result)
class ResultAdmin(admin.ModelAdmin):
    list_display = ['answer', 'score', 'evaluated_at']
    list_filter = ['score']
    readonly_fields = ['evaluated_at']
