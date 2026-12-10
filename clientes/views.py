import calendar
import csv
import io
import json
import re
from datetime import date, datetime, timedelta
from decimal import Decimal, InvalidOperation
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Count, ProtectedError, Q, Sum
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from .forms import AplicativoForm, ClienteForm, PlanoForm, ServidorForm
from .models import Aplicativo, Cliente, Plano, Servidor


def _garantir_dados_iniciais():
    """Popula opções iniciais caso as tabelas auxiliares ainda estejam vazias."""
    if not Servidor.objects.exists():
        for nome in ['UNIPLAY', 'WAREZ', 'SPARK', 'UNITV', 'PADRAO']:
            Servidor.objects.get_or_create(nome=nome)

    if not Aplicativo.objects.exists():
        apps_padrao = [
            'IBO Revenda', 'Uniplay P2P', 'Warez P2P', 'Quixk Player',
            'Zuxo Player', 'IBO Player', 'Bob Player', 'SmartOne',
            'VU Player', 'Lotus', 'P2P Spark', 'Fox Player', 'Outros'
        ]
        for nome in apps_padrao:
            Aplicativo.objects.get_or_create(nome=nome)

    if not Plano.objects.exists():
        planos_padrao = [
            ('Mensal 1 Tela', Decimal('35.00')),
            ('Mensal 2 Telas / Desconto', Decimal('20.00')),
            ('Mensal Premium', Decimal('45.00')),
            ('Trimestral', Decimal('90.00')),
        ]
        for nome, valor in planos_padrao:
            Plano.objects.get_or_create(nome=nome, defaults={'valor': valor})


def adicionar_um_mes(data_base: date) -> date:
    mes = data_base.month + 1
    ano = data_base.year
    if mes > 12:
        mes = 1
        ano += 1
    ultimo_dia_mes = calendar.monthrange(ano, mes)[1]
    dia = min(data_base.day, ultimo_dia_mes)
    return date(ano, mes, dia)


def _parse_data(valor: str):
    valor = (valor or '').strip()
    if not valor:
        return None
    apenas_data = valor.split(' ')[0].strip()
    for fmt in ('%Y-%m-%d', '%d/%m/%Y', '%d-%m-%Y'):
        try:
            return datetime.strptime(apenas_data, fmt).date()
        except ValueError:
            continue
    return None


def _parse_valor_plano(texto_plano: str) -> Decimal:
    texto = (texto_plano or '').upper().strip()
    match = re.search(r'(\d+(?:[.,]\d{1,2})?)', texto)
    if match:
        numero_str = match.group(1).replace(',', '.')
        try:
            return Decimal(numero_str)
        except InvalidOperation:
            pass
    if 'DESCONTO' in texto or 'SEGUNDA TELA' in texto:
        return Decimal('20.00')
    return Decimal('35.00')


def _limpar_whatsapp(valor: str) -> str:
    valor = (valor or '').strip()
    if not valor:
        return ''
    if 'E+' in valor.upper():
        try:
            num = int(float(valor.replace(',', '.')))
            return str(num)
        except ValueError:
            pass
    return re.sub(r'\D', '', valor)


@login_required
def dashboard(request):
    _garantir_dados_iniciais()
    hoje = date.today()
    limite_vencendo = hoje + timedelta(days=3)

    todos_clientes = Cliente.objects.all()
    ativos_qs = todos_clientes.filter(data_vencimento__gte=hoje)

    total_clientes = todos_clientes.count()
    total_ativos = ativos_qs.count()
    total_vencidos = todos_clientes.filter(data_vencimento__lt=hoje).count()
    total_vencendo = todos_clientes.filter(
        data_vencimento__gte=hoje,
        data_vencimento__lte=limite_vencendo
    ).count()
    receita_prevista = ativos_qs.aggregate(total=Sum('plano'))['total'] or 0

    resumo_servidores = (
        ativos_qs.values('servidor__nome')
        .annotate(qtd=Count('id'), receita=Sum('plano'))
        .order_by('-qtd')
    )

    context = {
        'total_clientes': total_clientes,
        'total_ativos': total_ativos,
        'total_vencidos': total_vencidos,
        'total_vencendo': total_vencendo,
        'receita_prevista': receita_prevista,
        'resumo_servidores': resumo_servidores,
    }
    return render(request, 'clientes/dashboard.html', context)


