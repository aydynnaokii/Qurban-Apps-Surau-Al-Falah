from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('logout/', views.logout_view, name='logout'),
    path('admin/pilih/', views.admin_pilih, name='admin_pilih'),

    # Admin
    path('adminpanel/home/', views.admin_home, name='admin_home'),
    path('adminpanel/laporan/', views.admin_report, name='admin_report'),
    path('adminpanel/update-task/', views.update_task, name='update_task'),
    path('adminpanel/delete-task/', views.delete_task, name='delete_task'),
    path('adminpanel/sahkan-tugasan/<int:task_id>/', views.approve_task, name='approve_task'),

    # AJK
    path('ajk/home/', views.ajk_home, name='ajk_home'),
    path('ajk/pembayaran/', views.ajk_pembayaran, name='ajk_pembayaran'),
    path('ajk/sahkan/<int:booking_id>/', views.sahkan_pembayaran, name='sahkan_pembayaran'),
    path('ajk/tolak/<int:booking_id>/', views.tolak_pembayaran, name='tolak_pembayaran'),
    path('ajk/create-slot/', views.create_slot, name='create_slot'),
    path('ajk/manage/<str:animal_type>/', views.manage_animal, name='manage_animal'),

    # Donor
    path('donor/home/', views.donor_home, name='donor_home'),
    path('donor/qurban/', views.donor_qurban, name='donor_qurban'),
    path('donor/sejarah/', views.sejarah_pembelian, name='sejarah_pembelian'),

    # Auth
    path('register/', views.register_donor, name='register_donor'),
    path('login/admin/', views.login_admin, name='login_admin'),
    path('login/ajk/', views.login_ajk, name='login_ajk'),
    path('login/awam/', views.login_awam, name='login_awam'),

    # Tasks & Distribution
    path('tugasan/submit/<int:task_id>/', views.submit_task, name='submit_task'),
    path('distribute/<int:booking_id>/', views.distribute_meat, name='distribute_meat'),
]
