from datetime import date
from decimal import Decimal
from urllib.parse import quote
from django.db import models


class Cliente(models.Model):
    VALOR_PLANO_CHOICES = [
        (Decimal('20.00'), 'R$ 20,00'),
        (Decimal('25.00'), 'R$ 25,00'),
        (Decimal('30.00'), 'R$ 30,00'),
        (Decimal('35.00'), 'R$ 35,00'),
        (Decimal('40.00'), 'R$ 40,00'),
        (Decimal('45.00'), 'R$ 45,00'),
    ]

    SERVIDOR_CHOICES = [
        ('UNITV', 'UNITV'),
        ('SPARK', 'SPARK'),
        ('UNIPLAY', 'UNIPLAY'),
        ('ALPHA SERVER', 'ALPHA SERVER'),
        ('GENIAL', 'GENIAL'),
        ('MUNDO GF', 'MUNDO GF'),
    ]

    DISPOSITIVO_CHOICES = [
        ('Celular Android', 'Celular Android'),
        ('Celular iPhone', 'Celular iPhone'),
        ('Notebook / Computador', 'Notebook / Computador'),
        ('TV Box', 'TV Box'),
        ('Fire Stick', 'Fire Stick'),
        ('TV Roku', 'TV Roku'),
        ('TV Android', 'TV Android'),
        ('TV Samsung', 'TV Samsung'),
        ('TV LG', 'TV LG'),
    ]

    usuario_acesso = models.CharField('Usuário de Acesso', max_length=50, unique=True)
    nome = models.CharField('Nome Completo', max_length=100)
    whatsapp = models.CharField('WhatsApp (com DDD)', max_length=20)
    plano = models.DecimalField(
        'Valor do Plano',
        max_digits=6,
        decimal_places=2,
        choices=VALOR_PLANO_CHOICES,
        default=Decimal('35.00')
    )
    servidor = models.CharField(
        'Servidor',
        max_length=30,
        choices=SERVIDOR_CHOICES,
        default='UNITV'
    )
    dispositivo = models.CharField(
        'Dispositivo',
        max_length=40,
        choices=DISPOSITIVO_CHOICES,
        default='TV Box'
    )
    data_vencimento = models.DateField('Data de Vencimento')
    criado_em = models.DateTimeField('Cadastrado em', auto_now_add=True)

    @property
    def esta_ativo(self):
        return self.data_vencimento >= date.today()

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
            f'Passando para lembrar sobre a renovação do seu plano (R$ {self.plano}), '
            f'com vencimento em {vencimento_str}.'
        )
        return f'https://wa.me/{numeros}?text={quote(mensagem)}'

    def __str__(self):
        return f'{self.nome} ({self.usuario_acesso})'