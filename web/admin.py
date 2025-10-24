from django.contrib import admin
from .models import *
from django.contrib.auth.admin import UserAdmin
from django.utils.formats import date_format
from django.utils.safestring import mark_safe
import json
from django.utils.html import format_html
from import_export.admin import ImportExportModelAdmin
from .models import BosseExamRegistration, BossePublicExam,Nios_registration
from import_export import resources,fields

class CourseCategoryAdmin(admin.ModelAdmin):
    list_display = ('name',)


class CourseAdmin(admin.ModelAdmin):
    list_display = ('title', 'admin_photo', 'description', 'pdf')
    search_fields = ('title', 'description')
    list_filter = ('title',)


class BlogAdmin(admin.ModelAdmin):
    list_display = ('title', 'admin_photo', 'post', 'date')
    search_fields = ('title', 'post')
    list_filter = ('date',)


class CareerAdmin(admin.ModelAdmin):
    list_display = ('title', 'date', 'time', 'location')
    search_fields = ('title', 'location')
    list_filter = ('date', 'location')


class CareerContactAdmin(admin.ModelAdmin):
    list_display = ('name', 'course')


class ContactAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'message')
    search_fields = ('name', 'email')
    list_filter = ('name',)


class ScholarshipAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'date', 'admin_photo')


class ScholarshipCategoryAdmin(admin.ModelAdmin):
    list_display = ('name',)


class NotificationAdmin(admin.ModelAdmin):
    list_display = ('name',)


class YoutubeVideoAdmin(admin.ModelAdmin):
    list_display = ('title', 'video_url')


class ResultInline(admin.TabularInline):
    model = Result
    extra = 1


class SubjectAdmin(admin.ModelAdmin):
    list_display = ('subject', 'exam')
    inlines = [ResultInline]


class ResultAdmin(admin.ModelAdmin):
    list_display = (
        'student_name', 'subject_of_exam', 'student_id', 'score', 'PP', 'total_score_display', 
        'percentage_display', 'grade', 'exam', 'publish_date'
    )

    def total_score_display(self, obj):
        return obj.total_score()

    def percentage_display(self, obj):
        return f"{obj.percentage():.2f}%" if obj.percentage() is not None else "N/A"

    total_score_display.short_description = "Total Score"
    percentage_display.short_description = "Percentage"


class AssignmentSubjectInline(admin.TabularInline):
    model = AssignmentSubject
    extra = 1


class AssignmentClassAdmin(admin.ModelAdmin):
    list_display = ('name', 'get_subjects')
    search_fields = ('name',)


class AssignmentAdmin(admin.ModelAdmin):
    list_display = ('title', 'assignment_class', 'date')
    inlines = [AssignmentSubjectInline]


class ExamSubjectInline(admin.TabularInline):
    model = ExamSubject
    extra = 1


class ExamAdmin(admin.ModelAdmin):
    list_display = ('title', 'formatted_start_time', 'start_date', 'post', 'end_date')
    inlines = [ExamSubjectInline]

    def formatted_start_time(self, obj):
        if obj.start_time:
            return obj.start_time.strftime("%I:%M %p")  # 12-hour format
        return "-"

    formatted_start_time.short_description = "Start Time"


class ExamSubjectAdmin(admin.ModelAdmin):
    list_display = ('name', 'exam')


class ProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'email', 'number', 'class_name', 'course', 'is_locked')
    list_filter = ('is_locked',)
    actions = ['unlock_profiles', 'lock_profiles']

    @admin.action(description="Unlock selected profiles")
    def unlock_profiles(self, request, queryset):
        queryset.update(is_locked=False)

    @admin.action(description="Lock selected profiles")
    def lock_profiles(self, request, queryset):
        queryset.update(is_locked=True)


class ResultNotificationAdmin(admin.ModelAdmin):
    list_display = ('notification',)


class ExamtNotificationAdmin(admin.ModelAdmin):
    list_display = ('notification',)


@admin.register(NatdemyNotification)
class NatdemyNotificationAdmin(admin.ModelAdmin):
    list_display = ('title', 'date', 'is_active')
    list_filter = ('is_active', 'date')
    search_fields = ('title', 'content')


