from django.contrib.auth import logout
from django.shortcuts import redirect
from django.utils.deprecation import MiddlewareMixin

class AutoLogoutMiddleware(MiddlewareMixin):
    def process_request(self, request):
        if request.user.is_authenticated:
            print(f"Middleware checked user: {request.user.username}")  # Debugging

            # Ensure profile exists before checking `is_locked`
            if hasattr(request.user, 'profile') and getattr(request.user.profile, 'is_locked', False):
                print(f"User {request.user.username} is locked. Logging out...")  # Debugging
                logout(request)
                request.session.flush()  # Ensure session is completely cleared
                return redirect('login')  # Redirect to login page

        return None  # Allow request to proceed if no logout happens



# from django.contrib.auth import logout
# from django.shortcuts import redirect
# from django.utils.deprecation import MiddlewareMixin

# class AutoLogoutMiddleware(MiddlewareMixin):
#     def process_request(self, request):
#         if request.user.is_authenticated:
#             print(f"Middleware checked user: {request.user.username}")  # Debugging

#             # Ensure profile exists before checking `is_locked`
#             if hasattr(request.user, 'profile') and getattr(request.user.profile, 'is_locked', False):
#                 print(f"User {request.user.username} is locked. Logging out...")  # Debugging
#                 logout(request)
#                 request.session.flush()  # Ensure session is completely cleared
#                 return redirect('login')  # Redirect to login page
