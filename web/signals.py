from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth import logout
from django.contrib.auth.models import User
from django.contrib.sessions.models import Session
from django.utils.timezone import now
from .models import Profile

@receiver(post_save, sender=Profile)
def logout_locked_users(sender, instance, **kwargs):
    """Log out users immediately when they are locked"""
    if instance.is_locked:
        print(f"Logging out user: {instance.user.username}")  # Debugging
        # Find all active sessions for this user
        sessions = Session.objects.filter(expire_date__gte=now())
        for session in sessions:
            data = session.get_decoded()
            if data.get('_auth_user_id') == str(instance.user.id):
                session.delete()  # Remove the session -> Logs the user out!
