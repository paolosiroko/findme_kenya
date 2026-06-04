import datetime
from django.db import models
from django.contrib.auth.models import User
from core.models import COUNTY_CHOICES, GENDER_CHOICES, STATUS_CHOICES

def get_case_ref():
    now = datetime.datetime.now()
    last_case = MissingPerson.objects.all().order_by('id').last()
    next_id = 1 if not last_case else last_case.id + 1
    return f"FMK-M-{now.year}-{next_id:05d}"

class MissingPerson(models.Model):
    reference_number = models.CharField(max_length=30, unique=True, default=get_case_ref)
    reporter = models.ForeignKey(User, on_delete=models.CASCADE, related_name='missing_reports')
    full_name = models.CharField(max_length=100)
    photo = models.ImageField(upload_to='missing_persons/')
    age = models.IntegerField()
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES)
    last_seen_location = models.CharField(max_length=255)
    county = models.CharField(max_length=50, choices=COUNTY_CHOICES)
    date_missing = models.DateField()
    clothing_description = models.TextField(blank=True, help_text="What they were wearing last")
    physical_description = models.TextField(help_text="Height, skin tone, birthmarks, marks etc.")
    contact_phone = models.CharField(max_length=20)
    contact_email = models.EmailField()
    police_ob_number = models.CharField(max_length=100, help_text="Police Abstract/OB reference number code")
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default='Pending')
    views_count = models.PositiveIntegerField(default=0)
    abuse_reports = models.PositiveIntegerField(default=0)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.full_name} ({self.reference_number})"