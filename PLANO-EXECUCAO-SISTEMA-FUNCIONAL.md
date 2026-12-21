# AutoCar — plano de execução para a versão funcional

## Objetivo

Entregar uma versão do AutoCar que inicie o backend local de forma confiável, não entre silenciosamente em modo demonstração e use persistência SQLite nos fluxos de clientes, veículos, estoque, ordens de serviço e impressão.

O backend já possui autenticação, SQLite, migrações, estoque, financeiro, usuários, sessões, auditoria e o núcleo persistente de OS. O trabalho desta rodada deve concentrar-se na integração entre Electron e backend, na remoção do fallback de protótipo e na substituição dos formulários antigos por chamadas aos contratos persistentes.

## Diagnóstico que define a ordem do trabalho

1. O Electron pode falhar ao iniciar o backend. No modo de desenvolvimento, `desktop/main.cjs` usa um `cwd` derivado de `process.resourcesPath` mesmo quando o diretório empacotado não existe. Isso reproduz `spawn python3 ENOENT` no sandbox.
2. No pacote instalado, se `autocar-backend.exe` não estiver incluído e Python não estiver instalado na máquina, o backend também não inicia. O erro é ocultado porque a versão empacotada usa `stdio: 'ignore'`.
3. A interface ainda mostra textos de protótipo em `index.html`, inclusive credenciais demonstrativas e a versão `AutoCar v0.1.1 • Protótipo`.
4. O frontend ainda contém caminhos que alteram somente `state`, exibem mensagens como “protótipo offline” ou usam snapshot legado. Isso afeta a nova OS, clientes, veículos e alguns comandos de backup.
5. Não existe um fluxo dedicado de exclusão de clientes. A limpeza geral do sistema não substitui um CRUD de clientes.
6. A impressão de OS já tem uma implementação, mas precisa receber uma OS persistida pelo fluxo novo e ser validada dentro do pacote Electron.

## Regras de execução

- Cada fase deve terminar com testes automatizados, verificação de sintaxe e uma lista de evidências.
- Nenhuma alteração persistente deve ser feita apenas no estado do frontend.
- Toda nova tabela ou coluna deve usar migração SQLite versionada.
- OS, estoque e financeiro devem continuar transacionais.
- Dados antigos devem ser preservados ou migrados. Não apagar registros existentes durante a atualização.
- O modo demonstração só pode existir em desenvolvimento explícito. Ele não deve ser usado silenciosamente em uma instalação de produção.
- O instalador só pode ser publicado quando o backend nativo estiver presente ou quando a instalação declarar claramente um requisito de Python.

## Fase 0 — congelar a base e criar o cenário de reprodução

### Objetivo

Estabelecer uma referência reproduzível antes de alterar o código.

### Atividades

- Criar uma branch de trabalho a partir de `origin/main`.
- Registrar o commit inicial e a versão do pacote.
- Executar `npm ci`.
- Executar `npm run check`.
- Executar a suíte de backend.
- Criar um diretório de dados temporário.
- Iniciar o backend diretamente com `AUTOCAR_DATA_DIR` e uma porta temporária.
- Registrar respostas de `/api/health`, login, criação de usuário, estoque, OS e impressão de dados.
- Executar o Electron com `xvfb` no Linux e guardar o log de inicialização.

### Critério de aceite

Existe um relatório de referência contendo o commit, os testes iniciais, o log do Electron e a confirmação de que a API responde com `databaseSchema: 21`.

## Fase 1 — corrigir a inicialização do backend no Electron

### Objetivo

Impedir que o aplicativo abra sem banco e sem autenticação real.

### Arquivos principais

- `desktop/main.cjs`
- `backend/server.py`
- `package.json`
- `scripts/smoke-backend.ps1`
- novo script de smoke test do Electron, se necessário

### Implementação

1. Calcular o diretório empacotado somente quando `app.isPackaged` for verdadeiro.
2. No desenvolvimento, usar como raiz o diretório do projeto e iniciar `backend/server.py` com um `cwd` existente.
3. No pacote, procurar primeiro `resources/app.asar.unpacked/backend/bin/autocar-backend` ou `.exe`.
4. Se o executável nativo não existir, usar Python apenas quando isso for permitido explicitamente pelo modo de desenvolvimento ou por uma configuração de instalação documentada.
5. Permitir configurar o interpretador por `AUTOCAR_PYTHON` para diagnósticos e ambientes controlados.
6. Gravar stdout e stderr do backend em um arquivo no diretório de dados do usuário. Nunca descartar silenciosamente o erro de inicialização.
7. Esperar a resposta de `/api/health` antes de liberar a tela de login.
8. Se o backend não iniciar, mostrar uma tela de erro operacional com caminho do log, porta usada e instrução de reparo. Não abrir o sistema com dados fictícios.
9. Encerrar o processo filho corretamente no fechamento do Electron.
10. Validar se a porta escolhida está livre e exibir um erro específico quando houver conflito.

### Critério de aceite

