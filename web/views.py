from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse, JsonResponse
from .models import *
from .forms import *
from django.urls import reverse_lazy
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.forms import AuthenticationForm
import csv
from django.utils import timezone
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.urls import reverse_lazy
from django.views.generic.edit import CreateView
import json
from datetime import timedelta, timezone as dt_timezone
from django.utils import timezone
from openpyxl import Workbook
from django.urls import reverse
from django.contrib import messages
from django.utils import timezone


def index(request):
    context = {
        "is_index": True,
        "courses": Course.objects.all(),
        "notifications": Notification.objects.all(),
    }
    return render(request, "web/index.html", context)


def about(request):
    context = {"is_about": True}
    return render(request, "web/about.html", context)


def secondary(request):
    context = {
        "is_secondary": True,
        "courses": Course.objects.filter(category__category_type=1),
    }
    return render(request, "web/secondary.html", context)


def senior_secondary(request):
    context = {
        "is_senior_secondary": True,
        "courses": Course.objects.filter(category__category_type=2),
    }
    return render(request, "web/senior_secondary.html", context)


def ug(request):
    context = {
        "is_ug": True,
        "courses": Course.objects.filter(category__category_type=3),
    }
    return render(request, "web/ug.html", context)


def pg(request):
    context = {
        "is_pg": True,
        "courses": Course.objects.filter(category__category_type=4),
    }
    return render(request, "web/pg.html", context)


def course(request):
    context = {
        "is_course": True,
        "courses": Course.objects.all(),
    }
    return render(request, "web/course.html", context)


def course_detail(request, slug):
    course = get_object_or_404(Course, slug=slug)
    context = {
        "is_course_detail": True,
        "courses": Course.objects.all(),
        "course": course,
    }
    return render(request, "web/course_detail.html", context)


def career(request):
    form = CareerForm(request.POST or None)

    if request.method == "POST":
        if form.is_valid():
            form.save()
            response_data = {
                "status": "true",
                "title": "Successfully Submitted",
                "message": "Message successfully updated",
            }
        else:
            response_data = {
                "status": "false",
                "title": "Form validation error",
                "message": form.errors.as_json(),
            }
        return JsonResponse(response_data)

    context = {
        "is_career": True,
        "careers": Career.objects.all(),
        "form": form,
    }
    return render(request, "web/career.html", context)


def admission(request):
    context = {
        "is_admission": True,
        "courses": Course.objects.all(),
    }
    return render(request, "web/admission.html", context)


# @login_required
def assignment(request):
    categories = AssignmentClass.objects.all()
    category_id = request.GET.get("category_id", None)

    if category_id:
        assignments = Assignment.objects.filter(assignment_class_id=category_id)
    else:
        assignments = Assignment.objects.all()

    context = {
        "categories": categories,
        "assignments": assignments,
        "category_id": int(category_id) if category_id else None,
    }
    return render(request, "web/assignment.html", context)


# @login_required
def exam(request):
    now = timezone.localtime()  # Get current date and time
    exams = Exam.objects.filter(start_date__lte=now.date(), end_date__gte=now.date())
    notifications = ExamNotification.objects.all()
    context = {
        "is_exam": True,
        "exams": exams,
        "notifications": notifications,
    }
    return render(request, "web/exam.html", context)


def exam_detail(request, exam_id):
    exam = get_object_or_404(Exam, id=exam_id)
    now = timezone.localtime()

    # Show only subjects where the current date is within the subject's start and end date
    subjects = exam.exam_subjects.filter(
        date__lte=now.date(),
        end_date__gte=now.date()  # Ensure current date is before or on the end date
    )

    context = {
        "is_exam": True,
        "exam": exam,
        "subjects": subjects,
    }
    return render(request, "web/exam_details.html", context)



# @login_required
def result(request):
    results = None
    student_id = None
    total_score = 0
    percentage = None
    notifications = ResultNotification.objects.all()

    if request.method == "POST":
        student_id = request.POST.get("student_id")
        results = Result.objects.filter(student_id=student_id)

        if results.exists():
            total_score = sum(r.score + r.PP for r in results)
            max_total_score = sum(r.subject_of_exam.max_score for r in results)
            percentage = (total_score / max_total_score) * 100 if max_total_score else None
        else:
            results = None  # Ensures the template doesn't break

    return render(request, "web/result.html", {
        "results": results,
        "student_id": student_id,
        "total_score": total_score,
        "percentage": percentage,
        "notifications": notifications,
    })


