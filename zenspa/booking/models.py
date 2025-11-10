from django.db import models
from django.core.validators import RegexValidator, MinValueValidator
from decimal import Decimal
import random
import string
from django.utils import timezone
from datetime import datetime

class Service(models.Model):
    CATEGORY_CHOICES = (
        ('spa', 'Spa Treatments'),
        ('massage', 'Massage Therapy'),
        ('nails', 'Nail Services'),
        ('facials', 'Facial Treatments'),
        ('waxing', 'Waxing Services'),
        ('packages', 'Service Packages'),
        ('other', 'Other Services'),
    )
    
    # Basic Information
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default='spa')
    
    # Pricing and Duration
    price = models.DecimalField(
        max_digits=8, 
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.00'))],
        help_text="Price in USD"
    )
    
    duration = models.PositiveIntegerField(
        help_text="Duration in minutes",
        validators=[MinValueValidator(15)],
        default=60
    )
    
    # Display and Availability
    is_active = models.BooleanField(default=True)
    display_order = models.PositiveIntegerField(default=0)
    is_featured = models.BooleanField(default=False)
    
    # Additional Information
    image = models.ImageField(upload_to='services/', blank=True, null=True)
    short_description = models.CharField(max_length=300, blank=True)
    preparation_notes = models.TextField(blank=True, help_text="Notes for clients to prepare for the service")
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name} - ${self.price}"

    @property
    def duration_display(self):
        hours = self.duration // 60
        minutes = self.duration % 60
        
        if hours > 0 and minutes > 0:
            return f"{hours}h {minutes}m"
        elif hours > 0:
            return f"{hours}h"
        else:
            return f"{minutes}m"

    @property
    def is_available(self):
        return self.is_active

    @property
    def category_display(self):
        return dict(self.CATEGORY_CHOICES).get(self.category, self.category)

    class Meta:
        ordering = ['display_order', 'name']
        verbose_name = 'Service'
        verbose_name_plural = 'Services'


class Booking(models.Model):
    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('cancelled', 'Cancelled'),
        ('completed', 'Completed'),
    )
    
    # Personal Information
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    email = models.EmailField()
    
    # Phone validation
    phone_regex = RegexValidator(
        regex=r'^\+?1?\d{9,15}$', 
        message="Phone number must be entered in the format: '+999999999'. Up to 15 digits allowed."
    )
    phone_number = models.CharField(validators=[phone_regex], max_length=17)
    
    # Service Information
    service = models.ForeignKey(Service, on_delete=models.CASCADE, related_name='bookings')
    date = models.DateField()
    time = models.TimeField()
    special_requests = models.TextField(blank=True)
    
    # Status and Tracking
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    total_price = models.DecimalField(
        max_digits=8, 
        decimal_places=2,
        default=0.00,
        validators=[MinValueValidator(Decimal('0.00'))]
    )
    booking_reference = models.CharField(max_length=12, unique=True, blank=True)
    
    # Internal notes
    notes = models.TextField(blank=True, help_text="Internal notes for staff")
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.first_name} {self.last_name} - {self.service.name} - {self.date} {self.time}"

    def save(self, *args, **kwargs):
        # Auto-calculate total price based on service price
        if self.service:
            self.total_price = self.service.price
        
        # Generate booking reference if not set
        if not self.booking_reference:
            ref = ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))
            self.booking_reference = f"ZEN-{ref}"
            
        super().save(*args, **kwargs)

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"

    @property
    def appointment_datetime(self):
        return datetime.combine(self.date, self.time)

    @property
    def is_upcoming(self):
        return self.appointment_datetime > timezone.now() and self.status in ['pending', 'confirmed']

    @property
    def duration_minutes(self):
        return self.service.duration if self.service else 0

    @property
    def status_display(self):
        return dict(self.STATUS_CHOICES).get(self.status, self.status)

    def confirm_booking(self):
        """Mark booking as confirmed"""
        self.status = 'confirmed'
        self.save()

    def cancel_booking(self):
        """Mark booking as cancelled"""
        self.status = 'cancelled'
        self.save()

    def complete_booking(self):
        """Mark booking as completed"""
        self.status = 'completed'
        self.save()

    class Meta:
        ordering = ['date', 'time']
        verbose_name = 'Booking'
        verbose_name_plural = 'Bookings'
        indexes = [
            models.Index(fields=['date', 'time']),
            models.Index(fields=['status']),
            models.Index(fields=['service']),
            models.Index(fields=['booking_reference']),
        ]
        constraints = [
            models.UniqueConstraint(
                fields=['date', 'time', 'service'],
                condition=models.Q(status__in=['pending', 'confirmed']),
                name='unique_booking_slot'
            )
        ]