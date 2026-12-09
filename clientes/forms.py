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
            'servidor',
            'dispositivo',
            'data_vencimento',
        ]
        widgets = {
            'usuario_acesso': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: joao123', 'required': True}),
            'nome': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nome completo do cliente', 'required': True}),
            'whatsapp': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: 82999998888', 'required': True}),
            'plano': forms.Select(attrs={'class': 'form-select', 'required': True}),
            'servidor': forms.Select(attrs={'class': 'form-select', 'required': True}),
            'dispositivo': forms.Select(attrs={'class': 'form-select', 'required': True}),
            'data_vencimento': forms.DateInput(attrs={'class': 'form-control', 'type': 'date', 'required': True}, format='%Y-%m-%d'),
        }

    def clean_whatsapp(self):
        whatsapp = self.cleaned_data.get('whatsapp', '')
        numeros = ''.join(filter(str.isdigit, whatsapp))
        if len(numeros) < 10:
            raise forms.ValidationError('Informe um WhatsApp válido com DDD (mínimo 10 dígitos).')
        return numeros