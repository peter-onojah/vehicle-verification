import logging
from .models import LoginAttempt

logger = logging.getLogger(__name__)

class LoginAttemptMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        
        # Log login attempts
        if request.path == '/accounts/login/' and request.method == 'POST':
            username = request.POST.get('username', '')
            ip_address = self.get_client_ip(request)
            user_agent = request.META.get('HTTP_USER_AGENT', '')
            
            if hasattr(request, 'user') and request.user.is_authenticated:
                status = 'success'
            else:
                status = 'failed'
            
            LoginAttempt.objects.create(
                username=username,
                ip_address=ip_address,
                user_agent=user_agent,
                status=status
            )
            
            logger.info(f"Login attempt: {username} from {ip_address} - {status}")
        
        return response

    def get_client_ip(self, request):
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip