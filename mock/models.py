"""Models for mock app."""
from django.db import models
from django.contrib.auth.hashers import make_password, check_password
import uuid
import datetime


class MockUser(models.Model):
    """Mock user model."""
    username = models.CharField(max_length=100, unique=True)
    password = models.CharField(max_length=255)

    class Meta:
        db_table = 'mock_users'

    def set_password(self, raw_password):
        """Set hashed password."""
        self.password = make_password(raw_password)

    def check_password(self, raw_password):
        """Check password."""
        return check_password(raw_password, self.password)


class MockToken(models.Model):
    """Mock token model."""
    user = models.ForeignKey(MockUser, on_delete=models.CASCADE)
    access_token = models.CharField(max_length=255, unique=True)
    refresh_token = models.CharField(max_length=255, unique=True)
    access_token_expiry = models.DateTimeField()
    refresh_token_expiry = models.DateTimeField()

    class Meta:
        db_table = 'mock_tokens'

    @staticmethod
    def generate_token():
        """Generate a random token using UUID4."""
        return str(uuid.uuid4())

    @staticmethod
    def generate_expiry(minutes=30):
        """Generate token expiry time."""
        from django.utils import timezone
        return timezone.now() + datetime.timedelta(minutes=minutes)


class MockCiCode(models.Model):
    """Mock CI code model."""
    ci_code = models.CharField(max_length=20, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'mock_ci_codes'

    @staticmethod
    def generate_next_ci_code():
        """Generate next CI code (VM + 6 digits, incrementing)."""
        last_ci = MockCiCode.objects.order_by('-ci_code').first()
        if last_ci:
            try:
                number = int(last_ci.ci_code[2:])  # Remove VM prefix and get number
                next_number = number + 1
            except:
                next_number = 1
        else:
            next_number = 1
        return f"VM{next_number:06d}"