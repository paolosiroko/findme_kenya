import datetime
from django import forms
from .models import FoundPerson

class FoundPersonForm(forms.ModelForm):
    class Meta:
        model = FoundPerson
        fields = [
            'photo', 'estimated_age', 'gender', 'found_location',
            'county', 'date_found', 'current_location', 'description',
            'contact_phone', 'contact_email'
        ]
        widgets = {
            'date_found': forms.DateInput(attrs={'type': 'date'}),
        }

    def clean_date_found(self):
        date_found = self.cleaned_data.get('date_found')
        if date_found and date_found > datetime.date.today():
            raise forms.ValidationError("The date found cannot be a point in the future.")
        return date_found

    def clean_photo(self):
        photo = self.cleaned_data.get('photo')
        if not photo:
            raise forms.ValidationError("An uploaded identity verification photo is mandatory.")
        return photo