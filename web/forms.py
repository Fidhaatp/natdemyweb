# forms.py
from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from django.forms import ModelForm
from django.forms.widgets import EmailInput
from django.forms.widgets import NumberInput
from django.forms.widgets import Textarea
from django.forms.widgets import TextInput, DateInput, Select
from .models import Contact,CareerContact, Profile, Prediction, PredictionStream, PredictionCourse
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import BosseExamRegistration, BossePublicExam,Nios_registration
import datetime
from django.forms.widgets import SelectDateWidget


class ContactForm(ModelForm):
    class Meta:
        model = Contact
        fields = "__all__"

        widgets = {
            "course": TextInput(
                attrs={"class": "form-control", "placeholder": "Course"}
            ),
            "name": TextInput(
                attrs={"class": "form-control", "placeholder": "Enter your Name"}
            ),
            "number": NumberInput(
                attrs={"class": "form-control", "placeholder": "Enter your Number"}
            ),
            "email": EmailInput(
                attrs={"class": "form-control", "placeholder": "Enter your Email"}
            ),
            "message": Textarea(
                attrs={"class": "form-control", "placeholder": "Message"}
            ),
        }


class CareerForm(ModelForm):
    class Meta:
        model = CareerContact
        fields = "__all__"

        widgets = {
            "course": TextInput(
                attrs={"class": "form-control", "placeholder": "Course"}
            ),
            "name": TextInput(
                attrs={"class": "form-control", "placeholder": "Enter your Name"}
            ),
            "number": NumberInput(
                attrs={"class": "form-control", "placeholder": "Enter your Number"}
            ),
            "email": EmailInput(
                attrs={"class": "form-control", "placeholder": "Enter your Email"}
            ),
            "message": Textarea(
                attrs={"class": "form-control", "placeholder": "Message"}
            ),
        }


class CustomUserCreationForm(UserCreationForm):
    email = forms.EmailField(required=True)
    number = forms.CharField(max_length=20, required=True)
    class_name = forms.CharField(max_length=50, required=True)
    course = forms.CharField(max_length=50, required=True)

    class Meta:
        model = User
        fields = ("username", "email", "password1", "password2", "class_name", "course", "number")


    def clean_email(self):
        email = self.cleaned_data.get("email")
        if Profile.objects.filter(email=email, is_locked=True).exists():
            raise forms.ValidationError("Your account is locked. Please contact the office .")
        return email


class PredictionForm(forms.ModelForm):
    name = forms.CharField(required=True, max_length=255)
    phone_number = forms.CharField(required=True, max_length=15)

    class Meta:
        model = Prediction
        fields = ["name", "phone_number", "exam_id", "date_of_birth", "stream", "course", "predicted_marks"]







class ExamRegisterForm(forms.ModelForm):
    dateofbirth = forms.DateField(
        input_formats=['%d%m%Y'],
        required=False,
        widget=forms.TextInput(attrs={'placeholder': 'DDMMYYYY', 'class': 'form-control'})
    )

    class Meta:
        model = BosseExamRegistration
        fields = [
            'admission', 'dateofbirth', 'full_name', 'father_name',
            'standerd', 'stream', 'phone_number', 'image', 'email'
        ]
        widgets = {
            'admission': forms.TextInput(attrs={'placeholder': 'Enter Admission Number', 'class': 'form-control'}),
            'full_name': forms.TextInput(attrs={'placeholder': 'Enter Full Name', 'class': 'form-control'}),
            'father_name': forms.TextInput(attrs={"placeholder": "Enter Father's Name", 'class': 'form-control'}),
            'standerd': forms.TextInput(attrs={'placeholder': 'Enter Standard/Class', 'class': 'form-control'}),
            'stream': forms.Select(attrs={'class': 'form-control'}),
            'phone_number': forms.TextInput(attrs={'placeholder': 'Enter Phone Number', 'class': 'form-control'}),
            'image': forms.ClearableFileInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'placeholder': 'Enter Email', 'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super(ExamRegisterForm, self).__init__(*args, **kwargs)
        self.fields['stream'].empty_label = "Select Stream"

    def clean(self):
        cleaned_data = super().clean()
        admission = cleaned_data.get("admission")
        phone_number = cleaned_data.get("phone_number")
        image = self.files.get('image')

        if admission and BosseExamRegistration.objects.filter(admission=admission).exists():
            self.add_error("admission", "This admission number is already registered.")

        if phone_number and BosseExamRegistration.objects.filter(phone_number=phone_number).exists():
            self.add_error("phone_number", "This phone number is already registered.")

        if image:
            if image.size > 2 * 1024 * 1024:
                self.add_error("image", "Image size must not exceed 2MB.")

        return cleaned_data





## publicExam

class PublicExamRegisterForm(forms.ModelForm):
    date_of_birth = forms.DateField(widget=SelectDateWidget(years=range(1975, 2006)), required=False)

    class Meta:
        model = BossePublicExam
        fields = [
            'admission', 'name', 
            'stream', 'phone_number', 'image','date_of_birth'
        ]
        widgets = {
            'admission': forms.TextInput(attrs={'placeholder': 'Enter Admission Number', 'class': 'form-control'}),
            'name': forms.TextInput(attrs={'placeholder': 'Enter Full Name', 'class': 'form-control'}),
            'stream': forms.Select(attrs={'class': 'form-control'}),
            'phone_number': forms.TextInput(attrs={'placeholder': 'Enter Phone Number', 'class': 'form-control'}),
            'image': forms.ClearableFileInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super(PublicExamRegisterForm, self).__init__(*args, **kwargs)
        self.fields['stream'].empty_label = "Select Stream"

    def clean(self):
        cleaned_data = super().clean()
        admission = cleaned_data.get("admission")
        phone_number = cleaned_data.get("phone_number")
        image = self.files.get('image')

        # Validate uniqueness (update this model name if needed)
        # if admission and BossePublicExam.objects.filter(admission=admission).exists():
        #     self.add_error("admission", "This admission number is already registered.")

        # if phone_number and BossePublicExam.objects.filter(phone_number=phone_number).exists():
        #     self.add_error("phone_number", "This phone number is already registered.")

        # if image:
        #     if image.size > 2 * 1024 * 1024:  # 2MB
        #         self.add_error("image", "Image size must not exceed 2MB.")

        # return cleaned_data


class NiosRegisterForm(forms.ModelForm):
    date_of_birth = forms.DateField(widget=SelectDateWidget(years=range(1975, 2006)), required=False)

    class Meta:
        model = Nios_registration
        fields = [
            'admission', 'name', 
            'stream', 'phone_number', 'image', 'date_of_birth'
        ]
        widgets = {
            'admission': forms.TextInput(attrs={'placeholder': 'Enter Admission Number', 'class': 'form-control'}),
            'name': forms.TextInput(attrs={'placeholder': 'Enter Full Name', 'class': 'form-control'}),
            'stream': forms.Select(attrs={'class': 'form-control'}),
            'phone_number': forms.TextInput(attrs={'placeholder': 'Enter Phone Number', 'class': 'form-control'}),
            'image': forms.ClearableFileInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super(NiosRegisterForm, self).__init__(*args, **kwargs)
        self.fields['stream'].empty_label = "Select Stream"

    
