
from django import forms
from datetime import date
from .models import PG, Locality


class VisitRequestForm(forms.Form):

    visitor_name = forms.CharField(max_length=100)
    email = forms.EmailField()
    phone = forms.CharField(max_length=10)
    visit_date = forms.DateField(
        widget=forms.DateInput(attrs={'type': 'date'})
    )
    people_count = forms.IntegerField(min_value=1)

    def clean_phone(self):
        phone = self.cleaned_data['phone']

        if len(phone) != 10 or not phone.isdigit() or phone[0] not in '6789':
            raise forms.ValidationError("Enter a valid 10-digit phone number.")

        return phone

    def clean_visit_date(self):
        visit_date = self.cleaned_data['visit_date']

        if visit_date < date.today():
            raise forms.ValidationError("Visit date cannot be in the past.")

        return visit_date


class PGForm(forms.ModelForm):

    class Meta:
        model = PG
        fields = ['name', 'locality', 'monthly_rent', 'gender_type', 'available_beds']

    def clean_monthly_rent(self):
        rent = self.cleaned_data['monthly_rent']

        if rent < 1500 or rent > 40000:
            raise forms.ValidationError("Monthly rent must be between 1500 and 40000.")

        return rent


class LocalityForm(forms.ModelForm):

    class Meta:
        model = Locality
        fields = ['name', 'city']
