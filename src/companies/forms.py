from django import forms
from django_select2.forms import Select2Widget
from .models import CompanyModel, CompanyServiceModel


class CompanyForm(forms.ModelForm):
    class Meta:
        model = CompanyModel
        fields = '__all__'
        widgets = {
            'owner': Select2Widget,
        }


class CompanyServiceForm(forms.ModelForm):
    class Meta:
        model = CompanyServiceModel
        fields = '__all__'
        widgets = {
            'company': Select2Widget,
        }
