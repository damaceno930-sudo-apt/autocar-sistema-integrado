# Backend local do AutoCar

O backend é um servidor HTTP local escrito somente com a biblioteca padrão do Python. Ele não acessa a Internet, não usa APIs externas e não depende de pacotes Python de terceiros em tempo de execução.

## Execução

```bash
python3 backend/server.py
```

A API fica em `http://127.0.0.1:8765` e o banco padrão em `~/.autocar-sistema/autocar.db`. O Electron inicia e encerra o processo automaticamente. Para testes, a pasta pode ser alterada com `AUTOCAR_DATA_DIR` ou o arquivo com `AUTOCAR_DB`.

## Recursos implementados

- autenticação local com PBKDF2-HMAC-SHA256, salt individual e token de sessão em memória;
- usuários, perfis, permissões por módulo e identificação de mecânico;
- SQLite com tabelas normalizadas de usuários, clientes, veículos, estoque, catálogo de serviços, ordens, vendas, financeiro, fornecedores e auditoria;
- snapshot operacional compatível com o estado do frontend, permitindo persistir alterações sem conexão externa;
- backup binário SQLite e backup JSON, restauração administrativa, limpeza completa mantendo o administrador;
- CORS com allowlist exata (`AUTOCAR_ALLOWED_ORIGINS`), tokens de sessão com validade limitada e limitação de tentativas de login (considera o IP encaminhado apenas quando o peer é loopback, para integração segura com Nginx);
- seed de produção sem registros demonstrativos e com senha inicial única definida por `AUTOCAR_ADMIN_PASSWORD`.

## Endpoints principais

- `GET /api/health`
- `POST /api/auth/login`
- `POST /api/auth/logout`
- `GET /api/users`: lista usuários sem senha, salt ou hash; exclusivo para administradores;
- `POST /api/users`: cria usuário com senha protegida por PBKDF2; exclusivo para administradores;
- `PUT /api/users/{id}`: atualiza perfil, permissões, mecânico e opcionalmente a senha; exclusivo para administradores;
- `DELETE /api/users/{id}`: desativa logicamente o usuário, preservando histórico e vínculos; exclusivo para administradores;
- `POST /api/auth/change-password`: troca a senha do usuário autenticado informando a senha atual;
- `POST /api/users/{id}/password-reset`: redefine a senha por administrador, invalida sessões e exige nova troca no próximo login;
- `POST /api/users/{id}/reactivate`: reativa uma conta desativada; exclusivo para administradores;
- `GET /api/state`
- `PUT /api/state`
- `GET /api/backup/sqlite`
- `GET /api/backup/json`
- `POST /api/backup/import`
- `POST /api/admin/clear`

O gerenciamento de credenciais usa a API dedicada de usuários. Senhas, salts e hashes não fazem parte das respostas nem do snapshot geral. A senha exige pelo menos oito caracteres, logins são únicos e a API impede que o último administrador perca o acesso administrativo.
O `DELETE` não remove fisicamente o registro: marca `active=0`, invalida os tokens existentes e impede novos logins. Não é permitido desativar o próprio usuário, o último administrador ativo ou repetir a desativação de uma conta já inativa.
Uma redefinição administrativa marca `mustChangePassword=true`; a sessão anterior é invalidada e o usuário deve trocar a senha após autenticar. Enquanto a troca estiver pendente, o backend bloqueia as rotas protegidas e permite apenas logout e `change-password`. A senha atual nunca é retornada pela API.

## Ordens de serviço e orçamentos

O fluxo operacional persistente de OS exige autenticação e a permissão `orders` ou acesso administrativo:

- `POST /api/work-orders`: cria uma OS com cliente, veículo, itens e responsável;
- `GET /api/work-orders/{id}`: consulta a OS, itens e histórico de status;
- `POST /api/work-orders/{id}/transition`: executa uma transição válida; ao entrar em `in_progress`, baixa as peças planejadas em uma transação e registra o movimento de estoque;
- `POST /api/quotes`: cria um orçamento;
- `GET /api/quotes/{id}`: consulta orçamento e itens;
- `POST /api/quotes/{id}/send`: envia o orçamento para aprovação;
- `POST /api/quotes/{id}/decide`: aprova, aprova parcialmente ou recusa os itens;
- `POST /api/quotes/{id}/convert`: converte os itens aprovados em uma nova OS.

