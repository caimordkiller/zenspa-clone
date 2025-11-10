from .models import CompanyInfo

def company_info(request):
    try:
        info = CompanyInfo.objects.first()
        if not info:
            info = CompanyInfo.objects.create()
    except:
        info = {
            'name': 'ZEN Spa',
            'address': 'Office C3B Ground 3D Center Complex Strathaven',
            'phone': '+263786907732',
            'business_hours': '9:00am-5:00pm',
            'email': 'info@zenspa.com'
        }
    return {'company_info': info}