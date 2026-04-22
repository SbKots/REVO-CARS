from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import UserCar, ServiceRecord, ExpenseRecord, ChipTuningOption


class UserCarForm(forms.ModelForm):
    class Meta:
        model = UserCar
        fields = [
            'car_model',
            'nickname',
            'vin',
            'mileage',
            'current_color',
            'custom_brand',
            'custom_name',
            'custom_year',
            'custom_engine',
            'custom_horsepower',
            'custom_torque',
            'custom_image',
            'custom_model_3d',
            'custom_paint_keyword',
        ]


class UserCarEditForm(forms.ModelForm):
    class Meta:
        model = UserCar
        fields = [
            'nickname',
            'vin',
            'mileage',
            'current_color',
            'custom_brand',
            'custom_name',
            'custom_year',
            'custom_engine',
            'custom_horsepower',
            'custom_torque',
            'custom_image',
            'custom_model_3d',
            'custom_paint_keyword',
        ]


class ServiceRecordForm(forms.ModelForm):
    class Meta:
        model = ServiceRecord
        fields = ['service_type', 'mileage_at_service', 'parts_cost', 'labor_cost', 'comment']


class ExpenseRecordForm(forms.ModelForm):
    class Meta:
        model = ExpenseRecord
        fields = ['category', 'amount', 'date', 'comment']
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'}),
        }


class ChipTuningSelectForm(forms.Form):
    option = forms.ModelChoiceField(
        queryset=ChipTuningOption.objects.none(),
        label='Пакет чип-тюнинга'
    )

    def __init__(self, *args, car_model=None, **kwargs):
        super().__init__(*args, **kwargs)
        if car_model:
            self.fields['option'].queryset = ChipTuningOption.objects.filter(car_model=car_model)


class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True, label='Email')

    class Meta:
        model = User
        fields = ('username', 'email', 'password1', 'password2')

class ManualChipTuningForm(forms.Form):
    name = forms.CharField(max_length=100, label='Название пакета')
    power_gain = forms.IntegerField(min_value=1, label='Прирост мощности, л.с.')
    torque_gain = forms.IntegerField(min_value=1, label='Прирост момента, Нм')
    price = forms.DecimalField(max_digits=10, decimal_places=2, min_value=0, label='Цена')