from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from verification.models import Vehicle, VerificationLog
from logs.models import LoginAttempt
from .models import AgentProfile
from .admin_views import admin_dashboard
from .views import manage_users, add_user, edit_user, delete_user, activate_user, deactivate_user

@login_required
def admin_dashboard(request):
    if request.user.user_type != 'admin':
        return redirect('agent_dashboard')
    
    # Dashboard statistics
    total_vehicles = Vehicle.objects.count()
    total_agents = AgentProfile.objects.filter(is_active=True).count()
    total_verifications = VerificationLog.objects.count()
    stolen_vehicles = Vehicle.objects.filter(is_stolen=True).count()
    
    # Recent login attempts
    recent_logins = LoginAttempt.objects.order_by('-timestamp')[:10]
    
    # Recent verifications
    recent_verifications = VerificationLog.objects.select_related('vehicle', 'agent').order_by('-timestamp')[:10]
    
    context = {
        'total_vehicles': total_vehicles,
        'total_agents': total_agents,
        'total_verifications': total_verifications,
        'stolen_vehicles': stolen_vehicles,
        'recent_logins': recent_logins,
        'recent_verifications': recent_verifications,
        'developer': 'Daniel Ekahinu',
        'current_time': timezone.now(),
    }
    
    return render(request, 'admin/dashboard.html', context)