### Inspeção, diagnóstico e anexos da OS

Os contratos abaixo usam a mesma autenticação e permissão `orders`:

- `GET /api/work-orders/{id}/inspection`: retorna checklists, diagnósticos e metadados de anexos;
- `POST /api/work-orders/{id}/checklist`: grava ou atualiza itens de checklist. O corpo contém `checklist_type` (`intake`, `delivery` ou `inspection`) e `items[]` com `item_code`, `item_label`, `result` (`ok`, `attention`, `damaged`, `not_checked` ou `not_applicable`) e observações opcionais;
- `POST /api/work-orders/{id}/diagnosis`: registra reclamação, constatações, causa, solução, recomendações e `diagnostic_status`;
- `POST /api/work-orders/{id}/attachments`: recebe `attachment_type`, `original_name`, `mime_type`, `description` e `content_base64`. O conteúdo é salvo em `AUTOCAR_DATA_DIR/files/work-orders/{id}` e somente o caminho relativo e os metadados são persistidos no SQLite.

A migração SQLite versão 11 cria `work_order_checklists`, `work_order_diagnostics` e `work_order_attachments`. O upload é limitado a 10 MB, remove componentes de caminho do nome original e usa um identificador aleatório para o arquivo armazenado.

A criação do orçamento não baixa estoque. A peça só é baixada quando a OS convertida entra em execução. Se faltar saldo em qualquer item, a mudança de status e todas as baixas são revertidas.

## Agenda, entrega e pós-venda

A migração SQLite 12 cria a capacidade operacional e exige a mesma autenticação e permissão `orders`:

- `GET /api/schedule?start=ISO&end=ISO` e `POST /api/schedule`: consulta e cria agenda por mecânico/baia; intervalos sobrepostos são rejeitados;
- `GET /api/appointments/{id}`, `POST /api/appointments/{id}/transition` e `POST /api/appointments/{id}/convert`: consulta, confirma/reagenda/marca no-show/cancela e converte em OS recebida;
- `POST /api/work-orders/{id}/delivery` e `GET /api/work-orders/{id}/delivery`: registra termo de entrega, quilometragem, combustível, assinatura e estado financeiro, marcando a OS como entregue;
- `POST /api/work-orders/{id}/warranties`: registra garantia de serviço ou peça;
- `POST /api/maintenance-reminders`: registra lembrete de revisão/manutenção;
- `GET /api/vehicles/{id}/history`: consolida OS e lembretes do veículo;
- `GET /api/metrics`: retorna OS, faturamento, ticket médio, ciclo, agenda, no-shows e garantias ativas.

Quando a tabela financeira está disponível, a entrega cria a conta a receber determinística `rec-os-{id}` com `order_id`; `INSERT OR IGNORE` torna a operação idempotente e evita duplicidade em reenvios. A baixa ou parcelamento posterior continua usando os endpoints financeiros existentes.

## Migração de legados e autorização

A migração SQLite 13 converte registros de `service_orders` para `work_orders` sem apagar a tabela antiga. Cada OS migrada recebe `legacy_source_id`, clientes e veículos ausentes são criados com identificação de legado e a migração pode ser executada novamente sem duplicar registros. A sincronização de snapshot preserva clientes e veículos ainda referenciados por OS.

OS criadas com `requires_approval=true` não podem avançar para `approved` sem `customer_authorized_at`. Orçamentos convertidos registram automaticamente a autorização decorrente da decisão aprovada.

- `POST /api/work-orders/{id}/additional-items`: adiciona serviço ou peça adicional;
- `POST /api/work-orders/{id}/authorize-item`: recebe `item_id`, `decision` (`approved` ou `rejected`) e motivo;
- `POST /api/work-orders/{id}/vehicle-condition`: recebe `phase` (`intake` ou `delivery`), quilometragem, combustível e avarias;
- `POST /api/work-orders/{id}/time-entries`: registra mecânico, início/fim, minutos e observações.

