from django.shortcuts import render, get_object_or_404
from .models import Service, ServiceCategory

def service_list(request):
    categories = ServiceCategory.objects.all()
    services = Service.objects.filter(is_active=True)
    
    # Filter by category if specified
    category_id = request.GET.get('category')
    if category_id:
        services = services.filter(category_id=category_id)
    
    context = {
        'services': services,
        'categories': categories,
        'selected_category': int(category_id) if category_id else None
    }
    return render(request, 'services.html', context)

def service_list_by_category(request, category_id):
    category = get_object_or_404(ServiceCategory, id=category_id)
    services = Service.objects.filter(is_active=True, category=category)
    categories = ServiceCategory.objects.all()
    
    context = {
        'services': services,
        'categories': categories,
        'selected_category': category_id,
        'category_name': category.name
    }
    return render(request, 'services.html', context)

def service_detail(request, service_id):
    service = get_object_or_404(Service, id=service_id, is_active=True)
    related_services = Service.objects.filter(
        category=service.category, 
        is_active=True
    ).exclude(id=service_id)[:3]
    
    context = {
        'service': service,
        'related_services': related_services
    }
    return render(request, 'service_detail.html', context)