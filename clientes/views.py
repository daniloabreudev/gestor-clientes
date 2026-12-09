import calendar
from datetime import date, timedelta
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q, Sum
from django.shortcuts import get_object_or_404, redirect, render
from .forms import ClienteForm
from .models import Cliente


def adicionar_um_mes(data_base: date) -> date:
    """Soma 1 mês de calendário mantendo o dia (ou ajustando para o último dia do mês)."""
    mes = data_base.month + 1
    ano = data_base.year
    if mes > 12:
        mes = 1
        ano += 1
    ultimo_dia_mes = calendar.monthrange(ano, mes)[1]
    dia = min(data_base.day, ultimo_dia_mes)
    return date(ano, mes, dia)


@login_required
def lista_clientes(request):
    busca = request.GET.get('q', '').strip()
    filtro = request.GET.get('filtro', 'todos').strip()
    hoje = date.today()
    limite_vencendo = hoje + timedelta(days=3)

    todos_clientes = Cliente.objects.all()
    total_clientes = todos_clientes.count()
    total_ativos = todos_clientes.filter(data_vencimento__gte=hoje).count()
    total_vencidos = todos_clientes.filter(data_vencimento__lt=hoje).count()
    total_vencendo = todos_clientes.filter(
        data_vencimento__gte=hoje,
        data_vencimento__lte=limite_vencendo
    ).count()
    receita_prevista = (
        todos_clientes.filter(data_vencimento__gte=hoje).aggregate(total=Sum('plano'))['total'] or 0
    )

    clientes_qs = todos_clientes.order_by('data_vencimento', '-criado_em')

    if filtro == 'vencidos':
        clientes_qs = clientes_qs.filter(data_vencimento__lt=hoje)
    elif filtro == 'vencendo':
        clientes_qs = clientes_qs.filter(
            data_vencimento__gte=hoje,
            data_vencimento__lte=limite_vencendo
        )
    elif filtro == 'em_dia':
        clientes_qs = clientes_qs.filter(data_vencimento__gt=limite_vencendo)

    if busca:
        clientes_qs = clientes_qs.filter(
            Q(nome__icontains=busca)
            | Q(usuario_acesso__icontains=busca)
            | Q(whatsapp__icontains=busca)
            | Q(servidor__icontains=busca)
        )

    paginator = Paginator(clientes_qs, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
        'busca': busca,
        'filtro': filtro,
        'total_clientes': total_clientes,
        'total_ativos': total_ativos,
        'total_vencidos': total_vencidos,
        'total_vencendo': total_vencendo,
        'receita_prevista': receita_prevista,
    }
    return render(request, 'clientes/lista.html', context)


@login_required
def criar_cliente(request):
    if request.method == 'POST':
        form = ClienteForm(request.POST)
        if form.is_valid():
            cliente = form.save()
            messages.success(request, f'Cliente "{cliente.nome}" cadastrado com sucesso!')
            return redirect('lista_clientes')
    else:
        form = ClienteForm()

    return render(request, 'clientes/form.html', {'form': form, 'titulo': 'Novo Cliente'})


@login_required
def editar_cliente(request, id):
    cliente = get_object_or_404(Cliente, id=id)
    if request.method == 'POST':
        form = ClienteForm(request.POST, instance=cliente)
        if form.is_valid():
            form.save()
            messages.success(request, f'Dados de "{cliente.nome}" atualizados!')
            return redirect('lista_clientes')
    else:
        form = ClienteForm(instance=cliente)

    return render(request, 'clientes/form.html', {'form': form, 'titulo': f'Editar: {cliente.nome}'})


@login_required
def renovar_cliente(request, id):
    cliente = get_object_or_404(Cliente, id=id)
    if request.method == 'POST':
        nova_data_str = request.POST.get('nova_data', '').strip()
        hoje = date.today()

        if nova_data_str:
            try:
                cliente.data_vencimento = date.fromisoformat(nova_data_str)
            except ValueError:
                messages.error(request, 'Data inválida informada na renovação.')
                return redirect('lista_clientes')
        else:
            # Se já estava vencido, conta 1 mês a partir de hoje; se ainda está em dia, soma 1 mês no vencimento atual
            base = hoje if (not cliente.data_vencimento or cliente.data_vencimento < hoje) else cliente.data_vencimento
            cliente.data_vencimento = adicionar_um_mes(base)

        cliente.save()
        messages.success(
            request,
            f'Plano de "{cliente.nome}" renovado até {cliente.data_vencimento.strftime("%d/%m/%Y")}!'
        )
    return redirect('lista_clientes')


@login_required
def excluir_cliente(request, id):
    cliente = get_object_or_404(Cliente, id=id)
    if request.method == 'POST':
        nome = cliente.nome
        cliente.delete()
        messages.warning(request, f'Cliente "{nome}" foi excluído.')
        return redirect('lista_clientes')

    return render(request, 'clientes/confirmar_exclusao.html', {'cliente': cliente})