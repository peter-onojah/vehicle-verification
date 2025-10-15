from django.contrib import admin
from .models import LoginAttempt

@admin.register(LoginAttempt)
class LoginAttemptAdmin(admin.ModelAdmin):
    list_display = ['username', 'ip_address', 'status', 'timestamp']
    list_filter = ['status', 'timestamp']
    search_fields = ['username', 'ip_address']
    readonly_fields = ['username', 'ip_address', 'user_agent', 'timestamp', 'status']
    list_per_page = 20
    
    def has_add_permission(self, request):
        return False  # Prevent manual addition of login attempts