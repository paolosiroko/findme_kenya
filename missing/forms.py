import datetime
from django import forms
from .models import MissingPerson

class MissingPersonForm(forms.ModelForm):
    class Meta:
        model = MissingPerson
        fields = [
            'full_name', 'photo', 'age', 'gender', 'last_seen_location',
            'county', 'date_missing', 'clothing_description',
            'physical_description', 'contact_phone', 'contact_email', 'police_ob_number'
        ]
        widgets = {
            'date_missing': forms.DateInput(attrs={'type': 'date'}),
        }

    def clean_age(self):
        age = self.cleaned_data.get('age')
        if age is not None and age <= 0:
            raise forms.ValidationError("Age must be greater than 0.")
        return age

    def clean_date_missing(self):
        date_missing = self.cleaned_data.get('date_missing')
        if date_missing and date_missing > datetime.date.today():
            raise forms.ValidationError("The date missing cannot be set in the future.")
        return date_missing

    def clean_photo(self):
        photo = self.cleaned_data.get('photo')
        if not photo:
            raise forms.ValidationError("A clear verification photograph is required.")
        return photo