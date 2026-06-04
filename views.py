from decimal import Decimal
from datetime import date

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login
from django.contrib.auth.decorators import login_required
from django.contrib import messages

from .forms import DonorRegisterForm, BookingForm
from .models import User, QurbanSlot, Booking, Task


# -------------------------------
# HOME PAGE (public)
# -------------------------------
def home(request):
    lembu = QurbanSlot.objects.filter(animal_type='lembu').first()
    kambing = QurbanSlot.objects.filter(animal_type='kambing').first()
    lembu_available = lembu.total_slots - lembu.filled_slots if lembu else 0
    kambing_available = kambing.total_slots - kambing.filled_slots if kambing else 0

    return render(request, 'homepage.html', {
        'lembu': lembu,
        'kambing': kambing,
        'lembu_available': lembu_available,
        'kambing_available': kambing_available,
    })


# -------------------------------
# ADMIN HOME (assign tasks)
# -------------------------------
@login_required
def admin_home(request):
    if request.user.role != 'admin':
        messages.error(request, 'Akses ditolak.')
        return redirect('login_admin')

    ajks = User.objects.filter(role='ajk')
    tasks = Task.objects.all().order_by('-date')
    slots = QurbanSlot.objects.all()
    for slot in slots:
        slot.available = slot.total_slots - slot.filled_slots

    if request.method == 'POST':
        ajk_id        = request.POST.get('ajk_id')
        description   = request.POST.get('description')
        slot_type     = request.POST.get('slot_type')
        date_str      = request.POST.get('assigned_date')  # Fetch the chosen date

        if ajk_id and description and slot_type and date_str:
            ajk_user = User.objects.filter(id=ajk_id, role='ajk').first()
            slot = QurbanSlot.objects.filter(animal_type=slot_type).first()

            if ajk_user and slot:
                Task.objects.create(
                    ajk=ajk_user,
                    description=description,
                    slot=slot,
                    date=date_str,             # ✅ Save the date here
                    assigned_by=request.user
                )
                messages.success(request, 'Tugasan berjaya dihantar kepada AJK.')
                return redirect('admin_home')
            messages.error(request, 'AJK atau slot tidak dijumpai.')
        else:
            messages.error(request, 'Sila isi semua maklumat tugasan termasuk tarikh.')

    return render(request, 'homepageadmin.html', {
        'ajks': ajks,
        'tasks': tasks,
        'slots': slots,
    })

# -------------------------------
# ADMIN pilih page
# -------------------------------
def admin_pilih(request):
    return render(request, 'adminpilih.html')


# -------------------------------
# AJK HOME (show tasks & slots)
# -------------------------------
@login_required
def ajk_home(request):
    if request.user.role != 'ajk':
        messages.error(request, 'Akses ditolak.')
        return redirect('login_ajk')

    tasks = Task.objects.filter(ajk=request.user).order_by('-date')
    lembu, _ = QurbanSlot.objects.get_or_create(animal_type='lembu', defaults={
        'total_slots': 0,
        'filled_slots': 0,
        'price_per_slot': Decimal('0.00')
    })
    kambing, _ = QurbanSlot.objects.get_or_create(animal_type='kambing', defaults={
        'total_slots': 0,
        'filled_slots': 0,
        'price_per_slot': Decimal('0.00')
    })

    context = {
        'tasks': tasks,
        'lembu': lembu,
        'kambing': kambing,
    }
    return render(request, 'homepageajk.html', context)


# -------------------------------
# AJK create slot
# -------------------------------
@login_required
def create_slot(request):
    if request.user.role != 'ajk':
        messages.error(request, 'Akses ditolak.')
        return redirect('login_ajk')

    if request.method == 'POST':
        animal_type = request.POST.get('animal_type')
        total_slots = int(request.POST.get('total_slots'))
        filled_slots = int(request.POST.get('filled_slots', 0))
        price_per_slot = Decimal(request.POST.get('price_per_slot', '0.00'))

        QurbanSlot.objects.create(
            animal_type=animal_type,
            total_slots=total_slots,
            filled_slots=filled_slots,
            price_per_slot=price_per_slot
        )
        messages.success(request, 'Slot berjaya dicipta.')
        return redirect('ajk_home')

    return render(request, 'create_slot.html')


