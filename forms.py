# qurbanapp/forms.py
from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User, Booking, QurbanSlot

class BookingForm(forms.ModelForm):
    class Meta:
        model = Booking
        exclude = ['slot', 'donor', 'quantity', 'amount_paid']

class DonorRegisterForm(UserCreationForm):
    class Meta:
        model = User
        fields = ['name', 'ic_number', 'phone_number', 'email', 'address', 'password1', 'password2']

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = 'donor'  # ✅ Mark as donor
        if commit:
            user.save()
        return user

class SlotManagementForm(forms.ModelForm):
    class Meta:
        model = QurbanSlot
        fields = ['available_slots']
from django import forms
from .models import Task, User

class TaskForm(forms.ModelForm):
    ajk = forms.ModelChoiceField(queryset=User.objects.filter(role='ajk'), label="Nama AJK")

    class Meta:
        model = Task
        fields = ['ajk', 'description']
        labels = {
            'description': 'Tugas'
        }
from django import forms
from .models import Distribution

class DistributionForm(forms.ModelForm):
    class Meta:
        model = Distribution
        fields = ['total_weight']