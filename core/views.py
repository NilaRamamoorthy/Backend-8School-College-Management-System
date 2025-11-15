from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils.crypto import get_random_string
from django.utils import timezone

from .models import User, Student, Teacher, Course, Exam, Mark, Attendance

# ---------------------------
# Home Redirect
# ---------------------------
def home_redirect(request):
    return redirect('login')


# ---------------------------
# Custom Login
# ---------------------------
def custom_login(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            # Role-based redirect
            if user.user_type == 1:  # Admin
                return redirect('/admin/')
            elif user.user_type == 2:  # Teacher
                return redirect('teacher_dashboard')
            elif user.user_type == 3:  # Student
                return redirect('student_dashboard')
        else:
            messages.error(request, "Invalid username or password")
    return render(request, "login.html")


# ---------------------------
# Logout
# ---------------------------
@login_required
def custom_logout(request):
    logout(request)
    return redirect('login')


# ---------------------------
# Student Dashboard
# ---------------------------
@login_required
def student_dashboard(request):
    if request.user.user_type != 3:
        return redirect('home')

    # Get existing Student object or create one with unique roll_number
    student = getattr(request.user, 'student', None)

    if student is None:
        # Generate unique roll_number
        base_roll = f"R{request.user.id:03}"
        roll_number = base_roll
        counter = 1
        while Student.objects.filter(roll_number=roll_number).exists():
            roll_number = f"{base_roll}_{counter}"
            counter += 1

        pin = get_random_string(length=4, allowed_chars='0123456789')

        student = Student.objects.create(user=request.user, roll_number=roll_number, pin=pin)
        print(f"Created student: {student.roll_number}, PIN: {student.pin}")

    # Fetch marks and attendance
    marks = Mark.objects.filter(student=student)
    attendance = Attendance.objects.filter(student=student)

    context = {
        'student': student,
        'marks': marks,
        'attendance': attendance,
    }
    return render(request, 'student/dashboard.html', context)


# ---------------------------
# Teacher Dashboard
# ---------------------------
@login_required
def teacher_dashboard(request):
    if request.user.user_type != 2:
        return redirect('home')

    # Get or create Teacher object
    teacher, _ = Teacher.objects.get_or_create(user=request.user)
    courses = teacher.assigned_courses.all()

    # Handle marks & attendance updates
    if request.method == "POST":
        student_id = request.POST.get('student_id')
        course_id = request.POST.get('course_id')
        exam_id = request.POST.get('exam_id')
        mark_value = request.POST.get('marks')
        attendance_status = request.POST.get('attendance') == 'present'

        try:
            student = Student.objects.get(id=student_id)
            course = Course.objects.get(id=course_id)
        except (Student.DoesNotExist, Course.DoesNotExist):
            messages.error(request, "Invalid student or course.")
            return redirect('teacher_dashboard')

        # Update or create attendance
        Attendance.objects.update_or_create(
            student=student,
            course=course,
            date=timezone.now().date(),
            defaults={'status': attendance_status}
        )

        # Update or create marks
        if exam_id and mark_value:
            try:
                exam = Exam.objects.get(id=exam_id)
                Mark.objects.update_or_create(
                    student=student,
                    exam=exam,
                    defaults={'marks_obtained': mark_value}
                )
            except Exam.DoesNotExist:
                messages.error(request, "Invalid exam.")
                return redirect('teacher_dashboard')

        return redirect('teacher_dashboard')

    context = {
        'teacher': teacher,
        'courses': courses,
    }
    return render(request, 'teacher/dashboard.html', context)


# ---------------------------
# Parent Login
# ---------------------------
def parent_login(request):
    if request.method == "POST":
        roll_number = request.POST.get('roll_number')
        pin = request.POST.get('pin')
        try:
            student = Student.objects.get(roll_number=roll_number, pin=pin)

            # Fetch marks & attendance
            marks = Mark.objects.filter(student=student)
            attendance = Attendance.objects.filter(student=student)

            context = {
                'student': student,
                'marks': marks,
                'attendance': attendance
            }
            return render(request, 'parent/marks.html', context)
        except Student.DoesNotExist:
            return render(request, 'parent/login.html', {'error': 'Invalid Roll Number or PIN'})

    return render(request, 'parent/login.html')
