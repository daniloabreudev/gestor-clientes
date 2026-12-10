from django.contrib import admin
from .models import Aplicativo, Cliente, Plano, Servidor


@admin.register(Servidor)
class ServidorAdmin(admin.ModelAdmin):
    list_display = ('nome', 'ativo')


@admin.register(Aplicativo)
class AplicativoAdmin(admin.ModelAdmin):
    list_display = ('nome', 'ativo')


@admin.register(Plano)
class PlanoAdmin(admin.ModelAdmin):
    list_display = ('nome', 'valor', 'ativo')


@admin.register(Cliente)
class ClienteAdmin(admin.ModelAdmin):
    list_display = ('nome', 'whatsapp', 'servidor', 'dispositivo', 'aplicativo', 'plano', 'onde_conheceu', 'data_vencimento')
    search_fields = ('nome', 'whatsapp', 'servidor__nome', 'aplicativo__nome', 'observacoes')
    list_filter = ('servidor', 'dispositivo', 'aplicativo', 'onde_conheceu', 'data_vencimento')