def timetable(request):
    categories = TimetableCategory.objects.all()
    first_category = categories.first()  # Get the first category if available
    selected_category_id = request.GET.get('category', first_category.id if first_category else None)

    # Filter timetables based on the selected category
    timetables = Timetable.objects.prefetch_related("subjects").filter(category_id=selected_category_id)

    context = {
        "is_timetable": True,
        "categories": categories,
        "timetables": timetables,
        "selected_category": int(selected_category_id) if selected_category_id else None,
    }
    return render(request, "web/timetable.html", context)


def academic_calendar(request):
    categories = AcademicCategory.objects.all()
    first_category = categories.first()  # Get the first category if available
    category_id = request.GET.get('category', first_category.id if first_category else None)

    # Get subcategories based on the selected category
    sub_categories = AcademicSubCategory.objects.filter(category_id=category_id)
    first_sub_category = sub_categories.first()  # Get the first subcategory if available
    sub_category_id = request.GET.get('sub_category', first_sub_category.id if first_sub_category else None)

    # Filter events based on selected category and subcategory
    events = AcademicEvent.objects.filter(category_id=category_id)
    if sub_category_id:
        events = events.filter(sub_category_id=sub_category_id)

    context = {
        "is_academic_calendar": True,
        "events": events.order_by("id"),  # Ordering by ID instead of date
        "categories": categories,
        "sub_categories": sub_categories,
        "selected_category": category_id,
        "selected_sub_category": sub_category_id,
    }
    return render(request, "web/academic_calendar.html", context)


def learning_resources(request):
    context = {
        "is_learning_resources": True,
    }
    return render(request, "web/learning_resources.html", context)


def studentid(request):
    context = {
        "is_studentid": True,
    }
    return render(request, "web/studentid.html", context)


def notification(request):
    notifications = NatdemyNotification.objects.filter(is_active=True).order_by('-date')
    context = {
        "is_notification": True,
        "notifications": notifications,
    }
    return render(request, "web/notification.html", context)


def video_gallery(request):
    youtubevideos = YoutubeVideo.objects.all()
    context = {
        "youtubevideos": youtubevideos,
    }
    return render(request, "web/video_gallery.html", context)


@login_required
def scholarship(request):
    categories = ScholarshipCategory.objects.all()
    category_id = request.GET.get("category_id", None)

    if category_id is not None:
        category_id = int(category_id)

    if category_id:
        scholarships = Scholarship.objects.filter(category_id=category_id)
    else:
        scholarships = Scholarship.objects.all()

    context = {
        "categories": categories,
        "scholarships": scholarships,
        "category_id": category_id,
    }
    return render(request, "web/scholarship.html", context)


def gallery_view(request):
    images = GalleryImage.objects.all()
    return render(request, 'web/gallery.html', {'images': images})


def blog(request):
    context = {
        "is_blog": True,
        "blogs": Blog.objects.all(),
    }
    return render(request, "web/blog.html", context)


def blog_details(request, slug):
    blog = get_object_or_404(Blog, slug=slug)
    context = {
        "is_blog_details": True,
        "blogs": Blog.objects.all(),
        "blog": blog,
    }
    return render(request, "web/blog_details.html", context)


def contact(request):
    form = ContactForm(request.POST or None)

    if request.method == "POST":
        if form.is_valid():
            form.save()
            response_data = {
                "status": "true",
                "title": "Successfully Submitted",
                "message": "Message successfully updated",
            }
        else:
            response_data = {
                "status": "false",
                "title": "Form validation error",
                "message": form.errors.as_json(),
            }
        return JsonResponse(response_data)

    context = {
        "is_contact": True,
        "form": form,
    }
    return render(request, "web/contact.html", context)


