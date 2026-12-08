from django.contrib import admin
from .models import Cliente


@admin.register(Cliente)
class ClienteAdmin(admin.ModelAdmin):
    list_display = ('usuario_acesso', 'nome', 'plano', 'valor', 'dispositivo', 'status', 'criado_em')
    search_fields = ('nome', 'usuario_acesso')
    list_filter = ('status', 'plano', 'dispositivo')