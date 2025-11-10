from django.contrib import admin
from .models import Service, Booking
from django.utils.html import format_html
from django.urls import reverse
from django.utils import timezone
from datetime import datetime

class ServiceAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'price', 'duration_display', 'is_active', 'display_order')
    list_filter = ('category', 'is_active', 'created_at')
    search_fields = ('name', 'description', 'category')
    list_editable = ('price', 'is_active', 'display_order')
    ordering = ('display_order', 'name')
    readonly_fields = ('created_at', 'updated_at')
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'description', 'category')
        }),
        ('Pricing & Duration', {
            'fields': ('price', 'duration')
        }),
        ('Display Settings', {
            'fields': ('is_active', 'display_order', 'is_featured')
        }),
        ('Additional Information', {
            'fields': ('image', 'short_description', 'preparation_notes'),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )
    
    def duration_display(self, obj):
        return obj.duration_display
    duration_display.short_description = 'Duration'

class BookingAdmin(admin.ModelAdmin):
    list_display = ('booking_reference', 'full_name', 'service_name', 'appointment_date', 'appointment_time', 'status', 'total_price', 'created_at')
    list_filter = ('status', 'date', 'service', 'created_at')
    search_fields = ('first_name', 'last_name', 'email', 'phone_number', 'booking_reference', 'service__name')
    readonly_fields = ('booking_reference', 'total_price', 'created_at', 'updated_at', 'appointment_datetime')
    list_editable = ('status',)
    ordering = ('-date', '-time')
    date_hierarchy = 'date'
    
    fieldsets = (
        ('Booking Information', {
            'fields': ('booking_reference', 'status', 'total_price')
        }),
        ('Client Information', {
            'fields': ('first_name', 'last_name', 'email', 'phone_number')
        }),
        ('Appointment Details', {
            'fields': ('service', 'date', 'time', 'appointment_datetime')
        }),
        ('Additional Information', {
            'fields': ('special_requests', 'notes'),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )
    
    def service_name(self, obj):
        return obj.service.name
    service_name.short_description = 'Service'
    service_name.admin_order_field = 'service__name'
    
    def full_name(self, obj):
        return obj.full_name
    full_name.short_description = 'Client Name'
    full_name.admin_order_field = 'first_name'
    
    def appointment_date(self, obj):
        return obj.date
    appointment_date.short_description = 'Date'
    appointment_date.admin_order_field = 'date'
    
    def appointment_time(self, obj):
        return obj.time.strftime('%H:%M')
    appointment_time.short_description = 'Time'
    appointment_time.admin_order_field = 'time'
    
    def appointment_datetime(self, obj):
        if obj.date and obj.time:
            dt = datetime.combine(obj.date, obj.time)
            return dt.strftime('%Y-%m-%d %H:%M')
        return '-'
    appointment_datetime.short_description = 'Appointment DateTime'
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('service')
    
    def has_delete_permission(self, request, obj=None):
        # Prevent deletion of confirmed or completed bookings
        if obj and obj.status in ['confirmed', 'completed']:
            return False
        return super().has_delete_permission(request, obj)
    
    actions = ['mark_confirmed', 'mark_cancelled', 'mark_completed']
    
    def mark_confirmed(self, request, queryset):
        updated = queryset.update(status='confirmed')
        self.message_user(request, f'{updated} booking(s) marked as confirmed.')
    mark_confirmed.short_description = "Mark selected bookings as confirmed"
    
    def mark_cancelled(self, request, queryset):
        updated = queryset.update(status='cancelled')
        self.message_user(request, f'{updated} booking(s) marked as cancelled.')
    mark_cancelled.short_description = "Mark selected bookings as cancelled"
    
    def mark_completed(self, request, queryset):
        updated = queryset.update(status='completed')
        self.message_user(request, f'{updated} booking(s) marked as completed.')
    mark_completed.short_description = "Mark selected bookings as completed"

# Register models
admin.site.register(Service, ServiceAdmin)
admin.site.register(Booking, BookingAdmin)

# Optional: Custom admin site header
admin.site.site_header = "ZEN Spa Administration"
admin.site.site_title = "ZEN Spa Admin Portal"
admin.site.index_title = "Welcome to ZEN Spa Booking Administration"