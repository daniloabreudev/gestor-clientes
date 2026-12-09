from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from .forms import ClienteForm
from .models import Cliente


def lista_clientes(request):
    busca = request.GET.get('q', '').strip()
    clientes_qs = Cliente.objects.all().order_by('-criado_em')

    if busca:
        clientes_qs = clientes_qs.filter(
            Q(nome__icontains=busca) | Q(usuario_acesso__icontains=busca)
        )

    paginator = Paginator(clientes_qs, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
        'busca': busca,
    }
    return render(request, 'clientes/lista.html', context)


def criar_cliente(request):
    if request.method == 'POST':
        form = ClienteForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('lista_clientes')
    else:
        form = ClienteForm()

    return render(request, 'clientes/form.html', {'form': form, 'titulo': 'Novo Cliente'})


def editar_cliente(request, id):
    cliente = get_object_or_404(Cliente, id=id)
    if request.method == 'POST':
        form = ClienteForm(request.POST, instance=cliente)
        if form.is_valid():
            form.save()
            return redirect('lista_clientes')
    else:
        form = ClienteForm(instance=cliente)

    return render(request, 'clientes/form.html', {'form': form, 'titulo': f'Editar: {cliente.nome}'})


def excluir_cliente(request, id):
    cliente = get_object_or_404(Cliente, id=id)
    if request.method == 'POST':
        cliente.delete()
        return redirect('lista_clientes')

    return render(request, 'clientes/confirmar_exclusao.html', {'cliente': cliente})