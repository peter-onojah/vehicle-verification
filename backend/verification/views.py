from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.http import JsonResponse
from django.core.paginator import Paginator
from django.db.models import Q
from django.utils import timezone
from datetime import timedelta
import os
from .models import Vehicle, VerificationLog
from .forms import PlateVerificationForm, ImageUploadForm, VehicleForm

# Import OCR service with error handling
try:
    from .ocr_service import PlateOCR
    OCR_AVAILABLE = True
except ImportError:
    OCR_AVAILABLE = False
    print("OCR service not available - running in text-only mode")

# Agent Views
@login_required
def agent_dashboard(request):
    verification_form = PlateVerificationForm()
    image_form = ImageUploadForm()
    
    context = {
        'verification_form': verification_form,
        'image_form': image_form,
        'ocr_available': OCR_AVAILABLE,
    }
    return render(request, 'agent/dashboard.html', context)

@login_required
def verify_plate_text(request):
    if request.method == 'POST':
        plate_number = request.POST.get('plate_number', '').upper().strip()
        
        try:
            vehicle = Vehicle.objects.get(plate_number=plate_number)
            status = 'stolen' if vehicle.is_stolen else 'success'
            
            # Log the verification
            VerificationLog.objects.create(
                agent=request.user,
                plate_number=plate_number,
                verification_type='text',
                status=status,
                vehicle=vehicle
            )
            
            return JsonResponse({
                'status': 'success',
                'vehicle_found': True,
                'is_stolen': vehicle.is_stolen,
                'vehicle_data': {
                    'plate_number': vehicle.plate_number,
                    'make': vehicle.make,
                    'model': vehicle.model,
                    'color': vehicle.color,
                    'owner_name': vehicle.owner_name,
                }
            })
            
        except Vehicle.DoesNotExist:
            # Log failed verification
            VerificationLog.objects.create(
                agent=request.user,
                plate_number=plate_number,
                verification_type='text',
                status='failed',
                vehicle=None
            )
            
            return JsonResponse({
                'status': 'success',
                'vehicle_found': False,
                'message': 'Vehicle not found in database'
            })
    
    return JsonResponse({'status': 'error', 'message': 'Invalid request'})

@login_required
def verify_plate_image(request):
    if request.method == 'POST' and request.FILES.get('plate_image'):
        image_file = request.FILES['plate_image']
        
        if not OCR_AVAILABLE:
            return JsonResponse({
                'status': 'info',
                'message': 'OCR feature is currently being set up. Please use text verification for now.'
            })
        
        try:
            # Save uploaded image temporarily
            temp_path = f"media/temp_{image_file.name}"
            with open(temp_path, 'wb+') as destination:
                for chunk in image_file.chunks():
                    destination.write(chunk)
            
            # Extract plate number using OCR
            plate_number, ocr_message = PlateOCR.extract_plate_number(temp_path)
            
            # Clean up temporary file
            if os.path.exists(temp_path):
                os.remove(temp_path)
            
            if plate_number:
                try:
                    vehicle = Vehicle.objects.get(plate_number=plate_number)
                    status = 'stolen' if vehicle.is_stolen else 'success'
                    
                    # Log the verification
                    VerificationLog.objects.create(
                        agent=request.user,
                        plate_number=plate_number,
                        verification_type='image',
                        image_upload=image_file,
                        status=status,
                        vehicle=vehicle
                    )
                    
                    return JsonResponse({
                        'status': 'success',
                        'ocr_result': plate_number,
                        'vehicle_found': True,
                        'is_stolen': vehicle.is_stolen,
                        'vehicle_data': {
                            'plate_number': vehicle.plate_number,
                            'make': vehicle.make,
                            'model': vehicle.model,
                            'color': vehicle.color,
                            'owner_name': vehicle.owner_name,
                        }
                    })
                    
                except Vehicle.DoesNotExist:
                    # Log failed verification
                    VerificationLog.objects.create(
                        agent=request.user,
                        plate_number=plate_number,
                        verification_type='image',
                        image_upload=image_file,
                        status='failed',
                        vehicle=None
                    )
                    
                    return JsonResponse({
                        'status': 'success',
                        'ocr_result': plate_number,
                        'vehicle_found': False,
                        'message': 'Vehicle not found in database'
                    })
            else:
                return JsonResponse({
                    'status': 'error',
                    'message': f'OCR failed: {ocr_message}'
                })
        
        except Exception as e:
            return JsonResponse({
                'status': 'error',
                'message': f'Image processing error: {str(e)}'
            })
    
    return JsonResponse({'status': 'error', 'message': 'No image provided'})

