from django.db import models

class CompanyInfo(models.Model):
    name = models.CharField(max_length=200, default="ZEN Spa")
    address = models.TextField(default="Office C3B Ground 3D Center Complex Strathaven")
    phone = models.CharField(max_length=20, default="+263786907732")
    business_hours = models.CharField(max_length=100, default="9:00am-5:00pm")
    email = models.EmailField(default="info@zenspa.com")
    
    def __str__(self):
        return self.name
    
    class Meta:
        verbose_name_plural = "Company Info"