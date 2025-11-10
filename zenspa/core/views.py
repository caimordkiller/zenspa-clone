from django.shortcuts import render, redirect
from django.core.mail import send_mail
from django.conf import settings
from django.contrib import messages

def home(request):
    return render(request, 'index.html')

def about(request):
    return render(request, 'about.html')

def gallery(request):  
    return render(request, 'gallery.html')

def zen_spa_services(request):
    return render(request, 'zen_spa_services.html')

def nails_by_zen(request):
    return render(request, 'nails_by_zen.html')

def medical_massage(request):
    return render(request, 'medical_massage.html')


def contact(request):
    if request.method == 'POST':
        # Get form data
        name = request.POST.get('name')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        user_message = request.POST.get('message')
        
        # Create email content
        subject = f"New Contact Form Message from {name}"
        email_content = f"""
        New contact form submission from ZEN Spa website:

        Name: {name}
        Email: {email}
        Phone: {phone if phone else 'Not provided'}
        
        Message:
        {user_message}
        
        ---
        This message was sent from the ZEN Spa website contact form.
        """
        
        # Email to ZEN Spa
        try:
            send_mail(
                subject,
                email_content,
                settings.DEFAULT_FROM_EMAIL,
                [settings.CONTACT_EMAIL],
                fail_silently=False,
            )
            
            # Optional: Send confirmation email to user
            confirmation_subject = "Thank you for contacting ZEN Spa"
            confirmation_message = f"""
            Dear {name},
            
            Thank you for contacting ZEN Spa. We have received your message and will get back to you within 24-48 hours.
            
            Your message:
            {user_message}
            
            Best regards,
            ZEN Spa Team
            """
            
            send_mail(
                confirmation_subject,
                confirmation_message,
                settings.DEFAULT_FROM_EMAIL,
                [email],
                fail_silently=True,
            )
            
            messages.success(request, 'Your message has been sent successfully! We will get back to you soon.')
            return redirect('contact')
            
        except Exception as e:
            messages.error(request, 'There was an error sending your message. Please try again or call us directly.')
            # You might want to log this error for debugging
            print(f"Email error: {str(e)}")
            return redirect('contact')
    
    return render(request, 'contact.html')    