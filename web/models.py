from django.db import models
from tinymce.models import HTMLField
from django.utils.safestring import mark_safe
from django.utils.text import slugify
from django.utils.timezone import now
from django.contrib.auth.models import AbstractUser
from django.contrib.auth.models import User
from django.utils import timezone
from django.db.models.signals import post_save
from django.dispatch import receiver


class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    email = models.EmailField()
    number = models.CharField(max_length=20 , blank=True, null=True) 
    class_name = models.CharField(max_length=50)
    course = models.CharField(max_length=50)
    is_locked = models.BooleanField(default=False)

    def __str__(self):
        return self.user.username


class CourseCategory(models.Model):
    CATEGORY_TYPES = (
        (1, 'Secondary'),
        (2, 'Senior Secondary'),
        (3, 'UG'),
        (4, 'PG'),
    )
    name = models.CharField(max_length=150)
    category_type = models.IntegerField(choices=CATEGORY_TYPES)

    def __str__(self):
        return self.name
    

class Course(models.Model):
    category = models.ForeignKey(CourseCategory, on_delete=models.CASCADE, related_name='courses', blank=True, null=True)
    title = models.CharField(max_length=150)
    slug = models.SlugField(unique=True, max_length=200, blank=True)
    image = models.ImageField(upload_to='Course')
    description = models.TextField()
    lessons = models.CharField(max_length=50)
    students = models.CharField(max_length=50)
    pdf = models.FileField(upload_to='course-pdf', blank=True)
    paragraph = HTMLField()

    def admin_photo(self):
        if self.image:
            return mark_safe(f'<img src="{self.image.url}" width="50"/>')
        return "(No Image)"

    admin_photo.short_description = 'Image'

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title


class CareerSubmit(models.Model):
    name = models.CharField(max_length=100)
    number = models.CharField(max_length=20)
    email = models.EmailField()
    course = models.CharField(max_length=100)
    message = models.TextField()

    def __str__(self):
        return self.name


class Career(models.Model):
    title = models.CharField(max_length=150)
    slug = models.SlugField(unique=True, max_length=200, blank=True)
    image = models.ImageField(upload_to='Career')
    date = models.DateField(blank=True)
    time = models.TimeField(null=True, blank=True)
    location = models.CharField(max_length=255, default="Unknown")

    def admin_photo(self):
        if self.image:
            return mark_safe(f'<img src="{self.image.url}" width="50"/>')
        return "(No Image)"

    admin_photo.short_description = 'Image'

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title


class ScholarshipCategory(models.Model):
    name = models.CharField(max_length=150)

    def __str__(self):
        return self.name

    
class Scholarship(models.Model):
    title = models.CharField(max_length=150)
    category = models.ForeignKey(ScholarshipCategory, on_delete=models.CASCADE, related_name='scholarships')
    image = models.ImageField(upload_to='scholarships/')
    post = models.CharField(max_length=150)
    date = models.DateField()
    paragraph = HTMLField()

    def admin_photo(self):
        if self.image:
            return mark_safe(f'<img src="{self.image.url}" width="50"/>')
        return "(No Image)"

    admin_photo.short_description = 'Image'

    def __str__(self):
        return self.title
    

class Exam(models.Model):
    title = models.CharField(max_length=150)
    post = models.CharField(max_length=150)
    start_date = models.DateField(blank=True, null=True)  # Exam start date
    start_time = models.TimeField(blank=True, null=True)  # Exam start time
    end_date = models.DateField(blank=True, null=True)  # Exam finish date
    paragraph = HTMLField()

    def __str__(self):
        return self.title
    

class ExamSubject(models.Model):
    name = models.CharField(max_length=150, blank=True, null=True)
    pdf = models.FileField(upload_to="Exam", blank=True, null=True)
    exam = models.ForeignKey(Exam, on_delete=models.CASCADE, related_name='exam_subjects', blank=True, null=True)
    date = models.DateField(blank=True, null=True)  # Start date
    time = models.TimeField(blank=True, null=True)  # Start time
    end_date = models.DateField(blank=True, null=True)  # Add an end date field

    def __str__(self):
        return self.name




