from django import forms
from .models import Doctor


class DoctorUpdateForm(forms.ModelForm):
    class Meta:
        model = Doctor
        # license_number est un identifiant métier : non modifiable
        fields = ["first_name", "last_name", "email", "phone", "specialties"]