- `npm run start:desktop` inicia o backend no sandbox.
- O login do Electron consulta a API real.
- Quando o backend é interrompido, a interface informa indisponibilidade e não libera operações fictícias.
- O log identifica a causa de falhas de inicialização.
- O Electron não usa `cwd` inexistente.

## Fase 2 — remover o modo demonstrativo da instalação funcional

### Objetivo

Eliminar a aparência e o comportamento de avaliação na versão de produção.

### Arquivos principais

- `index.html`
- `app.js`
- `styles.css`
- `package.json`
- `backend/README.md`

### Implementação

- Remover da tela de produção o texto “Acesso demonstrativo do protótipo”.
- Não exibir login e senha padrão na instalação.
- Substituir `AutoCar v0.1.1 • Protótipo` por versão e ambiente reais.
- Trocar a descrição HTML que ainda chama o produto de protótipo.
- Remover ou separar as mensagens “backup demonstrativo” e “ação demonstrativa”.
- Criar uma variável explícita de desenvolvimento, como `AUTOCAR_ALLOW_DEMO=1`, somente para prototipação local.
- Fazer a versão de produção bloquear o carregamento do shell quando não houver backend autenticado.
- Exibir no rodapé o estado real: “Backend local conectado” ou “Backend indisponível”.
- Manter o login de desenvolvimento somente em documentação de desenvolvimento, nunca na interface de produção.

### Critério de aceite

Uma instalação funcional não exibe as palavras “protótipo”, “demonstração” ou credenciais demonstrativas. Sem backend, não é possível acessar clientes, estoque, OS ou financeiro.

## Fase 3 — concluir o CRUD persistente de clientes e veículos

### Objetivo

Fazer com que cadastro, edição, consulta e exclusão sejam operações reais no SQLite.

### Arquivos principais

- `backend/server.py`
- `app.js`
- `tests/test_backend.py`
- novo serviço de clientes, se o tamanho justificar

### Implementação

1. Criar contratos dedicados para clientes e veículos:
   - `GET /api/clients`
   - `POST /api/clients`
   - `GET /api/clients/{id}`
   - `PUT /api/clients/{id}`
   - `DELETE /api/clients/{id}`
   - endpoints equivalentes para veículos ou atualização transacional do cliente.
2. Adicionar migração para campos de arquivamento, se necessário, sem remover clientes históricos.
3. Usar exclusão lógica quando o cliente possuir OS, vendas, agenda ou vínculos históricos.
4. Permitir exclusão física somente quando não houver dependências, ou retornar uma mensagem clara explicando que o registro será arquivado.
5. Validar CPF/documento, login de placa, duplicidade de placa e vínculos entre veículo e cliente no backend.
6. Substituir `state.clients.push(...)` e `client.vehicles.push(...)` por chamadas à API.
7. Adicionar botões de editar, arquivar/excluir e restaurar na tela de clientes.
8. Atualizar a tela somente após a confirmação da API.
9. Remover a dependência de dados fictícios do estado inicial quando o backend fornecer uma base de produção vazia.

### Critério de aceite

Um cliente criado permanece após fechar e reabrir o aplicativo. Um cliente editado aparece igual em outra sessão. A exclusão ou arquivamento informa o motivo quando há histórico e nunca quebra OS, vendas ou agenda.

## Fase 4 — integrar estoque e catálogo sem caminhos paralelos

### Objetivo

Garantir que cadastro e alteração de produtos sempre atinjam as tabelas SQLite e que o frontend não mostre sucesso antes da confirmação do backend.

### Atividades

- Revisar `registerStockPurchase`, ajuste de estoque e edição de produto.
- Criar ou completar endpoints dedicados para edição de item, mantendo compras e movimentos auditados.
- Proibir alteração direta de saldo sem movimento de estoque, exceto em inventário aprovado.
- Fazer o frontend tratar indisponibilidade da API como erro, não como cadastro local silencioso.
- Garantir que foto, custo, preço, unidade, mínimo, máximo, fornecedor e localização sejam persistidos.
- Testar rollback quando a entrada de estoque, conta a pagar ou movimento falhar.

### Critério de aceite

Cadastrar, editar, ajustar e consultar um produto em uma nova sessão produz os mesmos dados. O saldo e o histórico de movimentações permanecem consistentes.

## Fase 5 — substituir a criação legada de OS pela API persistente

### Objetivo

Fazer com que toda nova OS use `WorkOrderService` e deixe de ser registrada apenas no snapshot do frontend.

### Arquivos principais

- `app.js`
- `backend/server.py`
- `backend/work_order_service.py`
- `tests/test_backend.py`
- `PLANO-EXECUCAO-MELHORIAS.md`

### Implementação

1. Alterar o formulário de nova OS para exigir cliente e veículo existentes.
2. Montar o payload conforme `POST /api/work-orders`.
3. Enviar serviços e peças como itens da OS.
4. Receber o ID real da OS e abrir a tela de detalhes persistidos.
5. Remover o cálculo local de número de OS e o texto “criada no protótipo offline”.
6. Manter migração compatível para as OS antigas existentes em `service_orders` ou snapshots.
7. Fazer transições, cancelamento, reversão, checklist, diagnóstico e anexos usarem a OS persistida.
8. Atualizar dashboard e listagem para consultar as OS persistidas, sem misturar registros fictícios e registros reais.
9. Testar criação com cliente, veículo, serviço, peça, aprovação e estoque insuficiente.

