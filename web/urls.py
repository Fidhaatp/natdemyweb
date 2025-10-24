from django.urls import path
from django.contrib.auth import views as auth_views
from . import views  # Import views from the 'web' app
from django.contrib.auth.views import LoginView, LogoutView
# from .views import download_results
app_name = 'web'

urlpatterns = [
    # Public pages
    path("", views.index, name="index"),
    path("ml/", views.index_ml, name="index_ml"),
    path("about/", views.about, name="about"),
    path("secondary/", views.secondary, name="secondary"),
    path("senior_secondary/", views.senior_secondary, name="senior_secondary"),
    path("ug/", views.ug, name="ug"),
    path("pg/", views.pg, name="pg"),
    path("course/", views.course, name="course"),
    path("courses/<slug:slug>/", views.course_detail, name="course_detail"),
    path("career/", views.career, name="career"),
    path("admission/", views.admission, name="admission"),
    path("exam/", views.exam, name="exam"),  # Exam list page
    path("exam/<int:exam_id>/", views.exam_detail, name="exam_detail"), 
    path("result/", views.result, name="result"),
    path("Youtube-Lives/", views.video_gallery, name="video_gallery"),
    path("assignment/", views.assignment, name="assignment"),
    path("scholarship/", views.scholarship, name="scholarship"),
    path("timetable/", views.timetable, name="timetable"),
    path("academic_calendar/", views.academic_calendar, name="academic_calendar"),
    path("learning_resources/", views.learning_resources, name="learning_resources"),
    path("studentid/", views.studentid, name="studentid"),
    path("notification/", views.notification, name="notification"),
    path('gallery/', views.gallery_view, name='gallery'),
    path("blog/", views.blog, name="blog"),
    path("blog/<slug:slug>/", views.blog_details, name="blog_details"),
    path("contact/", views.contact, name="contact"),

    # Authentication
    path('register/', views.RegisterView.as_view(), name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    # path("download-results/<str:student_id>/", views.download_results, name="download_results")

    path("submit-prediction/", views.submit_prediction, name="submit_prediction"),
    path("get-courses/<int:stream_id>/", views.get_courses, name="get_courses"),
    path("get-subjects/<int:course_id>/", views.get_subjects, name="get_subjects"),

    # registration form

    path("registration/", views.registration, name="registration"),
    path("registration_form/", views.registration_form, name="registration_form"),
    path("registration_completed/", views.registration_completed, name="registration_completed"),
    path("registration_closed/", views.registration_closed, name="registration_closed"),

    # exam registration
    path('exams/', views.exams, name='exams'),
    path('public_exam/', views.public_exam, name='public_exam'),
    path('exam/public/<int:exam_id>/questions/', views.public_exam_questions, name='public_exam_questions'),
    path("exam_completed/", views.exam_completed, name="exam_completed"),


    ## Nios Registration
    path("nios_registration/", views.nios_registration, name="nios_registration"),
    path('exam/nios/<int:exam_id>/questions/', views.nios_exam_questions, name='nios_exam_questions'),

    path("spinning-wheel/", views.spinning_wheel, name="spinning_wheel"),
]    
