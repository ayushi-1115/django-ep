from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from django.db.models import Count

class CourseQuerySet(models.QuerySet):
    def active(self):
        return self.filter(is_active=True)

    def with_student(self, user):
        return self.filter(students__id=user.id)

    def annotate_counts(self):
        return self.annotate(num_students=Count('students'))

class CourseManager(models.Manager):
    def get_queryset(self):
        return CourseQuerySet(self.model, using=self._db)

    def active(self):
        return self.get_queryset().active()

    def popular(self, limit=10):
        return self.get_queryset().annotate_counts().order_by('-num_students')[:limit]

class Course(models.Model):
    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=220, unique=True, blank=True)
    description = models.TextField(blank=True)
    instructor = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='courses')
    students = models.ManyToManyField(User, through='Enrollment', related_name='enrolled_courses', blank=True)
    image = models.ImageField(upload_to='course_images/%Y/%m/', blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    objects = CourseManager()

    class Meta:
        ordering = ['title']
        verbose_name = 'Course'
        verbose_name_plural = 'Courses'
        indexes = [
            models.Index(fields=['slug']),
        ]

    def __str__(self):
        return self.title

    def enroll(self, user, status='active'):
        return Enrollment.objects.create(course=self, student=user, status=status)

    def student_count(self):
        return self.students.count()

    def is_user_enrolled(self, user):
        return self.students.filter(pk=user.pk).exists()


ENROLLMENT_STATUS = (
    ('active', 'Active'),
    ('completed', 'Completed'),
    ('dropped', 'Dropped'),
)

class Enrollment(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='enrollments')
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='enrollments')
    status = models.CharField(max_length=20, choices=ENROLLMENT_STATUS, default='active')
    enrolled_at = models.DateTimeField(default=timezone.now)
    grade = models.DecimalField(max_digits=4, decimal_places=2, null=True, blank=True)

    class Meta:
        unique_together = ('course', 'student')
        ordering = ['-enrolled_at']
        indexes = [
            models.Index(fields=['student', 'course']),
        ]

    def __str__(self):
        return f"{self.student.username} -> {self.course.title} ({self.status})"

    def mark_completed(self):
        self.status = 'completed'
        self.save(update_fields=['status'])

class Assignment(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='assignments')
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    file = models.FileField(upload_to='assignments/%Y/%m/%d/', blank=True, null=True)
    uploaded_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-uploaded_at']

    def __str__(self):
        return f"{self.title} ({self.course.title})"
