from django.urls import path
from .views import (
    admin_dashboard, manage_users, add_user, edit_user, delete_user, 
    activate_user, deactivate_user, view_logs, login_history
)
from verification.views import manage_vehicles, add_vehicle, edit_vehicle, delete_vehicle, flag_vehicle_stolen_admin

urlpatterns = [
    path('', admin_dashboard, name='admin_dashboard'),
    path('vehicles/', manage_vehicles, name='manage_vehicles'),
    path('vehicles/add/', add_vehicle, name='add_vehicle'),
    path('vehicles/edit/<int:vehicle_id>/', edit_vehicle, name='edit_vehicle'),
    path('vehicles/delete/<int:vehicle_id>/', delete_vehicle, name='delete_vehicle'),
    path('vehicles/flag-stolen/<int:vehicle_id>/', flag_vehicle_stolen_admin, name='flag_vehicle_stolen'),
    path('users/', manage_users, name='manage_users'),
    path('users/add/', add_user, name='add_user'),
    path('users/edit/<int:user_id>/', edit_user, name='edit_user'),
    path('users/delete/<int:user_id>/', delete_user, name='delete_user'),
    path('users/activate/<int:user_id>/', activate_user, name='activate_user'),
    path('users/deactivate/<int:user_id>/', deactivate_user, name='deactivate_user'),
    path('logs/', view_logs, name='view_logs'),
    path('login-history/', login_history, name='login_history'),
]