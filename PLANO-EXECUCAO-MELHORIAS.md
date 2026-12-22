# Auto Car — plano contínuo de melhorias

## Objetivo

Evoluir o Auto Car para uma operação completa de oficina mecânica, executando as etapas em sequência, com testes e validação ao final de cada etapa. Ao concluir todas as etapas, realizar auditoria final de código, contratos, migrações, segurança, documentação e sincronizar o resultado com o repositório GitHub.

## Regras de execução

- Cada etapa termina com testes automatizados e verificação de sintaxe.
- Não quebrar os contratos existentes de vendas, estoque, financeiro, backup e snapshot.
- Toda alteração persistente deve usar migração SQLite versionada.
- Operações de OS, estoque e financeiro devem ser transacionais.
- Dados históricos não serão apagados; registros antigos serão migrados ou preservados.
- O Electron continuará local/offline até uma etapa específica de atualização do runtime.
- Ao final de cada etapa, registrar resultado e pendências neste documento.

## Etapas

### Etapa 1 — Núcleo persistente da OS e integração API

- [x] Criar `WorkOrderService` com validações e máquina de estados.
- [x] Criar tabelas `work_orders`, `work_order_items` e `work_order_status_history`.
- [x] Integrar migração SQLite versão 9.
- [x] Expor `POST /api/work-orders`.
- [x] Expor `GET /api/work-orders/{id}`.
- [x] Expor `POST /api/work-orders/{id}/transition`.
- [x] Baixar peças ao entrar em `in_progress`.
- [x] Adicionar testes HTTP dos três endpoints.
- [x] Migrar registros legados de `service_orders`.

**Critério de aceite:** criar uma OS pela API, avançar até execução, baixar peças em uma transação e consultar o histórico completo.

### Etapa 2 — Orçamento e aprovação

- [x] Criar `quotes` e `quote_items` em migração.
- [x] Criar serviço de orçamento e aprovação parcial/total.
- [x] Converter orçamento aprovado em OS.
- [x] Impedir execução sem aprovação quando a OS exigir orçamento.
- [x] Adicionar autorização de serviços adicionais.
- [x] Criar testes de aprovação, recusa, expiração e conversão.

### Etapa 3 — Tela operacional da OS

- [x] Criar tela de detalhes da OS.
- [x] Exibir itens, totais, histórico, cliente e veículo.
- [x] Implementar ações de transição conforme permissão.
- [x] Mostrar bloqueio quando faltar estoque.
- [x] Atualizar impressão A4 com itens reais, autorização, descontos, totais, inspeção, diagnóstico e assinaturas.

### Etapa 4 — Entrada, diagnóstico e execução

- [x] Checklist de entrada e saída.
- [x] Quilometragem, combustível e avarias.
- [x] Diagnóstico técnico e solução executada.
- [x] Fotos e anexos locais.
- [x] Baia, prioridade e apontamento de tempo.

### Etapa 5 — Agenda e capacidade

- [x] Agenda por mecânico e baia.
- [x] Prevenção de conflitos.
- [x] Confirmação, reagendamento e no-show.
- [x] Conversão de agendamento em atendimento.

### Etapa 6 — Financeiro, entrega e pós-venda

- [x] Vincular OS a contas a receber com identificador idempotente.
- [x] Fechamento financeiro da entrega por status `paid`, `partial` ou `pending`.
- [x] Termo de entrega.
- [x] Garantia por serviço e peça.
- [x] Lembretes de revisão e manutenção.
- [x] Histórico completo por veículo.

### Etapa 7 — Gestão, segurança e operação

- [x] Indicadores de ticket, margem, conversão, tempo de ciclo, agenda, no-show e garantias.
- [x] Relatório operacional inicial via `/api/metrics`, incluindo apontamento e produtividade.
- [x] Testes transacionais dos novos fluxos e migração em banco novo.
- [x] Backup/restauração existentes revisados na auditoria da API.
- [x] Revisão de credenciais demonstrativas e modo produção.
- [x] Revisão de permissões, CORS e auditoria.
- [ ] Validação em máquinas físicas Windows e Ubuntu.

### Etapa 8 — Auditoria final e GitHub

- [x] Rodar suíte completa de testes.
- [x] Validar sintaxe Python/JavaScript.
- [x] Conferir migrações em banco novo e banco existente.
- [x] Conferir contratos HTTP e documentação.
- [x] Revisar documentação e README disponíveis no repositório.
- [x] Gerar diff final e revisar arquivos sensíveis.
- [x] Criar commits organizados.
- [x] Fazer push para `origin/main`.
- [x] Confirmar branch remota e estado limpo.

## Registro de execução

### Etapa 1 — início

Implementados o serviço de domínio, consumo transacional de peças, tabelas da OS, migração 9 e endpoints iniciais. A suíte unitária e HTTP da OS passou. A Etapa 2 adicionou migração 10, orçamento, aprovação total/parcial, recusa, conversão em OS e contratos HTTP. A suíte completa chegou a 17 testes aprovados.

**Etapa 3:** a tela de detalhes da OS e o workspace de orçamento foram adicionados ao frontend. Registros legados continuam abrindo em modo resumido; OS persistidas usam os endpoints reais. A validação passou em 17 testes backend, `node --check app.js` e `node --check desktop/main.cjs`. A impressão A4 detalhada permanece para a próxima etapa de documentos.

**Próxima ação imediata:** restaurar/reaplicar a tela operacional da OS e integrar os formulários visuais aos contratos da Etapa 4.

