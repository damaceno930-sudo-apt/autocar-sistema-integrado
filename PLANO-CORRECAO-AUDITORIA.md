# AutoCar — auditoria de dados e plano de correção

**Data:** 21/12/2026  
**Escopo:** Fases 5 a 8, persistência de OS, impressão, empacotamento e aceitação possível no sandbox.

## Resultado executivo

A auditoria automatizada não encontrou inconsistências transacionais nos fluxos cobertos. A criação de OS agora usa `POST /api/work-orders`; a criação registra histórico inicial, a transição para execução consome peças de forma transacional e uma falha de estoque mantém o status anterior e o saldo original. A suíte passou com **36 testes**.

A aceitação física em Windows e a impressão nativa no diálogo do Electron não puderam ser executadas neste ambiente Linux sem Windows, NSIS, Wine ou uma instalação física. Isso permanece como limitação de evidência, não como aprovação desses alvos.

## Auditoria executada

| Área | Verificação | Resultado | Evidência |
|---|---|---|---|
| Clientes e veículos | Relações e duplicidade de placa nos testes HTTP | Aprovado | `tests/test_backend.py`, Fases 3–4 |
| Ordens de serviço | Criação com cliente, veículo, serviço e peça | Aprovado | `test_work_order_api_creates_transitions_and_consumes_parts` |
| OS e estoque | Falha ao consumir estoque insuficiente | Aprovado | `test_work_order_api_insufficient_stock_does_not_create_partial_order` |
| Histórico da OS | Histórico de transições persistido | Aprovado | Teste HTTP de OS e testes do serviço |
| Inventário | Rollback de contagem inválida e saldo sem alteração | Aprovado | `test_invalid_inventory_count_rolls_back_prior_updates` |
| Vendas/financeiro | Venda normalizada e preservada contra snapshot | Aprovado | `test_sale_receipt_uses_persisted_sale_id_and_survives_snapshot` |
| Fornecedores/produtos | Edição persistente e saldo preservado | Aprovado | `test_product_and_supplier_edit_are_persisted` |
| Usuários/sessões | Credenciais não expostas, revogação e senha | Aprovado | Testes de usuários e sessões |
| Legado de criação de OS | Busca por cálculo local e mensagem de protótipo | Aprovado | Auditoria estática sem ocorrências |
| Banco de produção vazio | Seed sem clientes, OS, estoque ou catálogo fictícios | Aprovado | `test_production_seed_has_no_demo_data_and_requires_a_secret` |

## Correções aplicadas neste ciclo

1. O formulário de nova OS exige cliente e veículo existentes e envia a criação ao `WorkOrderService`.
2. A geração de OS a partir da venda envia itens de serviço e produto para a API, sem `state.orders.unshift`.
3. A abertura do modal atualiza veículos conforme o cliente escolhido.
4. A impressão de OS persistida busca detalhes e inspeção antes de montar o documento A4, incluindo itens, autorização, totais, condição, checklists, diagnóstico e assinaturas.
5. O empacotamento Windows passou a solicitar NSIS, ZIP e portable e falha se o backend nativo ou os artefatos esperados não existirem.
6. O AppImage passou a usar a arquitetura nativa do host, evitando gerar um cliente x64 com backend ARM embutido.

## Achados e status

### A-01 — validação física Windows pendente

- **Severidade:** média, evidência de release incompleta.
- **Evidência:** o sandbox não possui PowerShell, NSIS nativo, Wine ou Windows; portanto não foi possível executar `package-windows-release.ps1`, instalar NSIS ou abrir o instalador.
- **Correção proposta:** executar o workflow `windows-release.yml` em Windows, verificar NSIS/ZIP/portable, executar `scripts/smoke-backend.ps1` e instalar em uma máquina limpa.
- **Status:** pendente externo, não reproduzível neste sandbox.

### A-02 — impressão nativa Electron pendente

- **Severidade:** média, validação de interface.
- **Evidência:** o smoke test com `xvfb-run` abriu o Electron, iniciou o backend e `/api/health` respondeu `ok: true`, `schema: 18` e `databaseSchema: 21`. O código de `printOrder()` foi revisado e a suíte valida os dados da OS, mas `window.print()` e o salvamento PDF dependem de uma sessão de impressão real.
- **Correção proposta:** executar smoke test no Electron Linux e Windows, salvar uma OS real como PDF e conferir visualmente dados de cliente, veículo, itens, totais, inspeção, diagnóstico e assinaturas.
- **Status:** smoke test Linux aprovado; salvamento PDF e validação Windows ainda pendentes.

### A-03 — auditoria de dependências npm já conhecida

- **Severidade:** média para uso conectado; baixa para instalação local offline.
- **Evidência:** `TODO.md` registra advisories em dependências de desenvolvimento do Electron Builder; `npm audit --omit=dev` foi registrado como sem vulnerabilidades.
- **Correção proposta:** atualizar Electron/Builder em ciclo separado, com matriz de compatibilidade e testes de Windows; não aplicar override incompatível sem validação.
- **Status:** aberto e deliberadamente não alterado neste ciclo.

## Roteiro final de aceitação

1. Em Windows nativo, gerar o backend com `build-backend.ps1`.
2. Executar `package-windows-release.ps1` e confirmar NSIS, ZIP, portable e backend no conteúdo.
3. Instalar em base limpa, configurar senha exclusiva, criar cliente, veículo, produto e OS.
4. Fechar e reabrir; conferir cliente, estoque, OS, histórico e movimentos.
5. Avançar a OS até execução; confirmar baixa de estoque e testar estoque insuficiente.
6. Imprimir e salvar PDF; conferir conteúdo A4.
7. Parar o backend; confirmar mensagem de indisponibilidade sem dados fictícios.
8. Fazer backup, restaurar uma cópia de teste e repetir a consulta dos registros.

## Critério de encerramento

Os itens automatizáveis foram aprovados. O smoke test Electron/Linux foi concluído; A-01 e a validação de PDF/Windows de A-02 devem ser executados em máquinas alvo antes de publicar um instalador como validado para Windows. A-03 requer atualização de runtime em uma fase própria e não deve ser resolvido por alteração de dependência sem testes.
