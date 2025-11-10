from django.urls import path
from . import views

app_name = 'core'

urlpatterns = [
    path('', views.home, name='home'),
    path('about/', views.about, name='about'),
    path('contact/', views.contact, name='contact'),
    path('gallery/', views.gallery, name='gallery'),
    path('services/zen-spa/', views.zen_spa_services, name='zen_spa'),
    path('services/nails-by-zen/', views.nails_by_zen, name='nails_by_zen'),
    path('services/medical-massage/', views.medical_massage, name='medical_massage'),
]