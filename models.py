from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.conf import settings


# -----------------------------
# User Manager
# -----------------------------
class UserManager(BaseUserManager):
    def create_user(self, phone_number, password=None, role='donor', **extra_fields):
        if not phone_number:
            raise ValueError('Phone number is required')
        user = self.model(phone_number=phone_number, role=role, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, phone_number, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        return self.create_user(phone_number, password, role='admin', **extra_fields)


# -----------------------------
# User Model
# -----------------------------
class User(AbstractBaseUser, PermissionsMixin):
    ROLE_CHOICES = (
        ('donor', 'Donor'),
        ('ajk', 'AJK'),
        ('admin', 'Admin'),
    )

    name = models.CharField(max_length=100)
    phone_number = models.CharField(max_length=15, unique=True)
    ic_number = models.CharField(max_length=20, blank=True, null=True)
    email = models.EmailField(blank=True, null=True)
    address = models.TextField(blank=True, null=True)
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='donor')

    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    is_superuser = models.BooleanField(default=False)

    USERNAME_FIELD = 'phone_number'
    REQUIRED_FIELDS = ['name']

    objects = UserManager()

    def __str__(self):
        return self.name


# -----------------------------
# Qurban Slot Model
# -----------------------------
class QurbanSlot(models.Model):
    ANIMAL_CHOICES = (
        ('lembu', 'Lembu'),
        ('kambing', 'Kambing'),
    )

    name = models.CharField(max_length=100, blank=True)  # NEW FIELD
    animal_type = models.CharField(max_length=20, choices=ANIMAL_CHOICES)
    total_slots = models.IntegerField()
    filled_slots = models.IntegerField(default=0)
    available_slots = models.IntegerField()
    price_per_slot = models.DecimalField(max_digits=10, decimal_places=2)

    def save(self, *args, **kwargs):
        self.available_slots = self.total_slots - self.filled_slots
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.name or self.animal_type.title()} ({self.available_slots}/{self.total_slots})"

# -----------------------------
# Booking Model
# -----------------------------
class Booking(models.Model):
    donor = models.ForeignKey(User, on_delete=models.CASCADE, limit_choices_to={'role': 'donor'})
    slot = models.ForeignKey(QurbanSlot, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    amount_paid = models.DecimalField(max_digits=10, decimal_places=2)
    payment_proof = models.ImageField(upload_to='payments/')
    is_verified = models.BooleanField(default=False)
    is_rejected = models.BooleanField(default=False)  # ✅ Tambah ini
    created_at = models.DateTimeField(auto_now_add=True)

# -----------------------------
# Task Model
# -----------------------------
from datetime import datetime  # ✅ Put this at the top of models.py

class Task(models.Model):
    ajk = models.ForeignKey(User, on_delete=models.CASCADE, limit_choices_to={'role': 'ajk'}, related_name='tasks')
    assigned_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, limit_choices_to={'role': 'admin'}, related_name='assigned_tasks')
    slot = models.ForeignKey(QurbanSlot, on_delete=models.CASCADE, related_name='tasks')

    description = models.TextField()
    date = models.DateField(null=True, blank=True)
    year = models.PositiveIntegerField(null=True, blank=True)
    location = models.CharField(max_length=200, blank=True, null=True)

    is_completed = models.BooleanField(default=False)  # ✅ Admin confirms
    is_submitted = models.BooleanField(default=False)  # ✅ AJK marks task done

    class Meta:
        ordering = ['-date', 'ajk']

    def save(self, *args, **kwargs):
        if self.date and isinstance(self.date, str):
            self.date = datetime.strptime(self.date, '%Y-%m-%d').date()
        if self.date:
            self.year = self.date.year
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Task on {self.date} by {self.ajk.name} for {self.slot.animal_type}"
    
class Distribution(models.Model):
    booking = models.OneToOneField('Booking', on_delete=models.CASCADE)
    total_weight = models.FloatField()
    poor_share = models.FloatField()
    participant_share = models.FloatField()
    committee_share = models.FloatField()

    def __str__(self):
        return f"Distribution for {self.booking.donor.name}"