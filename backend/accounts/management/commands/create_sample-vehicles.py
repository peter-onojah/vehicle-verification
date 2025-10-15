from django.core.management.base import BaseCommand
from verification.models import Vehicle
from django.contrib.auth import get_user_model
from datetime import date

class Command(BaseCommand):
    help = 'Create sample vehicle data'

    def handle(self, *args, **options):
        User = get_user_model()
        
        # Get admin user
        admin_user = User.objects.get(username='admin')
        
        sample_vehicles = [
            {
                'plate_number': 'ABC123',
                'vehicle_type': 'car',
                'make': 'Toyota',
                'model': 'Camry',
                'year': 2020,
                'color': 'Blue',
                'engine_number': 'ENG123456',
                'chassis_number': 'CHS123456',
                'owner_name': 'John Doe',
                'owner_contact': '555-0101',
                'owner_address': '123 Main St, City',
                'registration_date': date(2020, 1, 15),
                'is_stolen': False,
            },
            {
                'plate_number': 'XYZ789',
                'vehicle_type': 'car',
                'make': 'Honda',
                'model': 'Civic',
                'year': 2019,
                'color': 'Red',
                'engine_number': 'ENG789012',
                'chassis_number': 'CHS789012',
                'owner_name': 'Jane Smith',
                'owner_contact': '555-0102',
                'owner_address': '456 Oak St, Town',
                'registration_date': date(2019, 3, 20),
                'is_stolen': True,  # This one is stolen
            },
            {
                'plate_number': 'DEF456',
                'vehicle_type': 'motorcycle',
                'make': 'Yamaha',
                'model': 'YZF-R3',
                'year': 2021,
                'color': 'Black',
                'engine_number': 'ENG456789',
                'chassis_number': 'CHS456789',
                'owner_name': 'Mike Johnson',
                'owner_contact': '555-0103',
                'owner_address': '789 Pine St, Village',
                'registration_date': date(2021, 5, 10),
                'is_stolen': False,
            }
        ]
        
        for vehicle_data in sample_vehicles:
            vehicle, created = Vehicle.objects.get_or_create(
                plate_number=vehicle_data['plate_number'],
                defaults=vehicle_data
            )
            if created:
                vehicle.created_by = admin_user
                vehicle.save()
                self.stdout.write(
                    self.style.SUCCESS(f'Created vehicle: {vehicle.plate_number}')
                )
            else:
                self.stdout.write(
                    self.style.WARNING(f'Vehicle already exists: {vehicle.plate_number}')
                )