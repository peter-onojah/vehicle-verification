from django.core.management.base import BaseCommand
from accounts.models import CustomUser, AgentProfile

class Command(BaseCommand):
    help = 'Create initial admin and agent users'

    def handle(self, *args, **options):
        # Create admin user
        admin_user, created = CustomUser.objects.get_or_create(
            username='admin',
            defaults={
                'user_type': 'admin',
                'is_staff': True,
                'is_superuser': True
            }
        )
        if created:
            admin_user.set_password('admin123')
            admin_user.save()
            self.stdout.write(self.style.SUCCESS('Admin user created successfully'))
        else:
            self.stdout.write(self.style.WARNING('Admin user already exists'))

        # Create agent user
        agent_user, created = CustomUser.objects.get_or_create(
            username='agent',
            defaults={
                'user_type': 'agent',
                'is_staff': False,
                'is_superuser': False
            }
        )
        if created:
            agent_user.set_password('agent123')
            agent_user.save()
            
            # Create agent profile
            AgentProfile.objects.get_or_create(
                user=agent_user,
                defaults={
                    'badge_number': 'AG001',
                    'department': 'Field Operations'
                }
            )
            self.stdout.write(self.style.SUCCESS('Agent user created successfully'))
        else:
            self.stdout.write(self.style.WARNING('Agent user already exists'))