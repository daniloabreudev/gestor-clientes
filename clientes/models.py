from django.db import models


class Servidor(models.Model):
    nome = models.CharField('Nome do Servidor', max_length=60, unique=True)
    ativo = models.BooleanField('Ativo', default=True)

    class Meta:
        ordering = ['nome']
        verbose_name = 'Servidor'
        verbose_name_plural = 'Servidores'

    def __str__(self):
        return self.nome


class Aplicativo(models.Model):
    nome = models.CharField('Nome do Aplicativo', max_length=60, unique=True)
    ativo = models.BooleanField('Ativo', default=True)

    class Meta:
        ordering = ['nome']
        verbose_name = 'Aplicativo'
        verbose_name_plural = 'Aplicativos'

    def __str__(self):
        return self.nome


class Plano(models.Model):
    nome = models.CharField('Nome do Plano', max_length=80, unique=True)
    valor = models.DecimalField('Valor Padrão (R$)', max_digits=8, decimal_places=2, default=35.00)
    ativo = models.BooleanField('Ativo', default=True)

    class Meta:
        ordering = ['valor', 'nome']
        verbose_name = 'Plano'
        verbose_name_plural = 'Planos'

    def __str__(self):
        return f'{self.nome} — R$ {self.valor}'


class Cliente(models.Model):
    DISPOSITIVOS_CHOICES = [
        ('SMART_TV', 'Smart TV'),
        ('TV_BOX', 'TV Box'),
        ('CELULAR', 'Celular'),
        ('COMPUTADOR', 'Computador'),
        ('FIRE_STICK', 'Fire Stick / Mi Stick'),
        ('TABLET', 'Tablet'),
        ('OUTRO', 'Outro'),
    ]

    ONDE_CONHECEU_CHOICES = [
        ('MARKETPLACE_FACEBOOK', 'Marketplace Facebook'),
        ('GRUPOS_WHATSAPP', 'Grupos de WhatsApp'),
        ('DISPARO_PV', 'Disparo em massa no PV'),
        ('INSTAGRAM', 'Instagram'),
        ('FACEBOOK', 'Facebook'),
        ('INDICACAO', 'Indicação'),
        ('BOCA_A_BOCA', 'Boca a boca'),
        ('TIKTOK', 'TikTok'),
        ('YOUTUBE', 'YouTube'),
        ('TRAFEGO_PAGO', 'Tráfego pago'),
        ('SITE', 'Site'),
        ('OUTRO', 'Outro'),
    ]

    nome = models.CharField('Nome do Cliente', max_length=120)
    whatsapp = models.CharField('WhatsApp', max_length=25, blank=True, null=True)
    servidor = models.ForeignKey(
        Servidor,
        on_delete=models.PROTECT,
        verbose_name='Servidor',
        related_name='clientes',
    )
    dispositivo = models.CharField(
        'Dispositivo',
        max_length=30,
        choices=DISPOSITIVOS_CHOICES,
        default='SMART_TV',
    )
    aplicativo = models.ForeignKey(
        Aplicativo,
        on_delete=models.PROTECT,
        verbose_name='Aplicativo',
        related_name='clientes',
    )
    plano_escolhido = models.ForeignKey(
        Plano,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name='Plano Cadastrado',
        related_name='clientes',
    )
    plano = models.DecimalField('Valor Cobrado (R$)', max_digits=8, decimal_places=2, default=35.00)
    onde_conheceu = models.CharField(
        'Onde conheceu?',
        max_length=40,
        choices=ONDE_CONHECEU_CHOICES,
        default='OUTRO',
    )
    data_vencimento = models.DateField('Data de Vencimento')
    observacoes = models.TextField('Observações', blank=True, null=True)
    criado_em = models.DateTimeField('Criado em', auto_now_add=True)

    class Meta:
        ordering = ['data_vencimento', '-criado_em']

    def __str__(self):
        return f'{self.nome} ({self.servidor})'