# -------------------------------
# AJK manage slot
# -------------------------------
@login_required
def manage_animal(request, animal_type):
    if request.user.role != 'ajk':
        messages.error(request, 'Akses ditolak.')
        return redirect('login_ajk')

    slot = get_object_or_404(QurbanSlot, animal_type=animal_type)
    if request.method == 'POST':
        slot.total_slots = int(request.POST.get('jumlah'))
        slot.filled_slots = int(request.POST.get('diisi'))
        slot.price_per_slot = Decimal(request.POST.get('harga'))
        slot.save()
        messages.success(request, 'Kemaskini slot berjaya.')
        return redirect('ajk_home')

    return render(request, 'manage_slot.html', {'slot': slot})


# -------------------------------
# AJK pembayaran (approve/reject)
# -------------------------------
@login_required
def ajk_pembayaran(request):
    if request.user.role != 'ajk':
        messages.error(request, 'Akses ditolak.')
        return redirect('login_ajk')

    bookings = Booking.objects.filter(is_verified=False, is_rejected=False)
    context = {
        'bookings': bookings,
    }
    return render(request, 'ajkpayment.html', context)


@login_required
def sahkan_pembayaran(request, booking_id):
    if request.method == 'POST' and request.user.role == 'ajk':
        booking = get_object_or_404(Booking, id=booking_id)
        booking.is_verified = True
        booking.is_rejected = False
        booking.save()
        messages.success(request, 'Pembayaran berjaya disahkan.')
    return redirect('ajk_pembayaran')

@login_required
def tolak_pembayaran(request, booking_id):
    if request.method == 'POST' and request.user.role == 'ajk':
        booking = get_object_or_404(Booking, id=booking_id)
        booking.is_verified = False
        booking.is_rejected = True
        booking.save()
        messages.success(request, 'Pembayaran telah ditolak.')
    return redirect('ajk_pembayaran')


# -------------------------------
# DONOR HOME
# -------------------------------
@login_required
def donor_home(request):
    if request.user.role != 'donor':
        messages.error(request, 'Akses ditolak.')
        return redirect('login_awam')

    lembu = QurbanSlot.objects.filter(animal_type='lembu').first()
    kambing = QurbanSlot.objects.filter(animal_type='kambing').first()
    lembu_available = lembu.total_slots - lembu.filled_slots if lembu else 0
    kambing_available = kambing.total_slots - kambing.filled_slots if kambing else 0

    return render(request, 'homepagedonor.html', {
        'lembu': lembu,
        'kambing': kambing,
        'lembu_available': lembu_available,
        'kambing_available': kambing_available,
    })


# -------------------------------
# DONOR booking qurban slot
# -------------------------------
@login_required
def donor_qurban(request):
    if request.user.role != 'donor':
        messages.error(request, 'Akses ditolak.')
        return redirect('login_awam')

    lembu = QurbanSlot.objects.filter(animal_type='lembu').first()
    kambing = QurbanSlot.objects.filter(animal_type='kambing').first()
    lembu_available = lembu.total_slots - lembu.filled_slots if lembu else 0
    kambing_available = kambing.total_slots - kambing.filled_slots if kambing else 0

    if request.method == 'POST':
        form = BookingForm(request.POST, request.FILES)
        animal_type = request.POST.get('animal_type')
        quantity_str = request.POST.get('quantity')

        try:
            quantity = int(quantity_str)
            if quantity <= 0:
                raise ValueError
        except (ValueError, TypeError):
            form.add_error('quantity', 'Sila masukkan kuantiti yang sah.')
            return render(request, 'donorqurban.html', {
                'form': form, 'lembu': lembu, 'kambing': kambing,
                'lembu_available': lembu_available,
                'kambing_available': kambing_available,
            })

        slot = QurbanSlot.objects.filter(animal_type=animal_type).first()
        if not slot:
            form.add_error('animal_type', 'Jenis haiwan tidak sah.')
            return render(request, 'donorqurban.html', {
                'form': form, 'lembu': lembu, 'kambing': kambing,
                'lembu_available': lembu_available,
                'kambing_available': kambing_available,
            })

        available = slot.total_slots - slot.filled_slots
        if quantity > available:
            form.add_error('quantity', f'Hanya {available} slot tersedia untuk {animal_type}.')
            return render(request, 'donorqurban.html', {
                'form': form, 'lembu': lembu, 'kambing': kambing,
                'lembu_available': lembu_available,
                'kambing_available': kambing_available,
            })

        if form.is_valid():
            booking = form.save(commit=False)
            booking.donor = request.user
            booking.slot = slot
            booking.quantity = quantity
            booking.amount_paid = slot.price_per_slot * Decimal(quantity)
            booking.is_verified = False
            booking.is_rejected = False
            booking.save()

            slot.filled_slots += quantity
            slot.save()

            messages.success(request, 'Tempahan qurban berjaya!')
            return redirect('sejarah_pembelian')

    else:
        form = BookingForm()

    return render(request, 'donorqurban.html', {
        'form': form, 'lembu': lembu, 'kambing': kambing,
        'lembu_available': lembu_available,
        'kambing_available': kambing_available,
    })


