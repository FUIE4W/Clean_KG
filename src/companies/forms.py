from django import forms
from django_select2.forms import Select2Widget
from .models import CompanyModel, WorkingHoursModel


class CompanyForm(forms.ModelForm):
    class Meta:
        model = CompanyModel
        fields = '__all__'
        widgets = {
            'owner': Select2Widget,
        }


class WorkingHoursForm(forms.ModelForm):
    class Meta:
        model = WorkingHoursModel
        fields = '__all__'
        widgets = {
            'company': Select2Widget,
        }