@admin.register(AcademicCategory)
class AcademicCategoryAdmin(admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)


@admin.register(AcademicSubCategory)
class AcademicSubCategoryAdmin(admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)


@admin.register(AcademicEvent)
class AcademicEventAdmin(admin.ModelAdmin):
    list_display = ('serial_number', 'event', 'category', 'sub_category', 'details')
    list_filter = ('category', 'sub_category')
    search_fields = ('event', 'details')

    def get_queryset(self, request):
        """Ensure related fields are prefetched for performance optimization."""
        return super().get_queryset(request).select_related('category', 'sub_category')

    def serial_number(self, obj):
        """Generate a serial number dynamically based on queryset order."""
        queryset = AcademicEvent.objects.order_by('id')
        ids = list(queryset.values_list('id', flat=True))
        return ids.index(obj.id) + 1

    serial_number.short_description = "Sl.No"


class TimetableSubjectInline(admin.TabularInline):
    model = TimetableSubject
    extra = 1


@admin.register(TimetableCategory)
class TimetableCategoryAdmin(admin.ModelAdmin):
    list_display = ("name",)



@admin.register(Timetable)
class TimetableAdmin(admin.ModelAdmin):
    list_display = ("category", "exam_name")
    inlines = [TimetableSubjectInline]


@admin.register(TimetableSubject)
class TimetableSubjectAdmin(admin.ModelAdmin):
    list_display = ("name", "date", "formatted_start_time", "formatted_end_time", "platform", "timetable")

    def formatted_start_time(self, obj):
        if obj.start_time:
            return obj.start_time.strftime("%I:%M %p")  # 12-hour format
        return "-"

    def formatted_end_time(self, obj):
        if obj.end_time:
            return obj.end_time.strftime("%I:%M %p")  # 12-hour format
        return "-"

    formatted_start_time.short_description = "Start Time"
    formatted_end_time.short_description = "End Time"


class PredictionSubjectInline(admin.TabularInline):  
    model = PredictionSubject
    extra = 1  
    fields = ["name", "course"]
    verbose_name = "Subject"
    verbose_name_plural = "Subjects"


@admin.register(PredictionSubject)
class PredictionSubjectAdmin(admin.ModelAdmin):
    list_display = ("name", "course")  
    list_filter = ("course",) 
    search_fields = ("name",)


@admin.register(PredictionCourse)
class PredictionCourseAdmin(admin.ModelAdmin):
    list_display = ("id", "stream", "name")
    list_filter = ("stream",)
    search_fields = ("name",)
    inlines = [PredictionSubjectInline]  


@admin.register(PredictionStream)
class PredictionStreamAdmin(admin.ModelAdmin):
    list_display = ("id", "name")


@admin.register(Prediction)
class PredictionAdmin(ImportExportModelAdmin):
    list_display = ("exam_id", "name", "phone_number", "stream", "course", "display_predicted_marks")
    list_filter = ("stream", "course")
    search_fields = ("exam_id", "name", "phone_number")

    def display_predicted_marks(self, obj):
        """Display predicted marks in a readable format."""
        if obj.predicted_marks:
            try:
                # ✅ Ensure predicted_marks is a string before loading JSON
                if isinstance(obj.predicted_marks, dict):  
                    marks = obj.predicted_marks  # Already a dictionary
                else:
                    marks = json.loads(obj.predicted_marks)  # Convert JSON string to dictionary
                
                return mark_safe("<br>".join(f"{subj}: {marks[subj]}" for subj in marks))
            except json.JSONDecodeError:
                return "Invalid JSON"
        return "-"

    display_predicted_marks.short_description = "Predicted Marks"


class GalleryImageAdmin(admin.ModelAdmin):
    list_display = ('title', 'uploaded_at', 'display_image')

    list_filter = ('uploaded_at',)
    search_fields = ('title',)

    def display_image(self, obj):
        return format_html('<img src="{}" width="100" height="auto" />', obj.image.url)

    display_image.short_description = 'Image Preview'

