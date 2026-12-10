from django import forms
from .models import Aplicativo, Cliente, Plano, Servidor


class ServidorForm(forms.ModelForm):
    class Meta:
        model = Servidor
        fields = ['nome']
        widgets = {
            'nome': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: UNIPLAY, SPARK, UNITV...'}),
        }


class AplicativoForm(forms.ModelForm):
    class Meta:
        model = Aplicativo
        fields = ['nome']
        widgets = {
            'nome': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: IBO Player, SmartOne, Bob Player...'}),
        }


class PlanoForm(forms.ModelForm):
    class Meta:
        model = Plano
        fields = ['nome', 'valor']
        widgets = {
            'nome': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: Mensal 1 Tela, Trimestral, 2 Telas...'}),
            'valor': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
        }


class ClienteForm(forms.ModelForm):
    class Meta:
        model = Cliente
        fields = [
            'nome',
            'whatsapp',
            'servidor',
            'dispositivo',
            'aplicativo',
            'plano_escolhido',
            'plano',
            'onde_conheceu',
            'data_vencimento',
            'observacoes',
        ]
        widgets = {
            'nome': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: João Silva'}),
            'whatsapp': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: 82999998888'}),
            'servidor': forms.Select(attrs={'class': 'form-select'}),
            'dispositivo': forms.Select(attrs={'class': 'form-select'}),
            'aplicativo': forms.Select(attrs={'class': 'form-select'}),
            'plano_escolhido': forms.Select(attrs={'class': 'form-select'}),
            'plano': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'onde_conheceu': forms.Select(attrs={'class': 'form-select'}),
            'data_vencimento': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}, format='%Y-%m-%d'),
            'observacoes': forms.Textarea(
                attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Anotações extras sobre telas, indicações, etc.'}
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['servidor'].queryset = Servidor.objects.filter(ativo=True)
        self.fields['aplicativo'].queryset = Aplicativo.objects.filter(ativo=True)
        self.fields['plano_escolhido'].queryset = Plano.objects.filter(ativo=True)
        self.fields['plano_escolhido'].empty_label = 'Personalizado (digitar valor abaixo)'