### Critério de aceite

Uma OS criada no Electron aparece após reiniciar o aplicativo, possui ID real, itens, histórico e cliente vinculado. A entrada em execução baixa estoque de forma transacional. Uma falha não deixa uma OS parcialmente criada.

## Fase 6 — finalizar impressão de OS e documentos

### Objetivo

Permitir imprimir uma OS real e salvar o documento em PDF pelo fluxo do aplicativo instalado.

### Implementação

- Completar o item ainda pendente de impressão A4 em `PLANO-EXECUCAO-MELHORIAS.md`.
- Fazer `printOrder` carregar sempre a OS persistida quando o ID for real.
- Incluir itens, autorização, descontos, total, cliente, veículo, condição de entrada, checklist, diagnóstico e assinaturas.
- Tratar OS sem checklist ou diagnóstico sem quebrar o documento.
- Validar `window.print()` no Electron empacotado.
- Se o diálogo nativo não for confiável em todos os alvos, implementar exportação PDF via IPC seguro do Electron, sem habilitar Node.js no renderer.
- Garantir que impressão não dependa de dados demonstrativos.

### Critério de aceite

Uma OS nova pode ser impressa após reiniciar o sistema. O documento contém os dados persistidos e pode ser salvo como PDF em Ubuntu e Windows.

## Fase 7 — empacotamento confiável e validação de instalação

### Objetivo

Publicar somente artefatos que contenham o backend correto e possam ser instalados em uma máquina limpa.

### Implementação

1. Manter `scripts/package-windows-release.ps1` como caminho oficial para Windows.
2. Fazer o script falhar se `backend/bin/autocar-backend.exe` não existir antes do empacotamento.
3. Adicionar uma validação que inspecione o conteúdo final do ZIP/NSIS e confirme a presença do backend nativo.
4. Para Linux, confirmar a presença do binário ou declarar claramente o requisito de Python no pacote escolhido.
5. Adicionar um comando de diagnóstico pós-instalação que mostre versão, caminho do backend, caminho do banco e resultado de `/api/health`.
6. Gerar artefatos com versão nova após as correções. Não reutilizar o instalador antigo.
7. Testar em instalação limpa, sem banco antigo e sem Python adicional quando o backend nativo estiver incluído.
8. Testar atualização sobre uma base existente com backup antes da migração.
9. Publicar no GitHub Actions somente depois que os testes de conteúdo do pacote passarem.

### Critério de aceite

O instalador oficial inicia o backend sem exigir Python. O primeiro login cria ou abre o banco correto. O banco continua disponível depois de reiniciar o computador. O pacote não abre em modo demonstração quando o backend está indisponível.

## Fase 8 — teste de aceitação do usuário

### Roteiro mínimo

1. Instalar em uma máquina limpa.
2. Confirmar que o backend inicia sem janela de terminal.
3. Entrar com o administrador configurado.
4. Criar um cliente e um veículo.
5. Fechar e reabrir o sistema. Confirmar o cadastro.
6. Editar o cliente e confirmar a alteração.
7. Arquivar ou excluir o cliente conforme as regras de histórico.
8. Cadastrar um produto e alterar preço, custo e saldo.
9. Criar uma OS persistida com serviço e peça.
10. Avançar a OS, verificar movimento de estoque e imprimir o documento.
11. Fechar e reabrir o sistema. Confirmar OS, estoque e histórico.
12. Interromper o backend e verificar a mensagem de erro, sem acesso fictício.
13. Fazer backup, limpar uma base de teste e restaurar o backup.
14. Repetir o roteiro em Ubuntu e Windows nos alvos suportados.

### Critério de aceite final

Todas as operações do roteiro funcionam em uma instalação limpa e permanecem após reinicialização. Nenhuma tela operacional informa que o sistema é apenas demonstração. Os logs permitem identificar falhas de backend ou de instalação sem acessar o código-fonte.

## Ordem recomendada de commits

1. `fix: iniciar backend electron em desenvolvimento e produção`
2. `fix: bloquear fallback silencioso e remover identidade de prototipo`
3. `feat: adicionar crud persistente de clientes e veiculos`
4. `fix: integrar formularios de estoque ao backend`
5. `feat: criar ordens pelo work order service no electron`
6. `fix: completar impressao de os persistida`
7. `build: validar backend nativo nos instaladores`
8. `test: adicionar smoke test da instalacao funcional`

Cada commit deve passar por `npm run check`, testes de integração, revisão do diff e validação de que não foram incluídas credenciais reais.

## Resultado esperado

Ao final, o AutoCar terá um único caminho operacional: Electron autenticado, backend local ativo, SQLite persistente e contratos reais para clientes, estoque e OS. O snapshot continuará disponível para compatibilidade e backup, mas não será mais o mecanismo principal para criar operações novas.