admin.site.register(GalleryImage, GalleryImageAdmin)    

# Registering models in the admin panel
admin.site.register(Profile, ProfileAdmin)
admin.site.register(ResultNotification, ResultNotificationAdmin)
admin.site.register(ExamNotification, ExamtNotificationAdmin)
admin.site.register(Exam, ExamAdmin)
admin.site.register(ExamSubject, ExamSubjectAdmin)
admin.site.register(AssignmentClass, AssignmentClassAdmin)
admin.site.register(Assignment, AssignmentAdmin)
admin.site.register(AssignmentSubject)
admin.site.register(Notification, NotificationAdmin)
admin.site.register(ScholarshipCategory, ScholarshipCategoryAdmin)
admin.site.register(CareerContact, CareerContactAdmin)
admin.site.register(YoutubeVideo, YoutubeVideoAdmin)
admin.site.register(Scholarship, ScholarshipAdmin)
admin.site.register(CourseCategory, CourseCategoryAdmin)
admin.site.register(Course, CourseAdmin)
admin.site.register(Blog, BlogAdmin)
admin.site.register(Career, CareerAdmin)
admin.site.register(Contact, ContactAdmin)
admin.site.register(Result, ResultAdmin)
admin.site.register(Subject, SubjectAdmin)



@admin.register(BosseRegistrationTime)
class BosseRegistrationTimeAdmin(admin.ModelAdmin):
    list_display = ('title', 'start_time', 'end_time')

@admin.register(BosseStream)
class BosseStreamAdmin(admin.ModelAdmin):
    list_display = ('name', 'subjects')

@admin.register(BosseRegistrationStream)
class BosseRegistrationStreamAdmin(admin.ModelAdmin):
    list_display = ('name', 'subjects')

class BosseExamRegistrationResource(resources.ModelResource):
    stream = fields.Field()
    image = fields.Field()
    class Meta:
        model = BosseExamRegistration
        fields = (
            'admission',
            'full_name',
            'father_name',
            'standerd',
            'stream',
            'phone_number',
            'image',
        )
        export_order = (
            'admission','full_name', 'father_name','standerd','stream','phone_number','image',
        )
    def dehydrate_stream(self, obj):
        return obj.stream
    def dehydrate_image(self, obj):
        if obj.image:
            return f"https://www.natdemy.com/media/{obj.image.name}"
        return ''


@admin.register(BosseExamRegistration)
class BosseExamRegistrationAdmin(ImportExportModelAdmin):
    resource_class = BosseExamRegistrationResource
    list_display = ('full_name', 'admission', 'standerd', 'stream', 'phone_number')
    search_fields = ('full_name', 'admission', 'father_name',)
    list_filter = ('standerd', 'stream')




# ##### Public Exam Registration #####

class BossePublicExamResource(resources.ModelResource):
    image = fields.Field()
    stream = fields.Field()

    class Meta:
        model = BossePublicExam
        fields = ('id', 'name', 'admission', 'phone_number', 'stream','image')  # Customize as needed
    def dehydrate_image(self, obj):
        if obj.image:
            return f"https://www.natdemy.com/media/{obj.image.name}"
        return ''

     

    def dehydrate_stream(self, obj):
        return obj.stream

@admin.register(BossePublicExam)
class BossePublicExamAdmin(ImportExportModelAdmin):  # Enables import and export
    resource_class = BossePublicExamResource
    list_display = ('name', 'admission', 'phone_number', 'stream')
    search_fields = ('name', 'admission', 'phone_number')
    list_filter = ('stream',)

@admin.register(BosseQuestion)
class BosseQuestionAdmin(admin.ModelAdmin):
    list_display = ('question', 'stream', 'question_type', 'exam_time')
    search_fields = ('question',)
    list_filter = ('stream', 'question_type', 'exam_time')