@login_required
def flag_vehicle_stolen(request):
    if request.method == 'POST':
        plate_number = request.POST.get('plate_number')
        
        try:
            vehicle = Vehicle.objects.get(plate_number=plate_number)
            vehicle.is_stolen = True
            vehicle.save()
            
            messages.success(request, f'Vehicle {plate_number} flagged as stolen')
            return JsonResponse({'status': 'success'})
            
        except Vehicle.DoesNotExist:
            return JsonResponse({'status': 'error', 'message': 'Vehicle not found'})
    
    return JsonResponse({'status': 'error', 'message': 'Invalid request'})

# Vehicle Management Views (Admin Only)
@login_required
@user_passes_test(lambda u: u.user_type == 'admin')
def manage_vehicles(request):
    # Get search query
    query = request.GET.get('q', '')
    status_filter = request.GET.get('status', '')
    
    # Start with all vehicles
    vehicles = Vehicle.objects.all().order_by('-created_at')
    
    # Apply filters
    if query:
        vehicles = vehicles.filter(
            Q(plate_number__icontains=query) |
            Q(make__icontains=query) |
            Q(model__icontains=query) |
            Q(owner_name__icontains=query) |
            Q(engine_number__icontains=query)
        )
    
    if status_filter == 'stolen':
        vehicles = vehicles.filter(is_stolen=True)
    elif status_filter == 'clean':
        vehicles = vehicles.filter(is_stolen=False)
    
    # Statistics
    total_vehicles = Vehicle.objects.count()
    stolen_vehicles = Vehicle.objects.filter(is_stolen=True).count()
    active_vehicles = total_vehicles - stolen_vehicles
    week_ago = timezone.now() - timedelta(days=7)
    recent_additions = Vehicle.objects.filter(created_at__gte=week_ago).count()
    
    # Pagination
    paginator = Paginator(vehicles, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'vehicles': page_obj,
        'total_vehicles': total_vehicles,
        'stolen_vehicles': stolen_vehicles,
        'active_vehicles': active_vehicles,
        'recent_additions': recent_additions,
        'page_obj': page_obj,
    }
    return render(request, 'admin/manage_vehicles.html', context)

@login_required
@user_passes_test(lambda u: u.user_type == 'admin')
def add_vehicle(request):
    if request.method == 'POST':
        form = VehicleForm(request.POST)
        if form.is_valid():
            vehicle = form.save(commit=False)
            vehicle.created_by = request.user
            vehicle.save()
            messages.success(request, f'Vehicle {vehicle.plate_number} added successfully!')
            return redirect('manage_vehicles')
    else:
        form = VehicleForm()
    
    context = {'form': form}
    return render(request, 'admin/vehicle_form.html', context)

@login_required
@user_passes_test(lambda u: u.user_type == 'admin')
def edit_vehicle(request, vehicle_id):
    vehicle = get_object_or_404(Vehicle, id=vehicle_id)
    
    if request.method == 'POST':
        form = VehicleForm(request.POST, instance=vehicle)
        if form.is_valid():
            form.save()
            messages.success(request, f'Vehicle {vehicle.plate_number} updated successfully!')
            return redirect('manage_vehicles')
    else:
        form = VehicleForm(instance=vehicle)
    
    context = {'form': form, 'vehicle': vehicle}
    return render(request, 'admin/vehicle_form.html', context)

@login_required
@user_passes_test(lambda u: u.user_type == 'admin')
def delete_vehicle(request, vehicle_id):
    vehicle = get_object_or_404(Vehicle, id=vehicle_id)
    
    if request.method == 'POST':
        plate_number = vehicle.plate_number
        vehicle.delete()
        messages.success(request, f'Vehicle {plate_number} deleted successfully!')
        return redirect('manage_vehicles')
    
    context = {'vehicle': vehicle}
    return render(request, 'admin/delete_vehicle.html', context)

@login_required
@user_passes_test(lambda u: u.user_type == 'admin')
def flag_vehicle_stolen_admin(request, vehicle_id):
    vehicle = get_object_or_404(Vehicle, id=vehicle_id)
    vehicle.is_stolen = True
    vehicle.save()
    messages.success(request, f'Vehicle {vehicle.plate_number} flagged as stolen!')
    return redirect('manage_vehicles')