class AssignmentClass(models.Model):
    name = models.CharField(max_length=150, blank=True, null=True)

    def __str__(self):
        return self.name

    def get_subjects(self):
        """ Get all subjects related to this class through assignments. """
        subjects = AssignmentSubject.objects.filter(assignment__assignment_class=self)
        subject_names = set(subjects.values_list("name", flat=True))
        return ", ".join(subject_names) if subject_names else "No Subjects"

# Assignment Model
class Assignment(models.Model):
    title = models.CharField(max_length=150, blank=True, null=True)
    assignment_class = models.ForeignKey(AssignmentClass, on_delete=models.CASCADE, related_name='assignments', blank=True, null=True)
    date = models.DateField(blank=True, null=True)
    paragraph = HTMLField()

    def __str__(self):
        return f"{self.assignment_class.name} - {self.title}" if self.assignment_class else self.title

# Assignment Subject Model
class AssignmentSubject(models.Model):
    name = models.CharField(max_length=150, blank=True, null=True)
    pdf = models.FileField(upload_to="assignments/", blank=True, null=True)
    assignment = models.ForeignKey(Assignment, on_delete=models.CASCADE, related_name="subjects", blank=True, null=True)

    def __str__(self):
        return self.name
    

class Subject(models.Model):
    subject = models.CharField(max_length=50, blank=True, null=True)
    max_score = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True)
    exam = models.ForeignKey(Exam, related_name='subjects', on_delete=models.CASCADE, blank=True, null=True)

    def __str__(self):
        return f"{self.subject} ({self.exam.title})" if self.exam else self.subject


class Result(models.Model):
    exam = models.ForeignKey(Exam, related_name='results', on_delete=models.CASCADE)
    student_id = models.CharField(max_length=20, blank=True, null=True)
    student_name = models.CharField(max_length=150, blank=True, null=True)
    subject_of_exam = models.ForeignKey(Subject, related_name='results', on_delete=models.CASCADE, blank=True, null=True)
    score = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True)
    grade = models.CharField(max_length=10, blank=True, null=True)
    PP = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True)

    # Scheduling Fields
    publish_date = models.DateField(blank=True, null=True)  # Start Date
    publish_time = models.TimeField(blank=True, null=True)  # Start Time
    end_date = models.DateField(blank=True, null=True)  # End Date

    def is_published(self):
        """Check if the result is available for viewing"""
        now = timezone.now().date()
        return self.publish_date and self.end_date and (self.publish_date <= now <= self.end_date)

    def total_score(self):
        return (self.score or 0) + (self.PP or 0)

    def percentage(self):
        if self.subject_of_exam and self.subject_of_exam.max_score:
            return (self.total_score() / self.subject_of_exam.max_score) * 100
        return None

    def __str__(self):
        return f"{self.student_name} - {self.subject_of_exam.subject if self.subject_of_exam else 'No Subject'} - {self.score}"


class ResultNotification(models.Model):
    notification = models.CharField(max_length=150)

    def __str__(self):
        return self.notification

class ExamNotification(models.Model):
    notification = models.CharField(max_length=150)

    def __str__(self):
        return self.notification


class Notification(models.Model):
    name = models.CharField(max_length=150)

    def __str__(self):
        return self.name


class YoutubeVideo(models.Model):
    title = models.CharField(max_length=200)
    thumbnail = models.URLField()
    video_url = models.URLField()

    def __str__(self):
        return self.title


class Blog(models.Model):
    title = models.CharField(max_length=150)
    slug = models.SlugField(unique=True, max_length=200, blank=True)
    image = models.ImageField(upload_to='blog')
    tag = models.CharField(max_length=50)
    post = models.CharField(max_length=150)
    date = models.DateField()
    paragraph = HTMLField()

    def admin_photo(self):
        if self.image:
            return mark_safe(f'<img src="{self.image.url}" width="50"/>')
        return "(No Image)"

    admin_photo.short_description = 'Image'

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title


class Contact(models.Model):
    name = models.CharField(max_length=100)
    number = models.CharField(max_length=20)
    email = models.EmailField()
    message = models.TextField()

    def __str__(self):
        return self.name


