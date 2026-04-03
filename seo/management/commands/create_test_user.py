import random
import string
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User


class Command(BaseCommand):
    help = 'Create a random test user for login testing'

    def handle(self, *args, **options):
        # Generate random credentials
        rand_suffix = ''.join(random.choices(string.ascii_lowercase + string.digits, k=6))
        username = f'testuser_{rand_suffix}'
        email = f'{username}@test.local'
        password = ''.join(random.choices(string.ascii_letters + string.digits, k=12))

        # Create user
        user = User.objects.create_user(
            username=username,
            email=email,
            password=password,
            first_name='Test',
            last_name='User'
        )

        self.stdout.write(
            self.style.SUCCESS(
                f'\n✅ Test user created successfully!\n\n'
                f'Username: {username}\n'
                f'Email: {email}\n'
                f'Password: {password}\n'
            )
        )
