from django.db import models
from django.contrib.auth.models import AbstractUser

# -----------------------------
# Custom User Model
# -----------------------------
class User(AbstractUser):
    USER_TYPE_CHOICES = (
        (1, 'Admin'),
        (2, 'Teacher'),
        (3, 'Student'),
        (4, 'Parent'),  # optional
    )
    user_type = models.PositiveSmallIntegerField(choices=USER_TYPE_CHOICES, default=3)

    def __str__(self):
        return f"{self.username} ({self.get_user_type_display()})"


# -----------------------------
# Student Model
# -----------------------------
class Student(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    roll_number = models.CharField(max_length=20, unique=True)
    pin = models.CharField(max_length=6)  # 4-6 digit PIN for parent login
    courses = models.ManyToManyField('Course', blank=True)

    def __str__(self):
        return f"{self.user.first_name} {self.user.last_name} ({self.roll_number})"


# -----------------------------
# Teacher Model
# -----------------------------
class Teacher(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)

    def __str__(self):
        return self.user.get_full_name()

    # To get all courses assigned to teacher:
    # teacher.assigned_courses.all()
    # (uses related_name from Course model)


# -----------------------------
# Course Model
# -----------------------------
class Course(models.Model):
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=10, unique=True)
    teacher = models.ForeignKey(
        Teacher,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='assigned_courses'  # avoids reverse relation clash
    )

    def __str__(self):
        return f"{self.name} ({self.code})"


# -----------------------------
# Exam Model
# -----------------------------
class Exam(models.Model):
    name = models.CharField(max_length=100)
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    date = models.DateField()

    def __str__(self):
        return f"{self.name} - {self.course.name}"


# -----------------------------
# Mark Model
# -----------------------------
class Mark(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    exam = models.ForeignKey(Exam, on_delete=models.CASCADE)
    marks_obtained = models.FloatField()

    class Meta:
        unique_together = ('student', 'exam')  # prevent duplicate entries

    def __str__(self):
        return f"{self.student.user.get_full_name()} - {self.exam.name}: {self.marks_obtained}"


# -----------------------------
# Attendance Model
# -----------------------------
class Attendance(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    date = models.DateField()
    status = models.BooleanField()  # True = Present, False = Absent

    class Meta:
        unique_together = ('student', 'course', 'date')  # prevent duplicates

    def __str__(self):
        return f"{self.student.user.get_full_name()} - {self.course.name} on {self.date}: {'Present' if self.status else 'Absent'}"