A migração 14 cria autorizações de itens e apontamentos de tempo. A entrada em execução bloqueia a OS se houver adicional não autorizado.

## CRUD financeiro

O módulo financeiro exige administrador ou usuário com a permissão `finance`:

- `GET /api/finance/summary`: resumo do caixa e listas de contas, movimentos e comissões;
- `GET/POST /api/finance/transactions`: listar e criar receitas/despesas manuais;
- `GET/POST /api/finance/receivables`: listar e criar contas a receber;
- `GET/POST /api/finance/payables`: listar e criar contas a pagar;
- `PUT /api/finance/receivables/{id}` e `PUT /api/finance/payables/{id}`: baixa parcial ou total;
- `POST /api/finance/cash/open`: abrir caixa;
- `POST /api/finance/cash/movement`: registrar entrada, saída, sangria ou suprimento;
- `POST /api/finance/cash/close`: fechar caixa com saldo contado;
- `POST /api/finance/sales`: registrar venda, receita pendente, parcelas, conta a receber e comissão; a resposta inclui o comprovante vinculado ao ID salvo;
- `GET /api/finance/sales/{id}`: reconsultar comprovante persistido, itens, pagamento e parcelas;
- `POST /api/finance/sales/{id}/cancel`: cancelar e reverter venda, estoque, parcelas, comissão e valores recebidos;
- `GET/POST /api/finance/categories`: consultar e cadastrar categorias de receita/despesa;
- `DELETE /api/finance/transactions/{id}`: cancelar logicamente um lançamento, mantendo auditoria.
- `POST /api/inventory/purchase`: registrar compra manual ou importação XML, atualizar estoque e criar conta a pagar vinculada.
- `GET /api/finance/report?startDate=AAAA-MM-DD&endDate=AAAA-MM-DD`: relatório de fluxo de caixa, receitas/despesas, categorias, pendências e consolidação diária.
- `GET /api/inventory/movements?limit=100`: histórico de entradas, saídas, devoluções e ajustes físicos.
- `POST /api/inventory/adjust`: ajustar o saldo físico de um item, registrando motivo, usuário e saldo anterior/novo.
- `POST /api/inventory/physical-count`: conferir vários itens em lote, calcular divergências e ajustar automaticamente os saldos, criando uma movimentação auditada para cada item alterado; cada item e a sessão completa são persistidos.
- `GET /api/inventory/physical-count/{sessionId}`: recuperar comprovante de inventário com saldos, diferenças, valores e responsável.
- `GET /api/inventory/report?startDate=AAAA-MM-DD&endDate=AAAA-MM-DD`: relatório de entradas, consumo, ajustes, valor armazenado, giro, cobertura e curva ABC.

Baixas exigem caixa aberto e criam automaticamente uma movimentação de entrada ou saída vinculada à conta. Todas as operações financeiras importantes geram auditoria no SQLite. O frontend usa esses endpoints na aba Financeiro e na finalização de venda direta, incluindo forma de pagamento e quantidade de parcelas.

Entradas de compra aceitam `supplier`, `documentNumber`, `dueDate`, `paymentMethod` e uma lista de `items` com código, quantidade e custo unitário. O número do documento é único para impedir a importação duplicada da mesma NF-e.

As vendas persistem seus itens em `sale_items`. Ao registrar um produto, o saldo é baixado; ao cancelar, o produto é devolvido ao estoque e os itens ficam marcados com `reversed_at`. Se houver valor recebido, o cancelamento exige caixa aberto e registra uma saída de estorno vinculada à venda.

O relatório considera movimentos reais do caixa para entradas/saídas e lançamentos financeiros não cancelados para receitas/despesas. O frontend permite exportar o resultado localmente em JSON e CSV.

Na aba Relatórios, a opção “Imprimir / salvar PDF” monta um documento A4 com cabeçalho da empresa, período, indicadores, categorias, fluxo diário e contas pendentes. A impressão usa o mecanismo nativo do navegador/Electron; no diálogo do sistema o usuário pode imprimir ou selecionar “Salvar como PDF”, sem Internet ou biblioteca externa.