class RegisterView(CreateView):
    form_class = CustomUserCreationForm
    template_name = 'registration/register.html'
    success_url = reverse_lazy('web:login')

    def form_valid(self, form):
        user = form.save()

        # Print cleaned data to debug
        print(form.cleaned_data)

        # Continue with saving profile
        profile, created = Profile.objects.get_or_create(user=user)
        profile.email = form.cleaned_data['email']
        profile.number = form.cleaned_data['number']
        profile.class_name = form.cleaned_data['class_name']
        profile.course = form.cleaned_data['course']
        profile.save(update_fields=['email', 'number', 'class_name', 'course'])

        return super().form_valid(form)


@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(
            user=instance,
            email=instance.email,
            class_name="",
            course=""
        )


@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    if hasattr(instance, 'profile'):
        profile = instance.profile
        if not profile.email:
            profile.email = instance.email
        profile.save(update_fields=['email'])


def login_view(request):
    form = AuthenticationForm(request, data=request.POST or None)
    if request.method == 'POST':
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = authenticate(request, username=username, password=password)
            if user:
                login(request, user)
                return redirect('web:index')  # Redirect to home page
            else:
                messages.error(request, 'Invalid username or password')
    return render(request, 'registration/login.html', {'form': form})


def logout_view(request):
    logout(request)
    return redirect('web:index')


VALID_GRADES = ["A+", "A", "B+", "B", "C+", "C", "D+", "D"]

def submit_prediction(request):
    streams = PredictionStream.objects.all()

    if request.method == "POST":
        form = PredictionForm(request.POST)

        if form.is_valid():
            prediction = form.save(commit=False)

            predicted_marks_data = request.POST.get("predicted_marks", "{}")

            try:
                marks_dict = json.loads(predicted_marks_data)

                # Validate grades
                for subject, grade in marks_dict.items():
                    if grade not in VALID_GRADES:
                        return JsonResponse({"error": f"Invalid grade '{grade}' for subject '{subject}'"}, status=400)

                prediction.predicted_marks = marks_dict
            except json.JSONDecodeError:
                return JsonResponse({"error": "Invalid predicted marks format"}, status=400)

            prediction.save()
            return JsonResponse({"message": "Prediction submitted successfully!"}, status=200)
        else:
            return JsonResponse({"errors": form.errors}, status=400)

    form = PredictionForm()
    return render(request, "web/prediction_form.html", {"form": form, "streams": streams})


def get_courses(request, stream_id):
    courses = PredictionCourse.objects.filter(stream_id=stream_id).values("id", "name")
    return JsonResponse(list(courses), safe=False)

def get_subjects(request, course_id):
    subjects = PredictionSubject.objects.filter(course_id=course_id).values("id", "name")
    return JsonResponse(list(subjects), safe=False)




### register_form


def registration_form(request):
    current_time = timezone.now()

    # Check if registration window is open
    try:
        registration_window = BosseRegistrationTime.objects.get(
            start_time__lte=current_time, 
            end_time__gte=current_time
        )
    except BosseRegistrationTime.DoesNotExist:
        return redirect('web:registration_closed')

    # Setup session timing for expiry tracking
    if 'form_open_time' not in request.session:
        request.session['form_open_time'] = current_time.isoformat()

    form_open_time = timezone.datetime.fromisoformat(
        request.session['form_open_time']
    ).replace(tzinfo=dt_timezone.utc)

    expiry_time = form_open_time + timedelta(hours=10)

    # Handle POST
    if request.method == 'POST':
        if current_time > expiry_time:
            return JsonResponse({
                'success': False,
                'message': 'Your session has expired. Please start a new registration.',
                'redirect_url': reverse('web:registration_closed'),
            }, status=403)

        form = ExamRegisterForm(request.POST, request.FILES)
        if form.is_valid():
            try:
                form.save()
                del request.session['form_open_time']
                return JsonResponse({
                    'success': True,
                    'redirect_url': reverse('web:registration_completed')
                })
            except Exception as e:
                return JsonResponse({
                    'success': False,
                    'message': 'Could not complete registration. Please try again.',
                    'errors': {'system': [str(e)]}
                }, status=500)

        errors = {field: error_list for field, error_list in form.errors.items()}
        return JsonResponse({'success': False, 'errors': errors}, status=400)

    # Redirect on GET if session expired
    if current_time > expiry_time:
        return redirect('web:registration_closed')

    # Normal GET response
    form = ExamRegisterForm()
    return render(request, "web/registration_form.html", {
        "form": form,
        "registration_end_time": registration_window.end_time,
        "form_expiry_time": expiry_time.isoformat(),
    })

