from django import forms
from django_select2.forms import Select2Widget
from .models import CompanyModel, CounterPartyModel


class CompanyForm(forms.ModelForm):
    class Meta:
        model = CompanyModel
        fields = '__all__'
        widgets = {
            'owner': Select2Widget,
        }


class CounterPartyForm(forms.ModelForm):
    class Meta:
        model = CounterPartyModel
        fields = '__all__'
        widgets = {
            'company': Select2Widget,
        }
