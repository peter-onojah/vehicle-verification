from django.contrib import admin
from .models import Vehicle, VerificationLog

@admin.register(Vehicle)
class VehicleAdmin(admin.ModelAdmin):
    list_display = ['plate_number', 'vehicle_type', 'make', 'model', 'year', 'color', 'is_stolen', 'created_at']
    list_filter = ['vehicle_type', 'is_stolen', 'created_at', 'year']
    search_fields = ['plate_number', 'make', 'model', 'owner_name', 'engine_number', 'chassis_number']
    readonly_fields = ['created_at', 'updated_at']
    list_per_page = 20
    
    fieldsets = (
        ('Vehicle Information', {
            'fields': ('plate_number', 'vehicle_type', 'make', 'model', 'year', 'color')
        }),
        ('Technical Details', {
            'fields': ('engine_number', 'chassis_number')
        }),
        ('Owner Information', {
            'fields': ('owner_name', 'owner_contact', 'owner_address')
        }),
        ('Registration Details', {
            'fields': ('registration_date', 'is_stolen')
        }),
        ('System Information', {
            'fields': ('created_by', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

@admin.register(VerificationLog)
class VerificationLogAdmin(admin.ModelAdmin):
    list_display = ['plate_number', 'agent', 'verification_type', 'status', 'timestamp']
    list_filter = ['verification_type', 'status', 'timestamp']
    search_fields = ['plate_number', 'agent__username']
    readonly_fields = ['timestamp']
    list_per_page = 20
    
    def has_add_permission(self, request):
        return False  # Prevent manual addition of verification logs