from django import forms
from .models import Cliente


class ClienteForm(forms.ModelForm):
    class Meta:
        model = Cliente
        fields = [
            'usuario_acesso',
            'nome',
            'whatsapp',
            'plano',
            'valor',
            'dispositivo',
            'data_vencimento',
            'status',
        ]
        widgets = {
            'usuario_acesso': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: joao123', 'required': True}),
            'nome': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nome completo do cliente', 'required': True}),
            'whatsapp': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: 82999998888', 'required': True}),
            'plano': forms.Select(attrs={'class': 'form-select', 'required': True}),
            'valor': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': '35.00', 'required': True}),
            'dispositivo': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: TV Box, Celular, Smart TV'}),
            'data_vencimento': forms.DateInput(attrs={'class': 'form-control', 'type': 'date', 'required': True}, format='%Y-%m-%d'),
            'status': forms.Select(attrs={'class': 'form-select'}),
        }

    def clean_whatsapp(self):
        whatsapp = self.cleaned_data.get('whatsapp', '')
        numeros = ''.join(filter(str.isdigit, whatsapp))
        if len(numeros) < 10:
            raise forms.ValidationError('Informe um WhatsApp válido com DDD (mínimo 10 dígitos).')
        return numeros