**Etapa 4 — concluída:** a migração 11, o serviço `WorkOrderInspectionService`, os endpoints e a ficha operacional foram implementados. A ficha permite abrir OS persistida ou legado, consultar itens e histórico, avançar status, registrar checklists de entrada/saída, salvar diagnóstico técnico e anexar fotos/documentos locais. A suíte passou com 20 testes, além de `py_compile` e `node --check`.

**Etapas 5 a 7 — concluídas:** a migração 12 e `OperationsService` adicionaram agenda com conflito por mecânico/baia, confirmação, reagendamento, no-show, conversão em OS, termo de entrega, conta a receber idempotente, garantias, lembretes, histórico por veículo e `/api/metrics`. Foram adicionados testes unitários de conflito, conversão, entrega, garantia e lembrete. A suíte final desta etapa passou com 22 testes.

**Pendências deliberadamente mantidas para uma próxima iteração:** tela frontend dedicada para agenda/indicadores/adicionais, notificações de lembretes, testes físicos em Windows/Ubuntu, salvamento visual de uma OS como PDF e testes de interrupção/restauração em máquinas reais. A impressão A4 persistida foi concluída posteriormente; os contratos novos estão disponíveis na API e documentados no README do backend.

**Iteração seguinte — backend concluído:** migrações 13 e 14, conversão idempotente de legados, aprovação obrigatória, autorização de serviços adicionais, condição completa do veículo, apontamento de tempo e indicadores de margem/conversão/produtividade. A suíte passou com 24 testes.

## Estoque — evolução para uso em oficina

- [x] Inventário separado em conferência, envio, aprovação/rejeição, rastreabilidade e auditoria.
- [x] Locais de armazenagem e transferências atômicas entre origem e destino.
- [x] Estrutura de lotes com validade, garantia, custo e localização.
- [x] Requisições internas com solicitação, separação, entrega, consumo e cancelamento.
- [x] Compatibilidade preservada para o endpoint histórico de inventário físico e contratos de OS, vendas e financeiro.
- [x] Migrações SQLite versionadas 19, 20 e 21 com transações, sessões persistentes e inicialização do saldo legado no almoxarifado principal.

## Auditoria final — usuários, permissões e sessões

- [x] API dedicada de usuários sem exposição de credenciais.
- [x] Criação, atualização, desativação, reativação e reset administrativo.
- [x] Troca obrigatória de senha aplicada também no backend.
- [x] Invalidação de tokens em desativação e alteração/reset de senha.
- [x] Preservação de usuários desativados em snapshots e histórico.
- [x] Proteção contra remoção do último administrador ativo por API e snapshot.
- [x] Validação das permissões no backend para módulos protegidos.
- [x] Testes de contratos, segurança, sessões e compatibilidade aprovados.

## Nova rodada — conclusão das melhorias administrativas e operacionais

- [x] Interface completa de edição de usuários, perfis, permissões e senha.
- [x] Sessões persistentes com hash, expiração, última atividade e revogação.
- [x] Consulta administrativa de sessões ativas e revogação individual.
- [x] API e tela de auditoria filtrada.
- [x] Permissões granulares para auditoria, lotes, transferências e requisições.
- [x] Compras integradas a locais, lotes, validade e garantia.
- [x] Alertas de validade e consumo rastreável por lote em requisições.
- [x] Ações operacionais de inventário, transferência, lote e requisição no Electron.
- [x] Health check compatível com `schema` legado e `databaseSchema` real.
- [x] Regressão completa executada antes da sincronização.

## Resultado da auditoria final — 2026-11-28

- [x] `npm run check`, `py_compile`, `node --check`, `unittest` e `git diff --check` executados com sucesso.
- [x] Suíte completa aprovada com 34 testes.
- [x] Migrações 1 a 21 verificadas em banco novo, sem versões ausentes; 46 tabelas críticas inicializadas.
- [x] Autenticação, sessões persistentes, expiração, revogação, troca/reset de senha, permissões, auditoria e último administrador revisados.
- [x] OS, vendas, financeiro, compras, saldos por local, lotes, requisições e snapshots revisados quanto à atomicidade e rastreabilidade.
- [x] Achado corrigido: o endpoint legado de inventário aplicava ajustes sem aprovação. Ele agora cria rascunho e mantém o contrato HTTP de entrada.
- [x] Achado corrigido: o conferente podia aprovar a própria sessão. O backend rejeita autoaprovação/autorrejeição e o Electron oculta essas ações.
- [x] Achado corrigido: o frontend alterava visualmente o saldo ao salvar rascunho. O saldo permanece inalterado até a aprovação.
- [ ] Validação em máquinas físicas Windows e Ubuntu permanece como atividade operacional de implantação, não reproduzível neste ambiente.

### Atualização de execução — 2026-12-22

- [x] Criação de OS pelo Electron substituída pelo `POST /api/work-orders`, com cliente, veículo, serviços e produtos persistentes.
- [x] Teste de rollback para estoque insuficiente adicionado; suíte final aprovada com 36 testes.
- [x] Smoke test do Electron com Xvfb executado; backend iniciado pelo Electron e `/api/health` respondeu com `ok: true`, `schema: 18` e `databaseSchema: 21`.
- [x] Empacotamento Linux/AppImage ajustado para usar a arquitetura nativa do host.
- [x] Plano de auditoria e correção sincronizado com `origin/main`.
- [ ] Validar instalação física Windows/Ubuntu e salvar uma OS real em PDF pelo diálogo nativo.