class CareerContact(models.Model):
    name = models.CharField(max_length=100)
    number = models.CharField(max_length=20)
    email = models.EmailField()
    course = models.CharField(max_length=50)
    message = models.TextField()

    def __str__(self):
        return self.name


class NatdemyNotification(models.Model):
    title = models.CharField(max_length=200)
    content = models.TextField()
    date = models.DateField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.title
    

class AcademicCategory(models.Model):
    name = models.CharField(max_length=100, unique=True, blank=True, null=True)

    def __str__(self):
        return self.name


class AcademicSubCategory(models.Model):
    name = models.CharField(max_length=100, blank=True, null=True)
    category = models.ForeignKey(
        AcademicCategory,
        on_delete=models.CASCADE,
        related_name="sub_categories",
        blank=True,
        null=True
    )

    def __str__(self):
        return self.name
    

class AcademicEvent(models.Model):
    category = models.ForeignKey(
        AcademicCategory,
        on_delete=models.CASCADE,
        related_name="events",
        blank=True,
        null=True
    )
    sub_category = models.ForeignKey(
        AcademicSubCategory, 
        on_delete=models.CASCADE,
        related_name="events",
        blank=True,
        null=True
    )
    # date = models.DateField()
    event = models.CharField(max_length=255)
    month = models.CharField(max_length=50, blank=True, null=True)
    details = models.TextField()

    def __str__(self):
        return f"{self.event}"  
    

class TimetableCategory(models.Model):
    name = models.CharField(max_length=100, unique=True, blank=True, null=True)

    def __str__(self):
        return self.name

class Timetable(models.Model):
    category = models.ForeignKey(
        TimetableCategory, 
        on_delete=models.CASCADE, 
        related_name="timetables", blank=True, null=True
    )
    exam_name = models.CharField(max_length=100, blank=True, null=True)

    def __str__(self):
        return f"{self.category.name} Timetable"

class TimetableSubject(models.Model):
    timetable = models.ForeignKey(
        Timetable, 
        on_delete=models.CASCADE, 
        related_name="subjects"
    )
    name = models.CharField(max_length=100, blank=True, null=True)
    date = models.DateField(blank=True, null=True)
    start_time = models.TimeField(blank=True, null=True)
    end_time = models.TimeField(blank=True, null=True)
    platform = models.CharField(max_length=50, blank=True, null=True)

    def __str__(self):
        return f"{self.name} - {self.date} ({self.start_time} - {self.end_time})"



class PredictionStream(models.Model):
    name = models.CharField(max_length=255)

    def __str__(self):
        return self.name

class PredictionCourse(models.Model):
    stream = models.ForeignKey(PredictionStream, on_delete=models.CASCADE)
    name = models.CharField(max_length=255)

    def __str__(self):
        return self.name

class PredictionSubject(models.Model):
    name = models.CharField(max_length=255)
    course = models.ForeignKey(PredictionCourse, on_delete=models.CASCADE)

    def __str__(self):
        return self.name

class Prediction(models.Model):
    name = models.CharField(max_length=255)  # Required
    phone_number = models.CharField(max_length=15)  # Required
    exam_id = models.CharField(max_length=50)
    date_of_birth = models.DateField( blank=True, null=True)
    stream = models.ForeignKey(PredictionStream, on_delete=models.CASCADE)
    course = models.ForeignKey(PredictionCourse, on_delete=models.CASCADE)
    predicted_marks = models.JSONField()

    def __str__(self):
        return self.name
    


class GalleryImage(models.Model):
    title = models.CharField(max_length=200, blank=True, null=True)
    image = models.ImageField(upload_to='gallery/', blank=True, null=True)
    uploaded_at = models.DateTimeField(auto_now_add=True, blank=True, null=True)

    def __str__(self):
        return self.title


# Exam Registraion

class BosseRegistrationTime(models.Model):
    title = models.CharField(max_length=100, blank=True, null=True)
    start_time = models.DateTimeField(blank=True, null=True)
    end_time = models.DateTimeField(blank=True, null=True)

    def __str__(self):
        return self.title if self.title else f"{self.start_time} to {self.end_time}"


