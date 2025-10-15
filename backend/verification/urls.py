from django.urls import path
from .views import agent_dashboard, verify_plate_text, verify_plate_image, flag_vehicle_stolen

urlpatterns = [
    path('', agent_dashboard, name='agent_dashboard'),
    path('verify-text/', verify_plate_text, name='verify_plate_text'),
    path('verify-image/', verify_plate_image, name='verify_plate_image'),
    path('flag-stolen/', flag_vehicle_stolen, name='flag_vehicle_stolen'),
]