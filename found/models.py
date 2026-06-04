import datetime
from django.db import models
from django.contrib.auth.models import User
from core.models import COUNTY_CHOICES, GENDER_CHOICES, STATUS_CHOICES

def get_found_ref():
    now = datetime.datetime.now()
    last_case = FoundPerson.objects.all().order_by('id').last()
    next_id = 1 if not last_case else last_case.id + 1
    return f"FMK-F-{now.year}-{next_id:05d}"

class FoundPerson(models.Model):
    reference_number = models.CharField(max_length=30, unique=True, default=get_found_ref)
    reporter = models.ForeignKey(User, on_delete=models.CASCADE, related_name='found_reports')
    photo = models.ImageField(upload_to='found_persons/')
    estimated_age = models.IntegerField(blank=True, null=True, help_text="Approximate age if exact is unknown")
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES)
    found_location = models.CharField(max_length=255)
    county = models.CharField(max_length=50, choices=COUNTY_CHOICES)
    date_found = models.DateField()
    current_location = models.CharField(max_length=255, help_text="Where is the person housed right now? (e.g. Central Police Station)")
    description = models.TextField(help_text="Detailed physical aspects, clothing or vocal cues")
    contact_phone = models.CharField(max_length=20)
    contact_email = models.EmailField()
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default='Pending')
    views_count = models.PositiveIntegerField(default=0)
    abuse_reports = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Found Case {self.reference_number} ({self.county})"