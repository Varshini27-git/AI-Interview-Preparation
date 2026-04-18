"""
URL routing for the interviewapp.
Defines both template (page) URLs and API endpoints.
"""

from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from . import views

app_name = 'interviewapp'

urlpatterns = [
    # ─── Frontend Page Routes ──────────────────────────────────────────────────
    path('', views.home_view, name='home'),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('resume-upload/', views.resume_upload_view, name='resume_upload'),
    path('topics/', views.topic_select_view, name='topic_select'),
    path('interview/<int:session_id>/', views.interview_view, name='interview'),
    path('result/<int:session_id>/', views.result_view, name='result'),

    # ─── Authentication API Endpoints ──────────────────────────────────────────
    path('api/register/', views.RegisterAPIView.as_view(), name='api_register'),
    path('api/login/', TokenObtainPairView.as_view(), name='api_login'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='api_token_refresh'),
    path('api/profile/', views.UserProfileAPIView.as_view(), name='api_profile'),

    # ─── Resume & Interview API Endpoints ──────────────────────────────────────
    path('api/resume/upload/', views.ResumeUploadAPIView.as_view(), name='api_resume_upload'),
    path('api/interview/topic/', views.TopicInterviewAPIView.as_view(), name='api_topic_interview'),
    path('api/interview/history/', views.InterviewHistoryAPIView.as_view(), name='api_interview_history'),
    path('api/interview/<int:session_id>/', views.InterviewSessionDetailAPIView.as_view(), name='api_interview_detail'),
    path('api/interview/<int:session_id>/submit/', views.SubmitAnswersAPIView.as_view(), name='api_submit_answers'),
    path('api/interview/<int:session_id>/results/', views.InterviewResultsAPIView.as_view(), name='api_interview_results'),

    # ─── Utility API Endpoints ─────────────────────────────────────────────────
    path('api/topics/', views.TopicListAPIView.as_view(), name='api_topics'),
    
    # ─── MCQ Interview API Endpoints ──────────────────────────────────────────
    path('api/mcq-interview/', views.MCQInterviewAPIView.as_view(), name='api_mcq_interview'),
    path('api/submit-mcq/', views.SubmitMCQAPIView.as_view(), name='api_submit_mcq'),
    
    path('mcq-start/', views.mcq_start_page, name='mcq_start'),
    path('mcq/', views.mcq_page, name='mcq_page'),
    path('mcq-result/', views.mcq_result_page, name='mcq_result'),
]  