class BosseStream(models.Model):
    name = models.CharField(max_length=100)
    subjects = models.TextField(help_text="Comma-separated subjects")

    def __str__(self):
        return f"{self.name} ({self.subjects})"

class BosseRegistrationStream(models.Model):
    name = models.CharField(max_length=100,blank=True, null=True)
    subjects = models.TextField(help_text="Comma-separated subjects")

    def __str__(self):
        return f"{self.name} ({self.subjects})"

class BosseExamRegistration(models.Model):
    MEDIUM_CHOICES = (
        ('English', 'English'),
        ('Hindi', 'Hindi'),
    )

    admission = models.CharField(max_length=50)
    dateofbirth = models.DateField(blank=True, null=True)
    email = models.EmailField(blank=True, null=True)
    full_name = models.CharField(max_length=100)
    father_name = models.CharField(max_length=100)
    standerd = models.CharField(max_length=100)
    stream = models.ForeignKey('BosseRegistrationStream', on_delete=models.CASCADE)

    phone_number = models.CharField(max_length=12)
    image = models.ImageField(upload_to='registration/')
    medium = models.CharField(max_length=10, choices=MEDIUM_CHOICES, default='English')  # ✅ Add this line

    def __str__(self):
        return self.full_name



############## Exam Registration ##


class BosseExamTime(models.Model):
    stream = models.OneToOneField('BosseStream', on_delete=models.CASCADE, null=True, blank=True)  # One time per stream
    title = models.CharField(max_length=100, blank=True, null=True)
    start_time = models.DateTimeField(blank=True, null=True)
    end_time = models.DateTimeField(blank=True, null=True)

    def __str__(self):
        return self.title

class BossePublicExam(models.Model):
    admission = models.CharField(max_length=50)
    name = models.CharField(max_length=70)
    phone_number = models.CharField(max_length=12)
    stream = models.ForeignKey('BosseStream', on_delete=models.CASCADE)
    image = models.ImageField(upload_to='exam_images/')
    date_of_birth = models.DateField(blank=True, null=True)
    exam_time = models.ForeignKey(BosseExamTime, on_delete=models.SET_NULL, blank=True, null=True)
    exam_start_time = models.DateTimeField(blank=True, null=True)

    def __str__(self):
        return self.name

class BosseQuestion(models.Model):
    QUESTION_TYPES = [
        ('MCQ', 'Multiple Choice'),
        ('ESSAY', 'Essay'),
    ]
    stream = models.ForeignKey('BosseStream', on_delete=models.CASCADE, blank=True, null=True)
    exam_time = models.ForeignKey('BosseExamTime', on_delete=models.CASCADE, related_name="exams", blank=True, null=True)
    question = models.TextField(blank=True, null=True)
    question_type = models.CharField(max_length=10, choices=QUESTION_TYPES, default='MCQ')
    question_image = models.ImageField(upload_to='question_images/', blank=True, null=True)
    optionA = models.CharField(max_length=550, blank=True, null=True)
    optionB = models.CharField(max_length=550, blank=True, null=True)
    optionC = models.CharField(max_length=550, blank=True, null=True)
    optionD = models.CharField(max_length=550, blank=True, null=True)
    correct_answer = models.CharField(max_length=550, blank=True, null=True)
    essay_answer = models.ImageField(upload_to='essay_answers/', blank=True, null=True)
    marks = models.IntegerField(default=0)

    def __str__(self):
        return self.question or "Question"

class BosseExamResult(models.Model):
    stream = models.ForeignKey('BosseStream', on_delete=models.CASCADE, blank=True, null=True)
    public_exam = models.ForeignKey('BossePublicExam', on_delete=models.CASCADE, null=True, blank=True)
    question = models.ForeignKey(BosseQuestion, on_delete=models.CASCADE)
    selected_answer = models.CharField(max_length=550, blank=True, null=True)
    essay_response = models.ImageField(upload_to='essay_responses/', blank=True, null=True)
    is_correct = models.BooleanField(default=False)
    marks_obtained = models.IntegerField(default=0)

    def __str__(self):
        return f"{self.public_exam} - Q{self.question.id}"

