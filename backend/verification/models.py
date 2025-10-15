from django.db import models
from accounts.models import CustomUser

class Vehicle(models.Model):
    VEHICLE_TYPES = (
        ('car', 'Car'),
        ('motorcycle', 'Motorcycle'),
        ('truck', 'Truck'),
        ('bus', 'Bus'),
    )
    
    plate_number = models.CharField(max_length=15, unique=True)
    vehicle_type = models.CharField(max_length=20, choices=VEHICLE_TYPES)
    make = models.CharField(max_length=50)
    model = models.CharField(max_length=50)
    year = models.IntegerField()
    color = models.CharField(max_length=30)
    engine_number = models.CharField(max_length=50, unique=True)
    chassis_number = models.CharField(max_length=50, unique=True)
    owner_name = models.CharField(max_length=100)
    owner_contact = models.CharField(max_length=15, blank=True)
    owner_address = models.TextField(blank=True)
    registration_date = models.DateField()
    is_stolen = models.BooleanField(default=False)
    created_by = models.ForeignKey(CustomUser, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.plate_number} - {self.make} {self.model}"

class VerificationLog(models.Model):
    VERIFICATION_TYPES = (
        ('text', 'Text Input'),
        ('image', 'Image Upload'),
    )
    
    STATUS_CHOICES = (
        ('success', 'Success'),
        ('failed', 'Failed'),
        ('stolen', 'Stolen Vehicle'),
    )
    
    agent = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    plate_number = models.CharField(max_length=15)
    verification_type = models.CharField(max_length=10, choices=VERIFICATION_TYPES)
    image_upload = models.ImageField(upload_to='plate_images/', null=True, blank=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES)
    vehicle = models.ForeignKey(Vehicle, on_delete=models.SET_NULL, null=True, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.plate_number} - {self.status} - {self.timestamp}"