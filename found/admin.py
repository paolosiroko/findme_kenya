from django.contrib import admin
from .models import FoundPerson

@admin.register(FoundPerson)
class FoundPersonAdmin(admin.ModelAdmin):
    list_display = ('reference_number', 'county', 'status', 'date_found', 'abuse_reports')
    list_filter = ('county', 'status')
    search_fields = ('description', 'reference_number')