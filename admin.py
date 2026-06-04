from django.contrib import admin
from .models import User, QurbanSlot, Booking, Task

# -----------------------------
# Register User
# -----------------------------
admin.site.register(User)

# -----------------------------
# Register QurbanSlot with custom admin
# -----------------------------
@admin.register(QurbanSlot)
class QurbanSlotAdmin(admin.ModelAdmin):
    list_display = ('animal_type', 'total_slots', 'filled_slots', 'available_slots', 'price_per_slot')
    search_fields = ['animal_type']

# -----------------------------
# Register Booking with custom admin
# -----------------------------
@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ('donor', 'slot', 'amount_paid', 'is_verified', 'created_at')
    search_fields = ['donor__name', 'slot__animal_type']
    list_filter = ('is_verified',)

# -----------------------------
# Register Task with custom admin
# -----------------------------
@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ('ajk', 'description', 'is_completed')
    search_fields = ['ajk__name', 'description']
    list_filter = ('is_completed',)
