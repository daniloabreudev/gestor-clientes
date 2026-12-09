from django.contrib import admin
from .models import Cliente


@admin.register(Cliente)
class ClienteAdmin(admin.ModelAdmin):
    list_display = ('usuario_acesso', 'nome', 'whatsapp', 'plano', 'servidor', 'dispositivo', 'data_vencimento')
    list_filter = ('plano', 'servidor', 'dispositivo')
    search_fields = ('nome', 'usuario_acesso', 'whatsapp')