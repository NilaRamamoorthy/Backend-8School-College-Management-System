from django.urls import path
from . import views
from django.contrib.auth import views as auth_views

urlpatterns = [
    path('', views.home_redirect, name='home'),

    # Login & Logout
    path('login/', views.custom_login, name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='login'), name='logout'),

    # Student
    path('student/dashboard/', views.student_dashboard, name='student_dashboard'),

    # Teacher
    path('teacher/dashboard/', views.teacher_dashboard, name='teacher_dashboard'),

    # Parent
    path('parent/login/', views.parent_login, name='parent_login'),
]
