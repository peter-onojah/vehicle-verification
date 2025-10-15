from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.contrib.auth.forms import UserCreationForm
from verification.models import Vehicle, VerificationLog
from logs.models import LoginAttempt
from .models import CustomUser, AgentProfile
from .forms import CustomUserCreationForm, AgentProfileForm

from verification.models import VerificationLog
from logs.models import LoginAttempt
from django.utils import timezone
from datetime import timedelta
from django.core.paginator import Paginator
from django.db.models import Q

@login_required
@user_passes_test(lambda u: u.user_type == 'admin')
def view_logs(request):
    # Get search and filter parameters
    query = request.GET.get('q', '')
    status_filter = request.GET.get('status', '')
    type_filter = request.GET.get('type', '')
    
    # Start with all logs
    logs = VerificationLog.objects.all().select_related('agent', 'vehicle').order_by('-timestamp')
    
    # Apply filters
    if query:
        logs = logs.filter(
            Q(plate_number__icontains=query) |
            Q(agent__username__icontains=query)
        )
    
    if status_filter:
        logs = logs.filter(status=status_filter)
    
    if type_filter:
        logs = logs.filter(verification_type=type_filter)
    
    # Statistics
    total_logs = VerificationLog.objects.count()
    success_count = VerificationLog.objects.filter(status='success').count()
    failed_count = VerificationLog.objects.filter(status='failed').count()
    stolen_count = VerificationLog.objects.filter(status='stolen').count()
    today_count = VerificationLog.objects.filter(
        timestamp__date=timezone.now().date()
    ).count()
    
    # Pagination
    paginator = Paginator(logs, 15)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'logs': page_obj,
        'total_logs': total_logs,
        'success_count': success_count,
        'failed_count': failed_count,
        'stolen_count': stolen_count,
        'today_count': today_count,
    }
    return render(request, 'admin/view_logs.html', context)

@login_required
@user_passes_test(lambda u: u.user_type == 'admin')
def login_history(request):
    # Get search and filter parameters
    query = request.GET.get('q', '')
    status_filter = request.GET.get('status', '')
    days_filter = request.GET.get('days', '')
    
    # Start with all login attempts
    login_attempts = LoginAttempt.objects.all().order_by('-timestamp')
    
    # Apply time filter
    if days_filter:
        days_ago = timezone.now() - timedelta(days=int(days_filter))
        login_attempts = login_attempts.filter(timestamp__gte=days_ago)
    
    # Apply search filter
    if query:
        login_attempts = login_attempts.filter(
            Q(username__icontains=query) |
            Q(ip_address__icontains=query)
        )
    
    # Apply status filter
    if status_filter:
        login_attempts = login_attempts.filter(status=status_filter)
    
    # Statistics
    total_attempts = LoginAttempt.objects.count()
    success_count = LoginAttempt.objects.filter(status='success').count()
    failed_count = LoginAttempt.objects.filter(status='failed').count()
    today_count = LoginAttempt.objects.filter(
        timestamp__date=timezone.now().date()
    ).count()
    unique_ips = LoginAttempt.objects.values('ip_address').distinct().count()
    
    # Pagination
    paginator = Paginator(login_attempts, 15)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'login_attempts': page_obj,
        'total_attempts': total_attempts,
        'success_count': success_count,
        'failed_count': failed_count,
        'today_count': today_count,
        'unique_ips': unique_ips,
    }
    return render(request, 'admin/login_history.html', context)

def custom_login(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            if user.user_type == 'admin':
                return redirect('admin_dashboard')
            else:
                return redirect('agent_dashboard')
        else:
            messages.error(request, 'Invalid username or password')
    
    return render(request, 'registration/login.html')

@login_required
def dashboard_redirect(request):
    if request.user.user_type == 'admin':
        return redirect('admin_dashboard')
    else:
        return redirect('agent_dashboard')

# Admin Dashboard View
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
    }
    
    return render(request, 'admin/dashboard.html', context)

# User Management Views
@login_required
@user_passes_test(lambda u: u.user_type == 'admin')
def manage_users(request):
    users = CustomUser.objects.all().order_by('-date_joined')
    
    # Statistics
    total_users = users.count()
    admin_users = users.filter(user_type='admin').count()
    agent_users = users.filter(user_type='agent').count()
    active_users = users.filter(is_active=True).count()
    
    context = {
        'users': users,
        'total_users': total_users,
        'admin_users': admin_users,
        'agent_users': agent_users,
        'active_users': active_users,
    }
    return render(request, 'admin/manage_users.html', context)

@login_required
@user_passes_test(lambda u: u.user_type == 'admin')
def add_user(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            messages.success(request, f'User {user.username} created successfully!')
            return redirect('manage_users')
    else:
        form = CustomUserCreationForm()
    
    context = {'form': form}
    return render(request, 'admin/user_form.html', context)

@login_required
@user_passes_test(lambda u: u.user_type == 'admin')
def edit_user(request, user_id):
    user = get_object_or_404(CustomUser, id=user_id)
    
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST, instance=user)
        if form.is_valid():
            form.save()
            messages.success(request, f'User {user.username} updated successfully!')
            return redirect('manage_users')
    else:
        form = CustomUserCreationForm(instance=user)
    
    context = {'form': form, 'user': user}
    return render(request, 'admin/user_form.html', context)

@login_required
@user_passes_test(lambda u: u.user_type == 'admin')
def delete_user(request, user_id):
    user = get_object_or_404(CustomUser, id=user_id)
    
    if request.method == 'POST':
        username = user.username
        user.delete()
        messages.success(request, f'User {username} deleted successfully!')
        return redirect('manage_users')
    
    context = {'user': user}
    return render(request, 'admin/delete_user.html', context)

@login_required
@user_passes_test(lambda u: u.user_type == 'admin')
def activate_user(request, user_id):
    user = get_object_or_404(CustomUser, id=user_id)
    user.is_active = True
    user.save()
    messages.success(request, f'User {user.username} activated successfully!')
    return redirect('manage_users')

@login_required
@user_passes_test(lambda u: u.user_type == 'admin')
def deactivate_user(request, user_id):
    user = get_object_or_404(CustomUser, id=user_id)
    user.is_active = False
    user.save()
    messages.success(request, f'User {user.username} deactivated successfully!')
    return redirect('manage_users')