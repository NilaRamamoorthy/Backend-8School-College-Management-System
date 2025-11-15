from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, Student, Teacher, Course, Exam, Mark, Attendance

# -----------------------------
# Custom User Admin
# -----------------------------
class UserAdmin(BaseUserAdmin):
    list_display = ('username', 'email', 'first_name', 'last_name', 'user_type', 'is_staff')
    list_filter = ('user_type', 'is_staff', 'is_superuser')
    fieldsets = BaseUserAdmin.fieldsets + (
        (None, {'fields': ('user_type',)}),
    )

admin.site.register(User, UserAdmin)


# -----------------------------
# Student Admin
# -----------------------------
class StudentAdmin(admin.ModelAdmin):
    list_display = ('user', 'roll_number', 'pin')
    search_fields = ('user__username', 'roll_number', 'user__first_name', 'user__last_name')

admin.site.register(Student, StudentAdmin)


# -----------------------------
# Teacher Admin
# -----------------------------
class TeacherAdmin(admin.ModelAdmin):
    list_display = ('user',)
    search_fields = ('user__username', 'user__first_name', 'user__last_name')

admin.site.register(Teacher, TeacherAdmin)


# -----------------------------
# Course Admin
# -----------------------------
class CourseAdmin(admin.ModelAdmin):
    list_display = ('name', 'code', 'teacher')
    search_fields = ('name', 'code', 'teacher__user__first_name', 'teacher__user__last_name')

admin.site.register(Course, CourseAdmin)


# -----------------------------
# Exam Admin
# -----------------------------
class ExamAdmin(admin.ModelAdmin):
    list_display = ('name', 'course', 'date')
    list_filter = ('course', 'date')

admin.site.register(Exam, ExamAdmin)


# -----------------------------
# Mark Admin
# -----------------------------
class MarkAdmin(admin.ModelAdmin):
    list_display = ('student', 'exam', 'marks_obtained')
    list_filter = ('exam__course',)

admin.site.register(Mark, MarkAdmin)


# -----------------------------
# Attendance Admin
# -----------------------------
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ('student', 'course', 'date', 'status')
    list_filter = ('course', 'date', 'status')

admin.site.register(Attendance, AttendanceAdmin)
