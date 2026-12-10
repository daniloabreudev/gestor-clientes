from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('clientes/', views.lista_clientes, name='lista_clientes'),
    path('clientes/novo/', views.criar_cliente, name='criar_cliente'),
    path('clientes/<int:id>/editar/', views.editar_cliente, name='editar_cliente'),
    path('clientes/<int:id>/renovar/', views.renovar_cliente, name='renovar_cliente'),
    path('clientes/<int:id>/excluir/', views.excluir_cliente, name='excluir_cliente'),
    path('clientes/exportar/', views.exportar_clientes, name='exportar_clientes'),
    path('clientes/importar/', views.importar_clientes, name='importar_clientes'),

    # Cadastros auxiliares dentro do menu Clientes
    path('clientes/planos/', views.gerenciar_planos, name='gerenciar_planos'),
    path('clientes/planos/<int:id>/excluir/', views.excluir_plano, name='excluir_plano'),

    path('clientes/servidores/', views.gerenciar_servidores, name='gerenciar_servidores'),
    path('clientes/servidores/<int:id>/excluir/', views.excluir_servidor, name='excluir_servidor'),

    path('clientes/aplicativos/', views.gerenciar_aplicativos, name='gerenciar_aplicativos'),
    path('clientes/aplicativos/<int:id>/excluir/', views.excluir_aplicativo, name='excluir_aplicativo'),
]