from django.contrib import admin
from .models import MissingPerson

@admin.register(MissingPerson)
class MissingPersonAdmin(admin.ModelAdmin):
    list_display = ('reference_number', 'full_name', 'county', 'status', 'date_missing', 'abuse_reports')
    list_filter = ('county', 'status', 'created_at')
    search_fields = ('full_name', 'reference_number', 'police_ob_number')
    actions = ['approve_case', 'reject_case']

    def approve_case(self, request, queryset):
        queryset.update(status='Verified')
    approve_case.short_description = "Approve Selected Records to Public View"