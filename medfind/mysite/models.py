import random
from django.db import models
from django.contrib.auth.models import (
    AbstractBaseUser, BaseUserManager, PermissionsMixin
)
from django.utils import timezone 
from datetime import timedelta
from django.conf import settings


class CustomUserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        """Créer un utilisateur normal"""
        if not email:
            raise ValueError("L'email est obligatoire")
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user


class CustomUser(AbstractBaseUser, PermissionsMixin):
    ROLE_CHOICES = [
        ('user', 'User'),
        ('doctor', 'Doctor'),
        ('pharmacy', 'Pharmacy'),
    ]

    email = models.EmailField(unique=True)
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='user')
    photo = models.ImageField(upload_to='users/photos/', blank=True, null=True)
    is_active = models.BooleanField(default=False)
    is_staff = models.BooleanField(default=False)
    date_joined = models.DateTimeField(auto_now_add=True)
    
    otp = models.CharField(max_length=6, blank=True, null=True)
    otp_created_at = models.DateTimeField(blank=True, null=True)

    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)

    objects = CustomUserManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['first_name', 'last_name']

    def __str__(self):
        return f"{self.email} ({self.role})"
    
    def generate_otp(self):
        self.otp = str(random.randint(100000, 999999))
        self.otp_created_at = timezone.now()
        self.save()



class prescriptionSchema(models.Model):
    doctor = models.ForeignKey(CustomUser, on_delete=models.CASCADE , related_name='prescriptions_given')
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE , related_name='prescriptions_received')
    medicines = models.TextField(blank=True, null=True)
    createdAt = models.DateTimeField(auto_now_add=True)

    def __str__(self):
       return(f"{self.doctor} {self.user}")
  


class Medicines(models.Model):
    brandName = models.CharField(
        max_length=255,
        unique=True
    )
    genericName = models.CharField(
        max_length=255
    )
    form = models.CharField(
        max_length=100
    )
    photo = models.CharField(
        max_length=255,
        default='default.jpg'
    )
    description = models.TextField(
        blank=True, null=True
    )
    recommendedDosage = models.CharField(
        max_length=255,
        blank=True, null=True
    )
    timeToTake = models.CharField(
        max_length=255,
        blank=True, null=True
    )
    administrationInstructions = models.TextField(
        blank=True, null=True
    )

    def __str__(self):
        return f"{self.brandName} ({self.genericName})"
    
class Stockpharmacy(models.Model):
    pharmacy = models.ForeignKey(CustomUser, on_delete=models.CASCADE, limit_choices_to={'role': 'pharmacy'})
    medicine = models.ForeignKey(Medicines, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=0)
    available = models.BooleanField(default=True)
    updated_at = models.DateTimeField(auto_now=True)
    def __str__(self):
        return f"{self.medicine.brandName} - {self.pharmacy.first_name} (Stock: {self.quantity})"
    