# def registration_form(request):
#     current_time = timezone.now()

#     try:
#         registration_window = BosseRegistrationTime.objects.get(start_time__lte=current_time, end_time__gte=current_time)
#     except BosseRegistrationTime.DoesNotExist:
#         return render(request, "web/registration_closed.html", {
#             "message": "Registration time is over."
#         })

#     if 'form_open_time' not in request.session:
#         request.session['form_open_time'] = current_time.isoformat()

#     form_open_time = timezone.datetime.fromisoformat(request.session['form_open_time'])
#     form_open_time = form_open_time.replace(tzinfo=dt_timezone.utc)
#     expiry_time = form_open_time + timedelta(minutes=15)

#     if request.method == 'POST':
#         if current_time > expiry_time:
#             return JsonResponse({'success': False, 'message': 'Your time to complete registration has expired.'}, status=403)

#         form = ExamRegisterForm(request.POST, request.FILES)
#         if form.is_valid():
#             instance = form.save()

#             # Create Excel file
#             wb = Workbook()
#             ws = wb.active
#             ws.title = "Exam Registrations"

#             # Add header row
#             ws.append([
#                 'Admission No', 'Full Name', 'Father Name', 'Standard',
#                 'Stream', 'Phone Number', 'Image Path'
#             ])

            # Optional: export only latest
            # data = [instance]
            # Optional: export all data
    #         data = BosseExamRegistration.objects.all()

    #         for reg in data:
    #             ws.append([
    #                 reg.admission,
    #                 reg.full_name,
    #                 reg.father_name,
    #                 reg.standerd,
    #                 reg.stream.name,  # Assumes Stream has a __str__ method
    #                 reg.phone_number,
    #                 reg.image.url if reg.image else ''
    #             ])

    #         response = HttpResponse(
    #             content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    #         )
    #         response['Content-Disposition'] = 'attachment; filename=exam_registrations.xlsx'
    #         wb.save(response)

    #         del request.session['form_open_time']
    #         return response

    #     return JsonResponse({'success': False, 'errors': form.errors}, status=400)

    # form = ExamRegisterForm()
    # return render(request, "web/registration_form.html", {
    #     "form": form,
    #     "registration_end_time": registration_window.end_time,
    #     "form_expiry_time": expiry_time.isoformat(),
    # })
def registration_completed(request):
    return render(request, "web/registration_completed.html")

def registration_closed(request):
    return render(request, "web/registration_closed.html")

def registration(request):
    return render(request, "web/registration.html")



####### question

def exams(request):
    context = {"is_exams": True}
    return render(request, "web/exams.html", context)

def public_exam(request):
    days = list(range(1, 32))
    months = [
        'January', 'February', 'March', 'April', 'May', 'June',
        'July', 'August', 'September', 'October', 'November', 'December'
    ]
    years = list(range(datetime.datetime.now().year, datetime.datetime.now().year - 50, -1))

    dob_day = dob_month = dob_year = None

    if request.method == "POST":
        form = PublicExamRegisterForm(request.POST, request.FILES)
        dob_day = request.POST.get('dob_day')
        dob_month = request.POST.get('dob_month')
        dob_year = request.POST.get('dob_year')

        dob = None
        if dob_day and dob_month and dob_year:
            try:
                dob = datetime.date(int(dob_year), int(dob_month), int(dob_day))
            except ValueError:
                form.add_error(None, "Invalid date of birth.")
        else:
            form.add_error(None, "Date of birth is required.")

        if form.is_valid() and dob:
            exam = form.save(commit=False)
            exam.date_of_birth = dob
            exam.save()
            return redirect('web:public_exam_questions', exam_id=exam.id)
    else:
        form = PublicExamRegisterForm()

    return render(request, 'web/public_exam.html', {
        'form': form,
        'days': days,
        'months': months,
        'years': years,
        'dob_day_selected': dob_day,
        'dob_month_selected': dob_month,
        'dob_year_selected': dob_year
    })
    
