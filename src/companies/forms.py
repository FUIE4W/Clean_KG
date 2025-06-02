from django import forms
from django_select2.forms import Select2Widget

from companies.models import (
    CompanyModel,
    CompanyServiceModel,
    CounterPartyModel,
    FaqModel,
    WorkingHoursModel,
)


class CompanyForm(forms.ModelForm):
    class Meta:
        model = CompanyModel
        fields = "__all__"
        widgets = {
            "owner": Select2Widget,
        }


class CompanyServiceForm(forms.ModelForm):
    class Meta:
        model = CompanyServiceModel
        fields = "__all__"
        widgets = {
            "company": Select2Widget,
        }


class WorkingHoursForm(forms.ModelForm):
    class Meta:
        model = WorkingHoursModel
        fields = "__all__"
        widgets = {
            "company": Select2Widget,
        }


class FaqForm(forms.ModelForm):
    class Meta:
        model = FaqModel
        fields = "__all__"
        widgets = {
            "company": Select2Widget,
        }


class CounterPartyForm(forms.ModelForm):
    class Meta:
        model = CounterPartyModel
        fields = "__all__"
        widgets = {
            "company": Select2Widget,
        }