# -------------------------------
# Sejarah pembelian (history)
# -------------------------------
@login_required
def sejarah_pembelian(request):
    bookings = Booking.objects.filter(donor=request.user).order_by('-created_at')
    return render(request, 'sejarahpembelian.html', {'bookings': bookings})


# -------------------------------
# REGISTER donor
# -------------------------------
def register_donor(request):
    if request.method == 'POST':
        form = DonorRegisterForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Pendaftaran berjaya. Sila log masuk.')
            return redirect('login_awam')
    else:
        form = DonorRegisterForm()
    return render(request, 'registerdonor.html', {'form': form})


# -------------------------------
# LOGIN AJK
# -------------------------------
def login_ajk(request):
    error = None
    if request.method == 'POST':
        phone = request.POST.get('phone')
        password = request.POST.get('password')
        user = authenticate(request, phone_number=phone, password=password)
        if user is not None and user.role == 'ajk':
            login(request, user)
            return redirect('ajk_home')
        else:
            error = "No. telefon atau katalaluan tidak sah."
    return render(request, 'loginajk.html', {'error': error})


# -------------------------------
# LOGIN donor (awam)
# -------------------------------
def login_awam(request):
    error = None
    if request.method == 'POST':
        phone = request.POST.get('phone')
        password = request.POST.get('password')
        user = authenticate(request, phone_number=phone, password=password)
        if user is not None and user.role == 'donor':
            login(request, user)
            return redirect('donor_home')
        else:
            error = "No. telefon atau katalaluan tidak sah."
    return render(request, 'loginawam.html', {'error': error})


# -------------------------------
# LOGIN admin
# -------------------------------
def login_admin(request):
    error = None
    if request.method == 'POST':
        phone = request.POST.get('phone')
        password = request.POST.get('password')
        user = authenticate(request, phone_number=phone, password=password)
        if user is not None and user.role == 'admin':
            login(request, user)
            return redirect('admin_home')
        else:
            error = "Maklumat tidak sah atau bukan admin."
    return render(request, 'loginadmin.html', {'error': error})

from django.db.models import Sum
from decimal import Decimal
from django.contrib import messages
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required

from .models import QurbanSlot, Booking

