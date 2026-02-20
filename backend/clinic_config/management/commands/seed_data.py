"""
Seed the database with initial data for development/demo.
Creates: admin user, dentists, appointment types, sample schedules.
"""

from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from scheduling.models import Dentist, DentistSchedule
from clinic_config.models import ClinicSettings, AppointmentType
from datetime import time

User = get_user_model()


class Command(BaseCommand):
    help = 'Seed database with initial clinic data'

    def handle(self, *args, **options):
        self.stdout.write('Seeding database...\n')

        # 1. Clinic Settings
        settings, created = ClinicSettings.objects.get_or_create(pk=1, defaults={
            'clinic_name': 'SmileCare Dental Clinic',
            'address': '123 Main Street, Suite 100, Springfield, IL 62701',
            'phone': '(555) 123-4567',
            'email': 'info@smilecare.dental',
            'timezone': 'America/Chicago',
            'slot_granularity_minutes': 15,
            'max_advance_booking_days': 90,
            'cancellation_window_hours': 24,
            'no_show_threshold': 3,
        })
        if created:
            self.stdout.write(self.style.SUCCESS('  ✓ Clinic settings created'))

        # 2. Admin User
        admin_user, created = User.objects.get_or_create(
            username='admin',
            defaults={
                'email': 'admin@smilecare.dental',
                'first_name': 'System',
                'last_name': 'Admin',
                'role': User.Role.ADMIN,
                'is_staff': True,
                'is_superuser': True,
            }
        )
        if created:
            admin_user.set_password('admin123')
            admin_user.save()
            self.stdout.write(self.style.SUCCESS('  ✓ Admin user created (admin/admin123)'))

        # 3. Receptionist
        recep_user, created = User.objects.get_or_create(
            username='receptionist',
            defaults={
                'email': 'reception@smilecare.dental',
                'first_name': 'Sarah',
                'last_name': 'Johnson',
                'role': User.Role.RECEPTIONIST,
                'is_staff': True,
                'phone': '(555) 123-4568',
            }
        )
        if created:
            recep_user.set_password('recep123')
            recep_user.save()
            self.stdout.write(self.style.SUCCESS('  ✓ Receptionist created (receptionist/recep123)'))

        # 4. Dentists
        dentist_data = [
            {
                'username': 'dr.smith',
                'first_name': 'John',
                'last_name': 'Smith',
                'email': 'john.smith@smilecare.dental',
                'specializations': ['General Dentistry', 'Cosmetic'],
                'license': 'DDS-12345',
                'schedule': {
                    0: ('09:00', '17:00'),  # Monday
                    1: ('09:00', '17:00'),  # Tuesday
                    2: ('09:00', '17:00'),  # Wednesday
                    3: ('09:00', '17:00'),  # Thursday
                    4: ('09:00', '14:00'),  # Friday (half day)
                },
            },
            {
                'username': 'dr.patel',
                'first_name': 'Priya',
                'last_name': 'Patel',
                'email': 'priya.patel@smilecare.dental',
                'specializations': ['Endodontics', 'General Dentistry'],
                'license': 'DDS-67890',
                'schedule': {
                    0: ('08:00', '16:00'),
                    1: ('08:00', '16:00'),
                    2: ('10:00', '18:00'),
                    3: ('08:00', '16:00'),
                    4: ('08:00', '16:00'),
                },
            },
            {
                'username': 'dr.lee',
                'first_name': 'David',
                'last_name': 'Lee',
                'email': 'david.lee@smilecare.dental',
                'specializations': ['Oral Surgery', 'General Dentistry'],
                'license': 'DDS-11111',
                'schedule': {
                    1: ('09:00', '17:00'),  # Tue
                    2: ('09:00', '17:00'),  # Wed
                    3: ('09:00', '17:00'),  # Thu
                    4: ('09:00', '17:00'),  # Fri
                    5: ('09:00', '13:00'),  # Saturday morning
                },
            },
        ]

        for d in dentist_data:
            user, created = User.objects.get_or_create(
                username=d['username'],
                defaults={
                    'email': d['email'],
                    'first_name': d['first_name'],
                    'last_name': d['last_name'],
                    'role': User.Role.DENTIST,
                    'is_staff': True,
                }
            )
            if created:
                user.set_password('dentist123')
                user.save()

            dentist, created = Dentist.objects.get_or_create(
                user=user,
                defaults={
                    'specializations': d['specializations'],
                    'license_number': d['license'],
                    'is_active': True,
                }
            )

            if created:
                self.stdout.write(self.style.SUCCESS(
                    f"  ✓ Dentist created: Dr. {d['first_name']} {d['last_name']}"
                ))

                # Create schedule
                for day, (start, end) in d['schedule'].items():
                    h1, m1 = map(int, start.split(':'))
                    h2, m2 = map(int, end.split(':'))
                    DentistSchedule.objects.create(
                        dentist=dentist,
                        day_of_week=day,
                        start_time=time(h1, m1),
                        end_time=time(h2, m2),
                        is_active=True,
                    )

        # 5. Appointment Types
        types_data = [
            {
                'name': 'Checkup & Cleaning',
                'description': 'Regular dental checkup with professional cleaning',
                'duration': 30,
                'buffer': 10,
                'color': '#4CAF50',
                'specialist': False,
                'order': 1,
            },
            {
                'name': 'Emergency / Toothache',
                'description': 'Urgent dental care for pain or emergencies',
                'duration': 15,
                'buffer': 5,
                'color': '#F44336',
                'specialist': False,
                'order': 2,
            },
            {
                'name': 'Filling',
                'description': 'Dental filling for cavities',
                'duration': 45,
                'buffer': 10,
                'color': '#2196F3',
                'specialist': False,
                'order': 3,
            },
            {
                'name': 'Root Canal',
                'description': 'Root canal treatment',
                'duration': 90,
                'buffer': 15,
                'color': '#FF9800',
                'specialist': True,
                'order': 4,
            },
            {
                'name': 'Tooth Extraction',
                'description': 'Tooth removal procedure',
                'duration': 60,
                'buffer': 15,
                'color': '#9C27B0',
                'specialist': False,
                'order': 5,
            },
            {
                'name': 'Cosmetic Consultation',
                'description': 'Consultation for cosmetic dental procedures',
                'duration': 30,
                'buffer': 5,
                'color': '#00BCD4',
                'specialist': False,
                'order': 6,
            },
        ]

        for t in types_data:
            _, created = AppointmentType.objects.get_or_create(
                name=t['name'],
                defaults={
                    'description': t['description'],
                    'duration_minutes': t['duration'],
                    'buffer_minutes': t['buffer'],
                    'color': t['color'],
                    'requires_specialist': t['specialist'],
                    'sort_order': t['order'],
                }
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f"  ✓ Appointment type: {t['name']}"))

        self.stdout.write(self.style.SUCCESS('\nDatabase seeded successfully!'))
        self.stdout.write('\nLogin credentials:')
        self.stdout.write('  Admin:        admin / admin123')
        self.stdout.write('  Receptionist: receptionist / recep123')
        self.stdout.write('  Dentists:     dr.smith, dr.patel, dr.lee / dentist123')
