"""
DRF Serializers for the AI Interview System.
Handles validation and serialization for all API endpoints.
"""

from rest_framework import serializers
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from .models import Resume, InterviewSession, Question, Answer, Result


# ─── Authentication Serializers ────────────────────────────────────────────────

class UserRegistrationSerializer(serializers.ModelSerializer):
    """Serializer for user registration with password validation."""
    password = serializers.CharField(
        write_only=True,
        min_length=8,
        validators=[validate_password],
        style={'input_type': 'password'}
    )
    password_confirm = serializers.CharField(
        write_only=True,
        style={'input_type': 'password'}
    )
    email = serializers.EmailField(required=True)

    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name', 'password', 'password_confirm']
        extra_kwargs = {
            'first_name': {'required': True},
            'last_name': {'required': True},
        }

    def validate_email(self, value):
        """Ensure email is unique."""
        if User.objects.filter(email=value.lower()).exists():
            raise serializers.ValidationError("A user with this email already exists.")
        return value.lower()

    def validate(self, attrs):
        """Ensure passwords match."""
        if attrs['password'] != attrs['password_confirm']:
            raise serializers.ValidationError({
                'password_confirm': "Passwords do not match."
            })
        return attrs

    def create(self, validated_data):
        """Create user with hashed password."""
        validated_data.pop('password_confirm')
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data['email'],
            first_name=validated_data.get('first_name', ''),
            last_name=validated_data.get('last_name', ''),
            password=validated_data['password']
        )
        return user


class UserSerializer(serializers.ModelSerializer):
    """Read-only user serializer for profile display."""
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name', 'date_joined']
        read_only_fields = fields


# ─── Resume Serializers ───────────────────────────────────────────────────────

class ResumeUploadSerializer(serializers.ModelSerializer):
    """Serializer for resume file upload."""
    class Meta:
        model = Resume
        fields = ['id', 'file', 'original_filename', 'uploaded_at']
        read_only_fields = ['id', 'original_filename', 'uploaded_at']

    def validate_file(self, value):
        """Validate the uploaded file is a PDF and within size limits."""
        if not value.name.lower().endswith('.pdf'):
            raise serializers.ValidationError("Only PDF files are allowed.")
        if value.size > 10 * 1024 * 1024:  # 10 MB
            raise serializers.ValidationError("File size must be under 10MB.")
        return value


class ResumeSerializer(serializers.ModelSerializer):
    """Full resume serializer with extracted data."""
    class Meta:
        model = Resume
        fields = ['id', 'original_filename', 'skills', 'uploaded_at']
        read_only_fields = fields


# ─── Interview Serializers ────────────────────────────────────────────────────

class QuestionSerializer(serializers.ModelSerializer):
    """Serializer for interview questions."""
    options = serializers.SerializerMethodField()
    answer = serializers.ReadOnlyField(source='correct_answer')

    class Meta:
        model = Question
        fields = ['id', 'question_number', 'question_text', 'is_mcq', 
                  'option_a', 'option_b', 'option_c', 'option_d', 'correct_answer', 'answer', 'options']
        read_only_fields = fields

    def get_options(self, obj):
        """Return options as a list for MCQ usage."""
        if not obj.is_mcq:
            return []
        opts = [obj.option_a, obj.option_b, obj.option_c, obj.option_d]
        return [o for o in opts if o]


class ResultSerializer(serializers.ModelSerializer):
    """Serializer for evaluation results."""
    question_number = serializers.SerializerMethodField()
    question_text = serializers.SerializerMethodField()
    answer_text = serializers.SerializerMethodField()

    class Meta:
        model = Result
        fields = ['id', 'question_number', 'question_text', 'answer_text',
                  'score', 'feedback', 'evaluated_at']
        read_only_fields = fields

    def get_question_number(self, obj):
        return obj.answer.question.question_number

    def get_question_text(self, obj):
        return obj.answer.question.question_text

    def get_answer_text(self, obj):
        return obj.answer.answer_text


class InterviewSessionListSerializer(serializers.ModelSerializer):
    """Serializer for listing interview sessions (history view)."""
    questions_count = serializers.SerializerMethodField()

    class Meta:
        model = InterviewSession
        fields = ['id', 'session_type', 'topic', 'status', 'overall_score',
                  'total_questions', 'questions_count', 'created_at', 'completed_at']
        read_only_fields = fields

    def get_questions_count(self, obj):
        return obj.questions.count()


class InterviewSessionDetailSerializer(serializers.ModelSerializer):
    """Detailed serializer for a single interview session with questions."""
    questions = QuestionSerializer(many=True, read_only=True)

    class Meta:
        model = InterviewSession
        fields = ['id', 'session_type', 'topic', 'status', 'overall_score',
                  'total_questions', 'questions', 'created_at', 'completed_at']
        read_only_fields = fields


class TopicInterviewSerializer(serializers.Serializer):
    """Serializer for topic-based interview initiation."""
    topic = serializers.CharField(max_length=100)
    num_questions = serializers.IntegerField(
        min_value=5, max_value=10, default=7,
        required=False
    )


class SubmitAnswersSerializer(serializers.Serializer):
    """Serializer for submitting answers to an interview session."""
    answers = serializers.ListField(
        child=serializers.DictField(),
        min_length=1,
        help_text='List of {question_id, answer_text} objects'
    )

    def validate_answers(self, value):
        """Validate each answer has required fields."""
        for i, answer in enumerate(value):
            if 'question_id' not in answer:
                raise serializers.ValidationError(
                    f"Answer {i+1} is missing 'question_id'."
                )
            if 'answer_text' not in answer or not answer['answer_text'].strip():
                raise serializers.ValidationError(
                    f"Answer {i+1} is missing or empty 'answer_text'."
                )
        return value
