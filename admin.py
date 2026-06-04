from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, QurbanSlot, Booking, Task, Distribution


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ('name', 'phone_number', 'role', 'email', 'is_active', 'is_staff')
    list_filter = ('role', 'is_active', 'is_staff')
    search_fields = ('name', 'phone_number', 'email', 'ic_number')
    ordering = ('name',)
    fieldsets = (
        (None, {'fields': ('phone_number', 'password')}),
        ('Maklumat Peribadi', {'fields': ('name', 'ic_number', 'email', 'address')}),
        ('Peranan & Kebenaran', {'fields': ('role', 'is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
    )
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('phone_number', 'name', 'role', 'password1', 'password2'),
        }),
    )


@admin.register(QurbanSlot)
class QurbanSlotAdmin(admin.ModelAdmin):
    list_display = ('name', 'animal_type', 'total_slots', 'filled_slots', 'available_slots', 'price_per_slot')
    list_filter = ('animal_type',)
    search_fields = ('name', 'animal_type')
    readonly_fields = ('available_slots',)


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ('donor', 'slot', 'quantity', 'amount_paid', 'is_verified', 'is_rejected', 'created_at')
    list_filter = ('is_verified', 'is_rejected', 'slot__animal_type')
    search_fields = ('donor__name', 'donor__phone_number', 'slot__animal_type')
    date_hierarchy = 'created_at'
    readonly_fields = ('created_at', 'amount_paid')
    actions = ['sahkan_pembayaran', 'tolak_pembayaran']

    @admin.action(description='Sahkan pembayaran terpilih')
    def sahkan_pembayaran(self, request, queryset):
        queryset.update(is_verified=True, is_rejected=False)

    @admin.action(description='Tolak pembayaran terpilih')
    def tolak_pembayaran(self, request, queryset):
        queryset.update(is_verified=False, is_rejected=True)


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ('ajk', 'slot', 'description', 'date', 'is_submitted', 'is_completed', 'assigned_by')
    list_filter = ('is_completed', 'is_submitted', 'slot__animal_type')
    search_fields = ('ajk__name', 'description', 'location')
    date_hierarchy = 'date'
    readonly_fields = ('year',)


@admin.register(Distribution)
class DistributionAdmin(admin.ModelAdmin):
    list_display = ('booking', 'total_weight', 'poor_share', 'participant_share', 'committee_share')
    search_fields = ('booking__donor__name',)
