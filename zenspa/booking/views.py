from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.utils import timezone
from django.http import JsonResponse
from .models import Booking, Service
from django.core.mail import send_mail
from django.conf import settings
from django.views.decorators.csrf import csrf_exempt
from django.contrib.admin.views.decorators import staff_member_required
from django.db.models import Count, Sum, Q
import json
from datetime import datetime, timedelta, date
from django.db.models.functions import TruncDate

# Add login_required and staff_member_required decorators to ensure only admin can access
@staff_member_required
def admin_dashboard(request):
    # Get today's date
    today = date.today()
    
    # Calculate metrics
    total_bookings = Booking.objects.count()
    today_bookings = Booking.objects.filter(date=today).count()
    pending_bookings = Booking.objects.filter(status='pending').count()
    confirmed_bookings = Booking.objects.filter(status='confirmed').count()
    
    # Calculate revenue (using total_price field)
    total_revenue = Booking.objects.aggregate(total=Sum('total_price'))['total'] or 0
    today_revenue = Booking.objects.filter(date=today).aggregate(total=Sum('total_price'))['total'] or 0
    
    # Get upcoming bookings (next 7 days)
    seven_days_later = today + timedelta(days=7)
    upcoming_bookings = Booking.objects.filter(
        date__range=[today, seven_days_later],
        status__in=['pending', 'confirmed']
    ).order_by('date', 'time')[:10]
    
    # Get popular services
    popular_services = Service.objects.annotate(
        booking_count=Count('bookings')
    ).order_by('-booking_count')[:5]
    
    # Get booking status distribution
    status_distribution = Booking.objects.values('status').annotate(
        count=Count('id')
    )
    
    # Get booking trends for the last 30 days (SQLite compatible)
    thirty_days_ago = today - timedelta(days=30)
    
    # For SQLite compatibility, we'll manually process the data
    all_recent_bookings = Booking.objects.filter(
        date__gte=thirty_days_ago
    ).values('date').annotate(count=Count('id')).order_by('date')
    
    # Format booking trends data for the chart
    booking_dates = []
    booking_counts = []
    
    # Create a dictionary for easy lookup
    bookings_by_date = {item['date']: item['count'] for item in all_recent_bookings}
    
    # Create a complete date range to fill in missing days
    current_date = thirty_days_ago
    while current_date <= today:
        booking_dates.append(current_date.strftime('%Y-%m-%d'))
        booking_counts.append(bookings_by_date.get(current_date, 0))
        current_date += timedelta(days=1)
    
    # Get revenue trends for the last 30 days (SQLite compatible)
    all_recent_revenue = Booking.objects.filter(
        date__gte=thirty_days_ago
    ).values('date').annotate(total=Sum('total_price')).order_by('date')
    
    # Format revenue trends data for the chart
    revenue_dates = []
    revenue_amounts = []
    
    # Create a dictionary for easy lookup
    revenue_by_date = {item['date']: float(item['total'] or 0) for item in all_recent_revenue}
    
    current_date = thirty_days_ago
    while current_date <= today:
        revenue_dates.append(current_date.strftime('%Y-%m-%d'))
        revenue_amounts.append(revenue_by_date.get(current_date, 0.0))
        current_date += timedelta(days=1)
    
    # Get service distribution data
    service_distribution = Service.objects.annotate(
        booking_count=Count('bookings')
    ).values('name', 'booking_count').order_by('-booking_count')
    
    service_labels = [service['name'] for service in service_distribution]
    service_data = [service['booking_count'] for service in service_distribution]
    
    context = {
        'total_bookings': total_bookings,
        'today_bookings': today_bookings,
        'pending_bookings': pending_bookings,
        'confirmed_bookings': confirmed_bookings,
        'total_revenue': total_revenue,
        'today_revenue': today_revenue,
        'upcoming_bookings': upcoming_bookings,
        'popular_services': popular_services,
        'status_distribution': status_distribution,
        'booking_trends': {
            'dates': json.dumps(booking_dates),
            'counts': booking_counts,
        },
        'revenue_trends': {
            'dates': json.dumps(revenue_dates),
            'amounts': revenue_amounts,
        },
        'service_distribution': {
            'labels': json.dumps(service_labels),
            'data': service_data,
        }
    }
    
    return render(request, 'booking/admin_dashboard.html', context)


@staff_member_required
def admin_bookings(request):
    # Get filter parameters
    status_filter = request.GET.get('status', '')
    date_filter = request.GET.get('date', '')
    
    # Build query
    bookings = Booking.objects.all().order_by('-date', '-time')
    
    if status_filter:
        bookings = bookings.filter(status=status_filter)
    
    if date_filter:
        try:
            filter_date = datetime.strptime(date_filter, '%Y-%m-%d').date()
            bookings = bookings.filter(date=filter_date)
        except ValueError:
            pass
    
    context = {
        'bookings': bookings,
        'status_filter': status_filter,
        'date_filter': date_filter,
    }
    
    return render(request, 'booking/admin_bookings.html', context)

