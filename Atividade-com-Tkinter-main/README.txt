# tk-clientes-pedidos

App demo em Tkinter que gerencia **Clientes** e **Pedidos** com itens.
Banco SQLite local (`app.db`).

## Como rodar
1. Tenha Python 3.10+ instalado.
2. Clone/copiar a pasta do projeto.
3. `python main.py`

(Usa apenas stdlib: `tkinter`, `sqlite3`.)

## Estrutura
- `main.py` — inicializa DB e UI.
- `db.py` — camadas de acesso ao SQLite (clientes, pedidos, itens).
- `models.py` — dataclasses (opcional).
- `views/` — views Tkinter (`clientes_view.py`, `pedidos_view.py`).
- `utils.py` — validações e helpers.

## Registro de IA
Usei prompts baseados no enunciado da atividade. Principais prompts que pedi ao assistente (resumido):

- **Prompt (Pedido com itens)**: criar UI para novo pedido — seleção de cliente via Combobox, data padrão hoje, tabela de itens com adicionar/remover e cálculo automático do total; salvar pedidos e itens de forma transacional no SQLite.
- **Prompt (UX e validações)**: validar campos (data, itens, cliente), mensagens via messagebox, confirmação ao sair com dados não salvos, try/except com logs.
- **Prompt (Extensões)**: exportar pedido para CSV; filtro por intervalo de datas na listagem de pedidos.

O que aceitei e mantive:
- Design do formulário de itens (janela Toplevel) e validações básicas.
- Uso de transação no `create_order` para garantir integridade.

O que modifiquei manualmente (após receber código gerado pela IA):
- Ajustei nomes de funções e mensagens para português.
- Tornei e-mail opcional e telefone opcional (mas com validação quando preenchido).
- Optei por salvar data como ISO string (`YYYY-MM-DD`) e usei `date.today().isoformat()` como padrão.
- Adicionei export CSV simples e proteção contra fechar com dados não salvos.

## Observações
- Recomendo testes com alguns clientes e pedidos para garantir que a UI atende ao que o professor espera.
- Não colei projetos prontos de terceiros — o código foi adaptado e explicado.