O estoque registra movimentações em `stock_movements`: entradas de compras/XML, saídas de vendas, devoluções de cancelamentos e ajustes manuais. Cada registro guarda código, quantidade, saldo anterior, saldo resultante, custo, motivo, referência, usuário e data.

O inventário físico em lote usa uma única sessão identificada, valida todos os códigos e contagens dentro de uma transação SQLite e só registra divergências reais. Itens sem diferença permanecem sem nova movimentação; cada ajuste guarda a sessão, o motivo, o usuário e os saldos anterior/resultante. A aplicação do ajuste exige aprovação de um segundo usuário autorizado.

## Builds nativos do backend

No Ubuntu ARM64, execute `./scripts/build-backend.sh`. O script usa PyInstaller, valida que o resultado é ELF ARM aarch64 e grava `backend/bin/autocar-backend`. O pacote Linux é reconstruído com `npm run package:linux`; o backend pode ser validado isoladamente com `AUTOCAR_PORT=8877 AUTOCAR_DATA_DIR=/tmp/autocar-native backend/bin/autocar-backend` e consulta a `/api/health`.

O executável Windows x64 precisa ser compilado em uma máquina Windows x64, pois PyInstaller não produz um binário Windows x64 nativo a partir deste host Linux ARM64. Nessa máquina, instale PyInstaller e execute `powershell -ExecutionPolicy Bypass -File scripts/build-backend.ps1`; depois rode `npm run package:windows` ou o script portátil. O empacotamento agora recusa continuar quando `backend/bin/autocar-backend.exe` não existe.

O relatório classifica os itens pela participação acumulada no valor consumido: classe A até o primeiro grupo que atinge 80%, classe B até 95% e classe C no restante. O giro é calculado como consumo dividido pelo estoque médio observado; a cobertura estima quantos dias o saldo atual atende ao consumo médio do período.

Na tela do relatório de estoque, “Imprimir / salvar PDF” gera um documento A4 com cabeçalho da empresa, período, indicadores, curva ABC, giro, cobertura e movimentação diária. A saída usa `window.print()` e o diálogo nativo do Electron/navegador, permitindo imprimir ou selecionar “Salvar como PDF” sem Internet.

## Backend nativo para instaladores

Para o aplicativo não depender de Python instalado na máquina do usuário, compile o backend no mesmo sistema operacional/arquitetura do instalador:

```bash
python3 -m pip install pyinstaller
npm run build:backend
npm run package:linux
```

No Windows, use `scripts/build-backend.ps1` em um ambiente Windows e depois `npm run package:windows`. O Electron procura primeiro `backend/bin/autocar-backend` ou `autocar-backend.exe`; se não encontrar, usa `python3`/`python` como fallback de desenvolvimento.

## Produção e publicação web

O padrão continua sendo backend local em `127.0.0.1:8765`, adequado ao cliente Electron offline. O cliente servido por HTTPS/Nginx usa a API na mesma origem (`/api`), sem banco no navegador; isso requer proxy reverso e uma origem publicada via TLS. Para acesso remoto, use a interface web servida pelo Nginx em navegador HTTPS; não carregue conteúdo remoto no Electron 22, cuja versão foi preservada apenas para execução offline em Windows antigo. Configure `AUTOCAR_ALLOWED_ORIGINS` como lista explícita, sem curingas, e mantenha a API não exposta diretamente à Internet. Para uma primeira base de produção vazia, defina `AUTOCAR_ENV=production`, `AUTOCAR_ADMIN_LOGIN` e `AUTOCAR_ADMIN_PASSWORD` (12 caracteres ou mais) antes do primeiro start; o seed cria apenas o administrador e elimina cadastros de demonstração. Veja [DEPLOY.md](../DEPLOY.md) e os arquivos em `deploy/`.

Cada requisição é serializada sobre a conexão SQLite compartilhada, os tokens expiram após 12 horas e tentativas inválidas de login são limitadas por endereço de origem. Esses controles não substituem HTTPS, backups externos, gestão de segredos nem atualização do sistema operacional.

### Evolução do estoque para operação de oficina

