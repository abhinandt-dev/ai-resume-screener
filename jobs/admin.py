from django.contrib import admin
from .models import Job
# Register your models here.
@admin.register(Job)
class JobAdmin(admin.ModelAdmin):
    list_display = ['title','company','location','posted_by','is_active','created_at']
    list_filter = ['is_active','location']
    search_fields = ['title','company']