@login_required
def lista_clientes(request):
    _garantir_dados_iniciais()
    busca = request.GET.get('q', '').strip()
    filtro = request.GET.get('filtro', 'todos').strip()
    hoje = date.today()
    limite_vencendo = hoje + timedelta(days=3)

    todos_clientes = Cliente.objects.select_related('servidor', 'aplicativo', 'plano_escolhido').all()
    total_clientes = todos_clientes.count()
    total_vencidos = todos_clientes.filter(data_vencimento__lt=hoje).count()
    total_vencendo = todos_clientes.filter(
        data_vencimento__gte=hoje,
        data_vencimento__lte=limite_vencendo
    ).count()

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
            | Q(whatsapp__icontains=busca)
            | Q(servidor__nome__icontains=busca)
            | Q(dispositivo__icontains=busca)
            | Q(aplicativo__nome__icontains=busca)
            | Q(observacoes__icontains=busca)
        )

    paginator = Paginator(clientes_qs, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
        'busca': busca,
        'filtro': filtro,
        'total_clientes': total_clientes,
        'total_vencidos': total_vencidos,
        'total_vencendo': total_vencendo,
    }
    return render(request, 'clientes/lista.html', context)


@login_required
def criar_cliente(request):
    _garantir_dados_iniciais()
    if request.method == 'POST':
        form = ClienteForm(request.POST)
        if form.is_valid():
            cliente = form.save()
            messages.success(request, f'Cliente "{cliente.nome}" cadastrado com sucesso!')
            return redirect('lista_clientes')
    else:
        form = ClienteForm()

    planos_valores = {str(p.id): f'{p.valor:.2f}' for p in Plano.objects.filter(ativo=True)}
    return render(request, 'clientes/form.html', {
        'form': form,
        'titulo': 'Novo Cliente',
        'planos_valores_json': json.dumps(planos_valores),
    })


@login_required
def editar_cliente(request, id):
    _garantir_dados_iniciais()
    cliente = get_object_or_404(Cliente, id=id)
    if request.method == 'POST':
        form = ClienteForm(request.POST, instance=cliente)
        if form.is_valid():
            form.save()
            messages.success(request, f'Dados de "{cliente.nome}" atualizados!')
            return redirect('lista_clientes')
    else:
        form = ClienteForm(instance=cliente)

    planos_valores = {str(p.id): f'{p.valor:.2f}' for p in Plano.objects.filter(ativo=True)}
    return render(request, 'clientes/form.html', {
        'form': form,
        'titulo': f'Editar: {cliente.nome}',
        'planos_valores_json': json.dumps(planos_valores),
    })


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


# --- GERENCIAMENTO DE PLANOS, SERVIDORES E APLICATIVOS ---

@login_required
def gerenciar_planos(request):
    _garantir_dados_iniciais()
    if request.method == 'POST':
        form = PlanoForm(request.POST)
        if form.is_valid():
            plano = form.save()
            messages.success(request, f'Plano "{plano.nome}" cadastrado!')
            return redirect('gerenciar_planos')
    else:
        form = PlanoForm()

    planos = Plano.objects.all()
    return render(request, 'clientes/gerenciar_planos.html', {'form': form, 'planos': planos})


@login_required
def excluir_plano(request, id):
    plano = get_object_or_404(Plano, id=id)
    if request.method == 'POST':
        nome = plano.nome
        plano.delete()
        messages.warning(request, f'Plano "{nome}" removido.')
    return redirect('gerenciar_planos')


@login_required
def gerenciar_servidores(request):
    _garantir_dados_iniciais()
    if request.method == 'POST':
        form = ServidorForm(request.POST)
        if form.is_valid():
            srv = form.save(commit=False)
            srv.nome = srv.nome.strip().upper()
            srv.save()
            messages.success(request, f'Servidor "{srv.nome}" cadastrado!')
            return redirect('gerenciar_servidores')
    else:
        form = ServidorForm()

    servidores = Servidor.objects.all()
    return render(request, 'clientes/gerenciar_servidores.html', {'form': form, 'servidores': servidores})


@login_required
def excluir_servidor(request, id):
    srv = get_object_or_404(Servidor, id=id)
    if request.method == 'POST':
        try:
            nome = srv.nome
            srv.delete()
            messages.warning(request, f'Servidor "{nome}" removido.')
        except ProtectedError:
            messages.error(request, f'Não é possível excluir "{srv.nome}" porque existem clientes vinculados a ele.')
    return redirect('gerenciar_servidores')


@login_required
def gerenciar_aplicativos(request):
    _garantir_dados_iniciais()
    if request.method == 'POST':
        form = AplicativoForm(request.POST)
        if form.is_valid():
            app = form.save()
            messages.success(request, f'Aplicativo "{app.nome}" cadastrado!')
            return redirect('gerenciar_aplicativos')
    else:
        form = AplicativoForm()

    aplicativos = Aplicativo.objects.all()
    return render(request, 'clientes/gerenciar_aplicativos.html', {'form': form, 'aplicativos': aplicativos})


