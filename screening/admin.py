from django.contrib import admin
from .models import Screening
# Register your models here.
@admin.register(Screening)
class ScreeningAdmin(admin.ModelAdmin):
    list_display = ['resume','score','screened_at']