def public_exam_questions(request, exam_id):
    public_exam = get_object_or_404(BossePublicExam, id=exam_id)
    questions = BosseQuestion.objects.filter(stream=public_exam.stream)

    try:
        exam_time = BosseExamTime.objects.get(stream=public_exam.stream)
    except BosseExamTime.DoesNotExist:
        return render(request, 'web/exam_closed.html', {
            'message': 'Exam schedule for your stream is not set. Please contact admin.'
        })

    now = timezone.now()

    if now < exam_time.start_time:
        return render(request, 'web/exam_closed.html', {
            'message': 'The exam has not yet started for your stream.'
        })

    if now > exam_time.end_time:
        return render(request, 'web/exam_closed.html', {
            'message': 'The exam period for your stream is over.'
        })

    if public_exam.exam_start_time is None:
        public_exam.exam_start_time = now
        public_exam.exam_time = exam_time
        public_exam.save()

    deadline = public_exam.exam_start_time + timedelta(hours=3)

    if BosseExamProgress.objects.filter(public_exam=public_exam, is_round_completed=True).exists():
        return render(request, 'web/exam_closed.html', {
            'message': 'You have already submitted your exam.'
        })

    if request.method != 'POST' and now > deadline:
        return render(request, 'web/exam_closed.html', {
            'message': 'Your personal 3-hour exam window has expired.'
        })

    time_remaining = int((deadline - now).total_seconds())

    if request.method == 'POST':
        total_score = 0
        exam_results = []

        for question in questions:
            result_data = {
                'public_exam': public_exam,
                'question': question,
                'stream': public_exam.stream,  # ✅ Set the stream here
                'is_correct': False,
                'marks_obtained': 0
            }

            if question.question_type == 'MCQ':
                selected_answer = request.POST.get(f"question_{question.id}")
                result_data['selected_answer'] = selected_answer
                if selected_answer == question.correct_answer:
                    result_data['is_correct'] = True
                    result_data['marks_obtained'] = 1
                    total_score += 1
            elif question.question_type == 'ESSAY':
                essay_file = request.FILES.get(f"question_{question.id}_essay")
                if essay_file:
                    result_data['essay_response'] = essay_file

            exam_results.append(BosseExamResult(**result_data))

        BosseExamResult.objects.bulk_create(exam_results)

        BosseExamProgress.objects.create(
            public_exam=public_exam,
            exam_time=exam_time,
            registration_time=timezone.now(),
            total_marks=total_score,
            is_round_completed=True
        )

        messages.success(request, "Your exam has been submitted successfully.")
        return redirect('web:exam_completed')

    return render(request, 'web/question.html', {
        'exam': public_exam,
        'questions': questions,
        'time_remaining': time_remaining
    })
   

def submit_exam(request):
    questions = BosseQuestion.objects.all()  # or filter based on exam

    if request.method == 'POST':
        for question in questions:
            if question.question_type == 'MCQ':
                answer = request.POST.get(f'question_{question.id}')
                if answer:
                    BosseExamResult.objects.create(
                        user=request.user,
                        question=question,
                        answer_text=answer
                    )

            elif question.question_type == 'ESSAY':
                image = request.FILES.get(f'question_{question.id}_essay')
                if image:
                    BosseExamResult.objects.create(
                        user=request.user,
                        question=question,
                        answer_file=image
                    )

        # Optional: redirect to thank you page or result page
        return redirect('exam_submitted')

    # GET request fallback (show form again or redirect)
    return redirect('exam_page')

def exam_completed(request):
    return render(request, "web/exam_completed.html")

    


## nois exam



def nios_registration(request):
    # Days, months, and years for DOB selection
    days = list(range(1, 32))
    months = [
        'January', 'February', 'March', 'April', 'May', 'June',
        'July', 'August', 'September', 'October', 'November', 'December'
    ]
    years = list(range(datetime.datetime.now().year, datetime.datetime.now().year - 50, -1))

    # Initialize dob_day, dob_month, and dob_year with None for GET request
    dob_day = dob_month = dob_year = None

    if request.method == "POST":
        form = NiosRegisterForm(request.POST, request.FILES)

        # Get DOB parts from POST
        dob_day = request.POST.get('dob_day')
        dob_month = request.POST.get('dob_month')
        dob_year = request.POST.get('dob_year')

        # Initialize dob as None
        dob = None

        # Only process if day, month, and year are all provided
        if dob_day and dob_month and dob_year:
            try:
                dob = datetime.date(int(dob_year), int(dob_month), int(dob_day))
            except ValueError:
                form.add_error(None, "Invalid date of birth.")
        else:
            form.add_error(None, "Date of birth is required.")

        # If the form is valid and dob is valid, save the form
        if form.is_valid() and dob:
            exam = form.save(commit=False)
            exam.date_of_birth = dob
            exam.save()
            return redirect('web:nios_exam_questions', exam_id=exam.id)
    else:
        form = NiosRegisterForm()

    # Return context with form and DOB selections
    return render(request, 'web/nios_register.html', {
        'form': form,
        'days': days,
        'months': months,
        'years': years,
        'dob_day_selected': dob_day,
        'dob_month_selected': dob_month,
        'dob_year_selected': dob_year
    })