A migração 19 adiciona o fluxo de inventário com os estados `draft`, `pending_approval`, `approved` e `rejected`. O endpoint legado `POST /api/inventory/physical-count` permanece compatível como entrada de conferência, mas agora também cria um rascunho para não contornar a dupla validação; o fluxo recomendado usa `POST /api/inventory/physical-count/draft`, `POST /api/inventory/physical-count/{sessionId}/submit` e `POST /api/inventory/physical-count/{sessionId}/approve` com `{approved:true}` ou `{approved:false,reason:"..."}`. A aprovação exige administrador, gerente ou a permissão `inventory_approve`, é transacional, idempotente por estado e rejeita o próprio conferente.

A migração 20 cria `stock_locations`, `stock_item_locations` e `stock_lots`. O estoque legado é associado automaticamente ao local “Almoxarifado principal”. Os contratos são `GET/POST /api/inventory/locations`, `POST /api/inventory/transfer` (origem, destino, código e quantidade), `GET/POST /api/inventory/lots` e `GET /api/inventory/lots?code=...`. Transferências registram saída e entrada com a mesma referência, sem alterar o saldo global do item.

Requisições internas são persistidas em `material_requests` e `material_request_items`, com os estados `requested`, `separated`, `delivered`, `consumed` e `cancelled`. Use `POST /api/inventory/material-requests` para solicitar, `POST /api/inventory/material-requests/{id}/transition` com `action` igual a `separate`, `deliver`, `consume` ou `cancel`, e `GET` para consulta. O consumo efetivo só baixa o estoque na transição `consume`, dentro da mesma transação que fecha a requisição.

### Auditoria final de usuários, permissões e sessões

A administração de usuários está separada do snapshot operacional e não retorna senha, salt ou hash. O fluxo completo cobre criação, atualização, desativação lógica, reativação, reset administrativo, troca obrigatória e logout. Usuários desativados permanecem no banco e nos snapshots para preservar autoria histórica; tokens de contas desativadas, resetadas ou com senha alterada são invalidados imediatamente.

A atualização administrativa de senha pelo `PUT /api/users/{id}` agora segue as mesmas regras do reset dedicado: invalida sessões existentes, marca `mustChangePassword` e registra auditoria. A troca pelo próprio usuário exige a senha atual, remove a exigência pendente e nunca expõe credenciais. Rotas protegidas continuam bloqueadas enquanto a troca obrigatória estiver pendente.

A auditoria também protege o último administrador ativo durante restauração de snapshot, impede desativação do próprio usuário e mantém a regra de pelo menos um administrador ativo. Permissões de administrador são normalizadas para `all`; módulos sensíveis usam autorização no backend, independentemente da interface Electron.

### Administração, sessões e auditoria

A administração de usuários possui edição completa no Electron e usa `PUT /api/users/{id}` para nome, login, perfil, permissões e senha opcional. A alteração de senha invalida sessões e exige troca no próximo login. A migração 21 cria `auth_sessions`, armazenando somente o hash do token, usuário, origem, agente, criação, última atividade, expiração e revogação.

Os contratos `GET /api/auth/sessions` e `DELETE /api/auth/sessions/{id}` permitem ao administrador consultar e revogar sessões. `POST /api/auth/logout` revoga a sessão persistida. `GET /api/audit-logs` permite administradores ou usuários com a permissão `audit` consultarem eventos filtrados por usuário, ação, entidade e período.

A versão legada `schema: 18` do health check foi preservada para consumidores existentes e o campo `databaseSchema: 21` informa a versão real das migrações.

### Estoque operacional integrado

Entradas de compra aceitam `locationId`, `lotNumber`, `expiryDate` e `warrantyUntil`, atualizando simultaneamente o saldo global, o saldo por local e o lote. Lotes vencidos ou próximos do vencimento podem ser consultados por `GET /api/inventory/lots/alerts?days=30`. Requisições internas podem apontar para um lote específico; o consumo valida e baixa o lote dentro da mesma transação.

As permissões granulares opcionais são `inventory_transfer`, `inventory_lots`, `material_requests`, `inventory_approve` e `audit`. A permissão ampla `inventory` continua compatível e autoriza as operações existentes.
