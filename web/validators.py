from django.core.exceptions import ValidationError

class SimplePasswordValidator:
    def validate(self, password, user=None):
        if len(password) < 4:
            raise ValidationError("Password must be at least 4 characters long.")
        
    def get_help_text(self):
        return "Your password must be at least 4 characters long."
