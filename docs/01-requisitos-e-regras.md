# 01 - Requisitos e Regras de Negócio (MVP)

## 1. Requisitos Funcionais (O que o sistema faz)
- **RF01 - Autenticação:** O usuário (operador) deve fazer login e logout para acessar o painel.
- **RF02 - Cadastrar Cliente:** Permitir cadastrar um cliente com usuário de acesso, nome, plano, valor, dispositivo e status.
- **RF03 - Listar Clientes:** Exibir a carteira de clientes em formato de tabela paginada (10 registros por página).
- **RF04 - Buscar Cliente:** Permitir filtrar a listagem pelo nome do cliente ou pelo usuário de acesso.
- **RF05 - Editar Cliente:** Permitir atualizar os dados de um cliente existente (plano, valor, dispositivo, status).
- **RF06 - Excluir Cliente:** Permitir remover um cliente da base mediante confirmação visual.

## 2. Requisitos Não-Funcionais (Qualidade e Segurança)
- **RNF01 - Segurança de Rotas:** Nenhuma página interna do CRM pode ser acessada sem autenticação (`@login_required`).
- **RNF02 - Integridade Monetária:** Valores financeiros devem ser armazenados com precisão decimal exata (`DecimalField`), nunca em ponto flutuante (`float`).
- **RNF03 - Interface Responsiva:** Telas construídas com Bootstrap 5 para funcionamento em desktop e mobile.

## 3. Regras de Negócio
- **RN01:** O `usuario_acesso` de cada cliente deve ser único na base para evitar duplicidade de login.
- **RN02:** Todo cliente cadastrado inicia com um status explícito (`Ativo`, `Vencido` ou `Teste`).