from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import render
from .models import Cliente


def lista_clientes(request):
    busca = request.GET.get('q', '').strip()
    clientes_qs = Cliente.objects.all().order_by('-criado_em')

    if busca:
        clientes_qs = clientes_qs.filter(
            Q(nome__icontains=busca) | Q(usuario_acesso__icontains=busca)
        )

    paginator = Paginator(clientes_qs, 10)  # 10 clientes por página
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
        'busca': busca,
    }
    return render(request, 'clientes/lista.html', context)