@staff_member_required
def update_booking_status(request, booking_id):
    if request.method == 'POST':
        booking = get_object_or_404(Booking, id=booking_id)
        new_status = request.POST.get('status')
        
        if new_status in dict(Booking.STATUS_CHOICES).keys():
            booking.status = new_status
            booking.save()
            
            # Send status update email if confirmed
            if new_status == 'confirmed':
                try:
                    send_mail(
                        f'Booking Confirmed - {booking.service.name}',
                        f'Hello {booking.first_name},\n\n'
                        f'Your booking has been confirmed!\n\n'
                        f'Appointment details:\n'
                        f'Service: {booking.service.name}\n'
                        f'Date: {booking.date}\n'
                        f'Time: {booking.time}\n'
                        f'Duration: {booking.service.duration} minutes\n'
                        f'Price: ${booking.service.price}\n\n'
                        f'We look forward to seeing you!\n\n'
                        f'Best regards,\nZEN Spa Team',
                        settings.DEFAULT_FROM_EMAIL,
                        [booking.email],
                        fail_silently=True,
                    )
                except Exception as e:
                    print(f"Email error: {e}")
            
            messages.success(request, f'Booking status updated to {new_status}.')
        else:
            messages.error(request, 'Invalid status.')
    
    return redirect('booking/admin_bookings')

# Your existing views remain the same
def booking_form(request):
    services = Service.objects.filter(is_active=True)
    
    if request.method == 'POST':
        try:
            # Get form data
            first_name = request.POST.get('first_name')
            last_name = request.POST.get('last_name')
            email = request.POST.get('email')
            phone = request.POST.get('phone')
            service_id = request.POST.get('service')
            date_str = request.POST.get('date')
            time_str = request.POST.get('time')
            special_requests = request.POST.get('special_requests', '')
            
            # Convert date and time
            date = datetime.strptime(date_str, '%Y-%m-%d').date()
            time = datetime.strptime(time_str, '%H:%M').time()
            
            # Check if service exists
            service = get_object_or_404(Service, id=service_id)
            
            # Check if the time slot is available
            existing_booking = Booking.objects.filter(
                date=date,
                time=time,
                status__in=['pending', 'confirmed']
            ).exists()
            
            if existing_booking:
                messages.error(request, 'This time slot is already booked. Please choose another time.')
                return render(request, 'booking/booking.html', {
                    'services': services,
                    'form_data': request.POST
                })
            
            # Create booking
            booking = Booking.objects.create(
                first_name=first_name,
                last_name=last_name,
                email=email,
                phone_number=phone,
                service=service,
                date=date,
                time=time,
                special_requests=special_requests
            )
            
            # Send confirmation email
            try:
                send_mail(
                    f'Booking Request Received - {booking.service.name}',
                    f'Hello {booking.first_name},\n\n'
                    f'Thank you for booking with ZEN Spa!\n\n'
                    f'Your appointment request details:\n'
                    f'Service: {booking.service.name}\n'
                    f'Date: {booking.date}\n'
                    f'Time: {booking.time}\n'
                    f'Duration: {booking.service.duration} minutes\n'
                    f'Price: ${booking.service.price}\n\n'
                    f'We will confirm your appointment shortly.\n\n'
                    f'Best regards,\nZEN Spa Team',
                    settings.DEFAULT_FROM_EMAIL,
                    [booking.email],
                    fail_silently=True,
                )
            except Exception as e:
                print(f"Email error: {e}")  # For debugging
            
            messages.success(request, 'Your booking request has been submitted successfully! We will confirm shortly.')
            return redirect('booking:success', booking_id=booking.id)
            
        except Exception as e:
            messages.error(request, f'There was an error processing your booking: {str(e)}')
            return render(request, 'booking.html', {
                'services': services,
                'form_data': request.POST
            })
    
    return render(request, 'booking/booking.html', {'services': services})

def booking_success(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id)
    return render(request, 'booking/booking_success.html', {'booking': booking})

@csrf_exempt
def check_availability(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            date_str = data.get('date')
            service_id = data.get('service_id')
            
            if not date_str or not service_id:
                return JsonResponse({'error': 'Date and service are required'}, status=400)
            
            date = datetime.strptime(date_str, '%Y-%m-%d').date()
            
            # Get service duration
            service = get_object_or_404(Service, id=service_id)
            duration = service.duration
            
            # Define business hours (9 AM to 5 PM)
            start_time = datetime.strptime('09:00', '%H:%M').time()
            end_time = datetime.strptime('17:00', '%H:%M').time()
            
            # Generate time slots (30-minute intervals)
            time_slots = []
            current_time = datetime.combine(date, start_time)
            end_datetime = datetime.combine(date, end_time)
            
            while current_time + timedelta(minutes=duration) <= end_datetime:
                time_slots.append(current_time.time().strftime('%H:%M'))
                current_time += timedelta(minutes=30)
            
            # Get booked slots for this date
            booked_slots = Booking.objects.filter(
                date=date,
                status__in=['pending', 'confirmed']
            ).values_list('time', flat=True)
            
            # Convert booked slots to string format for comparison
            booked_slots_str = [slot.strftime('%H:%M') for slot in booked_slots]
            
            # Filter available slots
            available_slots = [slot for slot in time_slots if slot not in booked_slots_str]
            
            return JsonResponse({'available_slots': available_slots})
            
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)
    
    return JsonResponse({'error': 'Invalid request method'}, status=405)