from django.urls import path
from . import views

app_name = 'booking'

urlpatterns = [
    path('', views.booking_form, name='book'),
    path('success/<int:booking_id>/', views.booking_success, name='success'),
    path('availability/', views.check_availability, name='availability'),
    path('admin/dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('admin/bookings/', views.admin_bookings, name='admin_bookings'),
    path('admin/booking/<int:booking_id>/update-status/', views.update_booking_status, name='update_booking_status'),
]