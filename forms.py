from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User, Booking, QurbanSlot, Task, Distribution


class DonorRegisterForm(UserCreationForm):
    class Meta:
        model = User
        fields = ['name', 'ic_number', 'phone_number', 'email', 'address', 'password1', 'password2']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            if hasattr(field.widget, 'attrs'):
                field.widget.attrs.update({'class': 'form-control'})
        self.fields['address'].widget = forms.Textarea(attrs={'class': 'form-control', 'rows': 3})

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = 'donor'
        if commit:
            user.save()
        return user


class BookingForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = ['payment_proof']
        widgets = {
            'payment_proof': forms.ClearableFileInput(attrs={
                'class': 'form-control',
                'accept': 'image/*',
            }),
        }


class SlotManagementForm(forms.ModelForm):
    class Meta:
        model = QurbanSlot
        fields = ['available_slots']
        widgets = {
            'available_slots': forms.NumberInput(attrs={'class': 'form-control'}),
        }


class TaskForm(forms.ModelForm):
    class Meta:
        model = Task
        fields = ['ajk', 'description']
        widgets = {
            'ajk': forms.Select(attrs={'class': 'form-select'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }
        labels = {
            'ajk': 'Nama AJK',
            'description': 'Tugas',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['ajk'].queryset = User.objects.filter(role='ajk')


class DistributionForm(forms.ModelForm):
    class Meta:
        model = Distribution
        fields = ['total_weight']
        widgets = {
            'total_weight': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'min': '0',
                'placeholder': 'Contoh: 25.50',
            }),
        }
        labels = {
            'total_weight': 'Jumlah Berat Daging (kg)',
        }