class BosseExamResultResource(resources.ModelResource):
    public_exam__name = fields.Field(column_name='Public Exam', readonly=True)
    question__question = fields.Field(column_name='Question', readonly=True)
    essay_response_url = fields.Field(column_name='Essay Image URL', readonly=True)
    stream__name = fields.Field(column_name='Stream Name', readonly=True)
    stream__subjects = fields.Field(column_name='Stream Subjects', readonly=True)

    class Meta:
        model = BosseExamResult
        fields = (
            'id',
            'public_exam__name',
            'stream__name',
            'stream__subjects',
            'question__question',
            'selected_answer',
            'is_correct',
            'marks_obtained',
            'essay_response_url',
        )
        export_order = fields

    def dehydrate_public_exam__name(self, obj):
        return obj.public_exam.name if obj.public_exam else ''

    def dehydrate_question__question(self, obj):
        return obj.question.question if obj.question else ''

    def dehydrate_essay_response_url(self, obj):
        if obj.essay_response:
            return f"https://www.natdemy.com/media/{obj.essay_response.name}"
        return ''

    def dehydrate_stream__name(self, obj):
        return obj.stream.name if obj.stream else ''

    def dehydrate_stream__subjects(self, obj):
        return obj.stream.subjects if obj.stream else ''


@admin.register(BosseExamResult)
class BosseExamResultAdmin(ImportExportModelAdmin):
    resource_class = BosseExamResultResource
    list_display = (
        'public_exam', 'question', 'selected_answer', 'stream__name',
        'is_correct', 'marks_obtained', 'preview_essay_image',
    )
    list_filter = ('is_correct', 'marks_obtained', 'stream')
    search_fields = ('public_exam__name', 'question__question', 'stream__name')

    def stream__name(self, obj):
        return obj.stream.name if obj.stream else ''
    stream__name.short_description = 'Stream'

    def preview_essay_image(self, obj):
        if obj.question.question_type == 'ESSAY' and obj.essay_response:
            return format_html('<a href="{}" target="_blank"><img src="{}" width="70"/></a>', obj.essay_response.url, obj.essay_response.url)
        return "—"
    preview_essay_image.short_description = "Essay Image"


# @admin.register(BosseExamResult)
# class BosseExamResultAdmin(ImportExportModelAdmin):
#     resource_class = BosseExamResultResource
#     list_display = (
#         'public_exam', 'question','selected_answer','stream__name','is_correct','marks_obtained','preview_essay_image',  # updated field name
#     )
#     list_filter = ('is_correct', 'marks_obtained')
#     search_fields = ('public_exam__name', 'question__question')

#     def preview_essay_image(self, obj):
#         if obj.question.question_type == 'ESSAY' and obj.essay_response:
#             return format_html('<a href="{}" target="_blank"><img src="{}" width="70"/></a>', obj.essay_response.url, obj.essay_response.url)
#         return "—"

#     preview_essay_image.short_description = "Essay Image"

@admin.register(BosseExamTime)
class BosseExamTimeAdmin(admin.ModelAdmin):
    list_display = ('title', 'start_time', 'end_time')
    search_fields = ('title',)


@admin.register(BosseExamProgress)
class BosseExamProgressAdmin(admin.ModelAdmin):
    list_display = ('public_exam', 'exam_time', 'registration_time', 'total_marks', 'is_round_completed', 'submitted_at')
    list_filter = ('is_round_completed', 'exam_time')
    search_fields = ('public_exam__name',)




## Nios registration

@admin.register(NiosStream)
class NiosStreamAdmin(admin.ModelAdmin):
    list_display = ('name', 'subjects')

class NiosPublicExamResource(resources.ModelResource):
    image = fields.Field()
    stream = fields.Field()

    class Meta:
        model = Nios_registration
        fields = ('id', 'name', 'admission', 'phone_number', 'stream','image')  # Customize as needed
    def dehydrate_image(self, obj):
        if obj.image:
            return f"https://www.natdemy.com/media/{obj.image.name}"
        return ''

     

    def dehydrate_stream(self, obj):
        return obj.stream


@admin.register(Nios_registration)
class Nios_registrationAdmin(ImportExportModelAdmin):  # Enables import and export
    resource_class = NiosPublicExamResource
    list_display = ('name', 'admission', 'phone_number', 'stream')
    search_fields = ('name', 'admission', 'phone_number')
    list_filter = ('stream',)

