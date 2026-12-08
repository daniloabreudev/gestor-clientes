# 02 - Arquitetura e Modelagem de Dados

## 1. Arquitetura do Sistema (MVT - Model-View-Template)
O projeto segue a arquitetura nativa do Django:
- **Model (`clientes/models.py`):** Representa a tabela do banco de dados via ORM.
- **View (`clientes/views.py`):** Contém a lógica de negócio (filtros de busca, paginação, validações).
- **Template (`clientes/templates/`):** Camada de apresentação HTML estilizada com Bootstrap 5.

## 2. Estrutura de Diretórios
```text
gestor-clientes/
├── core/        # Configurações globais (settings, urls raiz)
├── clientes/    # App principal com regras de negócio do CRM
└── docs/        # Documentação de Engenharia de Software