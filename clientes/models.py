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
    ]

    usuario_acesso = models.CharField(max_length=50, unique=True, verbose_name='Usuário de Acesso')
    nome = models.CharField(max_length=100, verbose_name='Nome Completo')
    plano = models.CharField(max_length=20, choices=PLANO_CHOICES, default='MENSAL', verbose_name='Plano')
    valor = models.DecimalField(max_digits=8, decimal_places=2, verbose_name='Valor (R$)')
    dispositivo = models.CharField(max_length=30, verbose_name='Dispositivo')
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default='ATIVO', verbose_name='Status')
    criado_em = models.DateTimeField(auto_now_add=True, verbose_name='Data de Cadastro')

    def __str__(self):
        return f'{self.nome} ({self.usuario_acesso})'