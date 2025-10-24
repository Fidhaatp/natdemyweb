from import_export import resources, fields
from import_export.widgets import ForeignKeyWidget
from .models import Exam, Result, Subject

class ResultResource(resources.ModelResource):
    exam = fields.Field(
        column_name='exam',
        attribute='exam',
        widget=ForeignKeyWidget(Exam, field='title')  # ✅ Remove use_natural_primary=True
    )

    subject_of_exam = fields.Field(
        column_name='subject_of_exam',
        attribute='subject_of_exam',
        widget=ForeignKeyWidget(Subject, field='subject')  # ✅ Remove use_natural_primary=True
    )

    class Meta:
        model = Result
        fields = ('student_id', 'student_name', 'subject_of_exam', 'score', 'PP', 'grade', 'exam', 'date')
