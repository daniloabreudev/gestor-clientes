from datetime import date
from urllib.parse import quote
from django.db import models


class Cliente(models.Model):
    PLANO_CHOICES = [
        ('MENSAL', 'Mensal'),
        ('TRIMESTRAL', 'Trimestral'),
        ('SEMESTRAL', 'Semestral'),
        ('ANUAL', 'Anual'),
    ]

    STATUS_CHOICES = [
        ('ATIVO', 'Ativo'),
        ('VENCIDO', 'Vencido'),
        ('TESTE', 'Teste'),
        ('CANCELADO', 'Cancelado'),
    ]

    usuario_acesso = models.CharField('Usuário de Acesso', max_length=50, unique=True)
    nome = models.CharField('Nome Completo', max_length=100)
    whatsapp = models.CharField('WhatsApp (com DDD)', max_length=20)
    plano = models.CharField('Plano', max_length=20, choices=PLANO_CHOICES, default='MENSAL')
    valor = models.DecimalField('Valor (R$)', max_digits=8, decimal_places=2)
    dispositivo = models.CharField('Dispositivo', max_length=50, blank=True, null=True)
    data_vencimento = models.DateField('Data de Vencimento')
    status = models.CharField('Status', max_length=20, choices=STATUS_CHOICES, default='ATIVO')
    criado_em = models.DateTimeField('Cadastrado em', auto_now_add=True)

    @property
    def situacao_vencimento(self):
        if not self.data_vencimento:
            return 'SEM_DATA'
        hoje = date.today()
        dias_restantes = (self.data_vencimento - hoje).days
        if dias_restantes < 0:
            return 'VENCIDO'
        elif dias_restantes <= 3:
            return 'VENCENDO'
        return 'EM_DIA'

    @property
    def link_whatsapp(self):
        if not self.whatsapp:
            return None
        numeros = ''.join(filter(str.isdigit, self.whatsapp))
        if not numeros.startswith('55'):
            numeros = f'55{numeros}'

        vencimento_str = self.data_vencimento.strftime('%d/%m/%Y') if self.data_vencimento else 'em breve'
        mensagem = (
            f'Olá, {self.nome}! Tudo bem? '
            f'Passando para lembrar sobre a renovação do seu plano {self.get_plano_display()} '
            f'(R$ {self.valor}), com vencimento em {vencimento_str}.'
        )
        return f'https://wa.me/{numeros}?text={quote(mensagem)}'

    def __str__(self):
        return f'{self.nome} ({self.usuario_acesso})'