@login_required
def admin_report(request):
    if request.user.role != 'admin':
        messages.error(request, 'Akses ditolak.')
        return redirect('login_admin')

    # Ringkasan slot
    lembu = QurbanSlot.objects.filter(animal_type='lembu').first()
    kambing = QurbanSlot.objects.filter(animal_type='kambing').first()

    lembu_available = lembu.total_slots - lembu.filled_slots if lembu else 0
    kambing_available = kambing.total_slots - kambing.filled_slots if kambing else 0

    # Ringkasan kewangan
    total_verified = Booking.objects.filter(is_verified=True).aggregate(
        total_amount=Sum('amount_paid')
    )['total_amount'] or Decimal('0.00')

    total_pending = Booking.objects.filter(is_verified=False, is_rejected=False).aggregate(
        total_amount=Sum('amount_paid')
    )['total_amount'] or Decimal('0.00')

    total_rejected = Booking.objects.filter(is_rejected=True).aggregate(
        total_amount=Sum('amount_paid')
    )['total_amount'] or Decimal('0.00')

    # Jumlah tempahan
    total_bookings = Booking.objects.count()
    total_lembu_booking = Booking.objects.filter(slot__animal_type='lembu').count()
    total_kambing_booking = Booking.objects.filter(slot__animal_type='kambing').count()

    # ✅ Tambahkan senarai semua tugasan AJK
    tasks = Task.objects.select_related('ajk').all()

    context = {
        'lembu': lembu,
        'kambing': kambing,
        'lembu_available': lembu_available,
        'kambing_available': kambing_available,
        'total_verified': total_verified,
        'total_pending': total_pending,
        'total_rejected': total_rejected,
        'total_bookings': total_bookings,
        'total_lembu_booking': total_lembu_booking,
        'total_kambing_booking': total_kambing_booking,
        'tasks': tasks,
    }

    return render(request, 'adminlaporan.html', context)
from django.views.decorators.http import require_POST

@require_POST
@login_required
def update_task(request):
    if request.user.role != 'admin':
        messages.error(request, 'Akses ditolak.')
        return redirect('admin_home')

    task_id = request.POST.get('task_id')
    new_desc = request.POST.get('description')
    new_date = request.POST.get('date')

    task = Task.objects.filter(id=task_id).first()
    if task and new_desc and new_date:
        task.description = new_desc
        task.date = new_date
        task.save()
        messages.success(request, 'Tugasan berjaya dikemaskini.')
    else:
        messages.error(request, 'Tugasan gagal dikemaskini.')
    
    return redirect('admin_home')
@require_POST
@login_required
def delete_task(request):
    if request.user.role != 'admin':
        messages.error(request, 'Akses ditolak.')
        return redirect('admin_home')

    task_id = request.POST.get('task_id')
    task = Task.objects.filter(id=task_id).first()
    if task:
        task.delete()
        messages.success(request, 'Tugasan berjaya dipadam.')
    else:
        messages.error(request, 'Tugasan tidak dijumpai.')

    return redirect('admin_home')

from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, get_object_or_404
from .models import Task

@login_required
def submit_task(request, task_id):
    task = get_object_or_404(Task, id=task_id, ajk=request.user)

    if request.method == "POST" and not task.is_submitted:
        task.is_submitted = True
        task.save()
        messages.success(request, "Tugasan telah ditanda sebagai selesai. Menunggu pengesahan daripada admin.")
    
        return redirect('ajk_home') # Make sure this is your actual homepage name
    
from django.contrib import messages
from django.shortcuts import redirect, get_object_or_404
from .models import Task

@login_required
def approve_task(request, task_id):
    task = get_object_or_404(Task, id=task_id)
    if request.method == "POST" and task.is_submitted:
        task.is_completed = True
        task.save()
        messages.success(request, "Tugasan telah disahkan sebagai selesai.")
    return redirect('admin_home')

from django.shortcuts import render, get_object_or_404, redirect
from .models import Booking, Distribution
from .forms import DistributionForm

def distribute_meat(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id)

    try:
        distribution = booking.distribution  # If already exists
        form = DistributionForm(instance=distribution)
    except Distribution.DoesNotExist:
        distribution = None
        form = DistributionForm()

    if request.method == 'POST':
        form = DistributionForm(request.POST)
        if form.is_valid():
            total = form.cleaned_data['total_weight']
            poor = total / 3
            participant = total / 3
            committee = total / 3

            Distribution.objects.update_or_create(
                booking=booking,
                defaults={
                    'total_weight': total,
                    'poor_share': poor,
                    'participant_share': participant,
                    'committee_share': committee
                }
            )

            return render(request, 'distribution_result.html', {
                'booking': booking,
                'total_weight': total,
                'poor_share': poor,
                'participant_share': participant,
                'committee_share': committee
            })

    return render(request, 'distribution_form.html', {
        'form': form,
        'booking': booking
    })
