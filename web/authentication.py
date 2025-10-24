from django.contrib.auth.backends import ModelBackend
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.contrib.auth import get_user_model

UserModel = get_user_model()

class LockedProfileBackend(ModelBackend):
    def authenticate(self, request, username=None, password=None, **kwargs):
        try:
            user = UserModel.objects.get(username=username)
            
            # Check if the user is locked
            if hasattr(user, 'profile') and user.profile.is_locked:
                raise ValidationError("Your account is locked. Please contact the admin.")
            
            # Check password
            if user.check_password(password):
                return user
            
            return None  # If password is incorrect

        except UserModel.DoesNotExist:
            return None

    def user_can_authenticate(self, user):
     return (
        super().user_can_authenticate(user) and 
        (not hasattr(user, 'profile') or not getattr(user.profile, 'is_locked', False))
    )