@login_required
def excluir_aplicativo(request, id):
    app = get_object_or_404(Aplicativo, id=id)
    if request.method == 'POST':
        try:
            nome = app.nome
            app.delete()
            messages.warning(request, f'Aplicativo "{nome}" removido.')
        except ProtectedError:
            messages.error(request, f'Não é possível excluir "{app.nome}" porque existem clientes vinculados a ele.')
    return redirect('gerenciar_aplicativos')


@login_required
def exportar_clientes(request):
    response = HttpResponse(content_type='text/csv; charset=utf-8-sig')
    response['Content-Disposition'] = f'attachment; filename="clientes_teleflix_{date.today()}.csv"'

    writer = csv.writer(response, delimiter=';')
    writer.writerow(['nome', 'whatsapp', 'plano', 'servidor', 'dispositivo', 'aplicativo', 'onde_conheceu', 'data_vencimento', 'observacoes'])

    for c in Cliente.objects.select_related('servidor', 'aplicativo').all().order_by('data_vencimento'):
        writer.writerow([
            c.nome,
            c.whatsapp or '',
            f'{c.plano:.2f}'.replace('.', ','),
            c.servidor.nome,
            c.dispositivo,
            c.aplicativo.nome,
            c.onde_conheceu,
            c.data_vencimento.strftime('%d/%m/%Y') if c.data_vencimento else '',
            c.observacoes or '',
        ])

    return response


@login_required
def importar_clientes(request):
    _garantir_dados_iniciais()
    if request.method == 'POST' and request.FILES.get('arquivo_csv'):
        arquivo = request.FILES['arquivo_csv']
        if not arquivo.name.lower().endswith('.csv'):
            messages.error(request, 'Envie um arquivo no formato .csv.')
            return redirect('importar_clientes')

        conteudo_bytes = arquivo.read()
        texto = None
        for enc in ('utf-8-sig', 'utf-8', 'latin-1', 'cp1252'):
            try:
                texto = conteudo_bytes.decode(enc)
                break
            except UnicodeDecodeError:
                continue

        if not texto:
            messages.error(request, 'Não foi possível ler a codificação do arquivo CSV.')
            return redirect('importar_clientes')

        linhas = texto.splitlines()
        primeira_linha = linhas[0] if linhas else ''
        delimitador = ';' if ';' in primeira_linha else ('\t' if '\t' in primeira_linha else ',')

        leitor = csv.DictReader(io.StringIO('\n'.join(linhas)), delimiter=delimitador)
        criados = 0
        atualizados = 0
        erros = 0

        for linha in leitor:
            dados = {(k or '').strip().lower().lstrip('\ufeff'): (v or '').strip() for k, v in linha.items() if k is not None}
            nome = dados.get('nome') or dados.get('cliente') or ''
            if not nome:
                erros += 1
                continue

            whatsapp = _limpar_whatsapp(dados.get('whatsapp') or dados.get('telefone') or '')
            srv_nome = (dados.get('product_id') or dados.get('servidor') or 'PADRAO').upper()
            servidor_obj, _ = Servidor.objects.get_or_create(nome=srv_nome)

            app_nome = dados.get('app_id') or dados.get('aplicativo') or 'Outros'
            app_obj, _ = Aplicativo.objects.get_or_create(nome=app_nome)

            dispositivo = (dados.get('dispositivo') or 'SMART_TV').upper()
            onde_conheceu = (dados.get('onde_conheceu') or 'OUTRO').upper()
            plano_valor = _parse_valor_plano(dados.get('plan_id') or dados.get('plano') or '35,00')
            observacoes = dados.get('observacao') or dados.get('observacoes') or ''

            vencimento_bruto = ''
            for chave, valor in dados.items():
                if 'vencimento' in chave or chave in ('venc', 'data', 'expira'):
                    if valor:
                        vencimento_bruto = valor
                        break

            vencimento = _parse_data(vencimento_bruto)
            if not vencimento:
                erros += 1
                continue

            _, criado = Cliente.objects.update_or_create(
                nome=nome,
                defaults={
                    'whatsapp': whatsapp,
                    'plano': plano_valor,
                    'servidor': servidor_obj,
                    'dispositivo': dispositivo,
                    'aplicativo': app_obj,
                    'onde_conheceu': onde_conheceu,
                    'data_vencimento': vencimento,
                    'observacoes': observacoes,
                }
            )
            if criado:
                criados += 1
            else:
                atualizados += 1

        messages.success(request, f'Importação concluída: {criados} novos, {atualizados} atualizados e {erros} ignorados.')
        return redirect('lista_clientes')

    return render(request, 'clientes/importar.html')