@admin.register(NiosQuestion)
class NiosQuestionAdmin(admin.ModelAdmin):
    list_display = ('question', 'stream', 'question_type', 'exam_time')
    search_fields = ('question',)
    list_filter = ('stream', 'question_type', 'exam_time')

class NiosExamResultResource(resources.ModelResource):
    public_exam__name = fields.Field(column_name='public_exam', attribute='public_exam', readonly=True)
    question__question = fields.Field(column_name='question', attribute='question', readonly=True)
    stream__name = fields.Field(column_name='stream_name', attribute='stream', readonly=True)
    stream__subjects = fields.Field(column_name='stream_subjects', readonly=True)
    essay_response_url = fields.Field(column_name='essay_response', readonly=True)

    class Meta:
        model = NiosExamResult
        fields = (
            'id', 'public_exam__name', 'question__question',
            'stream__name', 'stream__subjects',
            'selected_answer', 'is_correct',
            'marks_obtained', 'essay_response_url',
        )

    def dehydrate_stream__name(self, obj):
        return obj.stream.name if obj.stream else ''

    def dehydrate_stream__subjects(self, obj):
        return obj.stream.subjects if obj.stream else ''

    def dehydrate_public_exam__name(self, obj):
        return obj.public_exam.name if obj.public_exam else ''

    def dehydrate_question__question(self, obj):
        return obj.question.question if obj.question else ''

    def dehydrate_essay_response_url(self, obj):
        if obj.essay_response:
            return f"https://www.natdemy.com/media/{obj.essay_response.name}"
        return ''

        
# class NiosExamResultResource(resources.ModelResource):
#     public_exam__name = fields.Field(column_name='public_exam', attribute='public_exam', readonly=True)
#     question__question = fields.Field(column_name='question', attribute='question', readonly=True)
#     essay_response_url = fields.Field(column_name='essay_response', readonly=True)
#     stream__name = fields.Field(column_name='stream', attribute='stream', readonly=True)

#     def dehydrate_stream__name(self, obj):
#         return obj.stream.name if obj.stream else ''
#     class Meta:
#         model = NiosExamResult
#         fields = ('id', 'public_exam__name', 'question__question','stream__name', 'selected_answer', 'is_correct', 'marks_obtained', 'essay_response_url')
    
#     def dehydrate_public_exam__name(self, obj):
#         return obj.public_exam.name if obj.public_exam else ''

#     def dehydrate_question__question(self, obj):
#         return obj.question.question if obj.question else ''

#     def dehydrate_essay_response_url(self, obj):
#         if obj.essay_response:
#             return f"https://www.natdemy.com/media/{obj.essay_response.name}"
#         return ''

@admin.register(NiosExamResult)
class NiosExamResultAdmin(ImportExportModelAdmin):
    resource_class = NiosExamResultResource
    list_display = (
        'public_exam', 'question','selected_answer','stream__name','is_correct','marks_obtained','preview_essay_image',  # updated field name
    )
    list_filter = ('is_correct','stream__name', 'marks_obtained')
    search_fields = ('public_exam__name','stream__name', 'question__question')

    def preview_essay_image(self, obj):
        if obj.question.question_type == 'ESSAY' and obj.essay_response:
            return format_html('<a href="{}" target="_blank"><img src="{}" width="70"/></a>', obj.essay_response.url, obj.essay_response.url)
        return "—"

    preview_essay_image.short_description = "Essay Image"

@admin.register(NiosExamTime)
class NiosExamTimeAdmin(admin.ModelAdmin):
    list_display = ('title', 'start_time', 'end_time')
    search_fields = ('title',)


@admin.register(NiosExamProgress)
class NiosExamProgressAdmin(admin.ModelAdmin):
    list_display = ('public_exam', 'exam_time', 'registration_time', 'total_marks', 'is_round_completed', 'submitted_at')
    list_filter = ('is_round_completed', 'exam_time')
    search_fields = ('public_exam__name',)