class BosseExamProgress(models.Model):
    public_exam = models.ForeignKey(BossePublicExam, on_delete=models.CASCADE, null=True, blank=True)
    exam_time = models.ForeignKey(BosseExamTime, on_delete=models.CASCADE, null=True, blank=True)
    registration_time = models.DateTimeField(null=True, blank=True)
    total_marks = models.IntegerField(default=0)
    is_round_completed = models.BooleanField(default=False)
    submitted_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.public_exam.name} Progress"




### NIOS Registration ###


class NiosStream(models.Model):
    name = models.CharField(max_length=100)
    subjects = models.TextField(help_text="Comma-separated subjects")

    def __str__(self):
        return f"{self.name} ({self.subjects})"

class NiosExamTime(models.Model):
    stream = models.OneToOneField('NiosStream', on_delete=models.CASCADE, null=True, blank=True)  # One time per stream
    title = models.CharField(max_length=100, blank=True, null=True)  # Optional
    start_time = models.DateTimeField(blank=True, null=True)
    end_time = models.DateTimeField(blank=True, null=True)

    def __str__(self):
        return self.title if self.title else f"{self.start_time} to {self.end_time}"


class Nios_registration(models.Model):
    admission = models.CharField( max_length=50)
    name = models.CharField(max_length=70)
    phone_number = models.CharField(max_length=12)
    stream = models.ForeignKey(NiosStream, on_delete=models.CASCADE)
    image = models.ImageField(upload_to='exam_images/')
    date_of_birth = models.DateField(blank=True, null=True)
    exam_start_time = models.DateTimeField(null=True, blank=True)  # NEW FIELD
    exam_time = models.ForeignKey(NiosExamTime, on_delete=models.SET_NULL, blank=True, null=True)


    def __str__(self):
        return self.name




class NiosQuestion(models.Model):
    QUESTION_TYPES = [
        ('MCQ', 'Multiple Choice'),
        ('ESSAY', 'Essay'),
    ]

    stream = models.ForeignKey('NiosStream', on_delete=models.CASCADE, blank=True, null=True)
    exam_time = models.ForeignKey('NiosExamTime', on_delete=models.CASCADE, related_name="exams", blank=True, null=True)
    question = models.TextField(blank=True, null=True)
    question_type = models.CharField(max_length=10, choices=QUESTION_TYPES, default='MCQ')
    question_image = models.ImageField(upload_to='question_images/', blank=True, null=True)

    optionA = models.CharField(max_length=550, blank=True, null=True)
    optionB = models.CharField(max_length=550, blank=True, null=True)
    optionC = models.CharField(max_length=550, blank=True, null=True)
    optionD = models.CharField(max_length=550, blank=True, null=True)
    correct_answer = models.CharField(max_length=550, blank=True, null=True)
    essay_answer = models.ImageField(upload_to='essay_answers/', blank=True, null=True)
    marks = models.IntegerField(default=0)

    def __str__(self):
        return self.question or "Question"


class NiosExamResult(models.Model):
    stream = models.ForeignKey('NiosStream', on_delete=models.CASCADE, blank=True, null=True)
    public_exam = models.ForeignKey('Nios_registration', on_delete=models.CASCADE, null=True, blank=True)
    question = models.ForeignKey(NiosQuestion, on_delete=models.CASCADE)
    selected_answer = models.CharField(max_length=550, blank=True, null=True)  # For MCQ
    essay_response = models.ImageField(upload_to='essay_responses/', blank=True, null=True)  # For ESSAY
    is_correct = models.BooleanField(default=False)
    marks_obtained = models.IntegerField(default=0)

    def __str__(self):
        return f"{self.public_exam} - Q{self.question.id}"

class NiosExamProgress(models.Model):
    public_exam = models.ForeignKey(Nios_registration, on_delete=models.CASCADE, null=True, blank=True)
    exam_time = models.ForeignKey(NiosExamTime, on_delete=models.CASCADE, null=True, blank=True)
    registration_time = models.DateTimeField(null=True, blank=True)
    total_marks = models.IntegerField(default=0)
    is_round_completed = models.BooleanField(default=False)
    submitted_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.public_exam.name} Progress"