def nios_exam_questions(request, exam_id):
    public_exam = get_object_or_404(Nios_registration, id=exam_id)
    questions = NiosQuestion.objects.filter(stream=public_exam.stream)

    # Get the exam time for the stream
    try:
        exam_time = NiosExamTime.objects.get(stream=public_exam.stream)
    except NiosExamTime.DoesNotExist:
        return render(request, 'web/exam_closed.html', {
            'message': 'Exam schedule for your stream is not set. Please contact the administrator.'
        })

    now = timezone.now()

    # Check if exam time window has started
    if exam_time.start_time and now < exam_time.start_time:
        return render(request, 'web/exam_closed.html', {
            'message': 'The exam has not started yet for your stream.'
        })

    # Check if exam time window has ended
    if exam_time.end_time and now > exam_time.end_time:
        return render(request, 'web/exam_closed.html', {
            'message': 'The official exam window has ended for your stream.'
        })

    # First access: set personal exam start time
    if public_exam.exam_start_time is None:
        public_exam.exam_start_time = now
        public_exam.exam_time = exam_time
        public_exam.save()

    # Check 3-hour personal exam deadline
    deadline = public_exam.exam_start_time + timedelta(hours=3)

    if NiosExamProgress.objects.filter(public_exam=public_exam, is_round_completed=True).exists():
        return render(request, 'web/exam_closed.html', {
            'message': 'You have already submitted your exam.'
        })

    if request.method != 'POST' and now > deadline:
        return render(request, 'web/exam_closed.html', {
            'message': 'Your 3-hour exam window has expired.'
        })

    time_remaining = int((deadline - now).total_seconds())

    # ✅ POST - Submission Logic
    if request.method == 'POST':
        total_score = 0
        exam_results = []

        for question in questions:
            result_data = {
                'public_exam': public_exam,
                'question': question,
                'stream': question.stream,  # ✅ Assign correct stream
                'is_correct': False,
                'marks_obtained': 0
            }

            if question.question_type == 'MCQ':
                selected_answer = request.POST.get(f"question_{question.id}")
                result_data['selected_answer'] = selected_answer
                if selected_answer == question.correct_answer:
                    result_data['is_correct'] = True
                    result_data['marks_obtained'] = question.marks or 1
                    total_score += result_data['marks_obtained']

            elif question.question_type == 'ESSAY':
                essay_file = request.FILES.get(f"question_{question.id}_essay")
                if essay_file:
                    result_data['essay_response'] = essay_file

            exam_results.append(NiosExamResult(**result_data))

        # Save results
        NiosExamResult.objects.bulk_create(exam_results)

        # Mark exam as completed
        NiosExamProgress.objects.create(
            public_exam=public_exam,
            exam_time=exam_time,
            registration_time=timezone.now(),
            total_marks=total_score,
            is_round_completed=True
        )

        messages.success(request, "Your exam has been submitted successfully.")
        return redirect('web:exam_completed')

    # GET – Load exam interface
    return render(request, 'web/nios_question.html', {
        'exam': public_exam,
        'questions': questions,
        'time_remaining': time_remaining
    })


def spinning_wheel(request):
    context = {
        "is_spinning_wheel": True,
    }
    return render(request, "web/spinning.html", context)


def index_ml(request):
    context = {
        "is_index": True,
        "courses": Course.objects.all(),
        "notifications": Notification.objects.all(),
    }
    return render(request, "web/index_ml.html", context)