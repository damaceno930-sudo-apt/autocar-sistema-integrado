# Auto Car — análise técnica e plano de evolução

**Data da análise:** 28/11/2026
**Repositório:** `damaceno930-sudo-apt/autocar-sistema-integrado`
**Branch analisada:** `main`

## 1. Diagnóstico executivo

O Auto Car já ultrapassou a fase de protótipo visual. O sistema possui uma base funcional importante para uma oficina mecânica: aplicação desktop offline em Electron, backend local em Python, persistência SQLite, autenticação, permissões, auditoria, clientes, veículos, serviços, vendas, financeiro, estoque, compras, inventário físico, relatórios e empacotamento para Linux e Windows.

A validação executada nesta análise passou em **7 testes de integração HTTP/SQLite**, além da verificação de sintaxe do backend Python e dos módulos JavaScript.

O próximo salto de qualidade não deve ser adicionar telas isoladas. Deve ser transformar a **Ordem de Serviço** no eixo operacional do negócio. Atualmente, a OS é criada e atualizada principalmente no estado/snapshot do frontend. Para uso diário em oficinas, ela precisa ter ciclo de vida, histórico, aprovação do cliente, itens vinculados, controle de execução, autorização de despesas e encerramento financeiro.

## 2. Pontos fortes encontrados

- Arquitetura local/offline adequada para oficinas com Internet instável.
- SQLite com operações financeiras e de estoque transacionais.
- Controle de usuários, permissões por módulo, mecânicos e auditoria.
- Venda direta de peças e serviços com parcelamento, comissão e comprovante.
- Entrada de compras e prevenção de documento/NF duplicado.
- Histórico de estoque, inventário físico em lote, curva ABC, giro e cobertura.
- Relatórios financeiros e de estoque com exportação local e impressão A4/PDF.
- Backups SQLite/JSON e templates de implantação com Nginx, HTTPS e systemd.
- Testes cobrindo autenticação, CORS, rollback, venda, inventário e persistência.

## 3. Lacunas prioritárias para uma oficina real

### 3.1 Ordem de Serviço como processo operacional

A OS precisa deixar de ser apenas um objeto resumido com cliente, veículo, serviço, técnico, status e total. Deve conter:

- abertura, triagem, orçamento, aprovação, execução, revisão, pronto, entregue e cancelada;
- histórico de mudanças de status, usuário, data, motivo e observação;
- quilometragem de entrada e saída, nível de combustível e checklist visual;
- diagnóstico, causa identificada, solução executada e recomendações;
- serviços e peças em linhas separadas, com quantidade, custo, preço, desconto e margem;
- previsão de entrega, baia, responsável e prioridade;
- autorização do cliente registrada antes de iniciar serviços adicionais;
- anexos/fotos locais de avarias, componentes e evidências;
- termo de entrega, observação final e garantia do serviço.

### 3.2 Orçamento e aprovação

O sistema possui catálogo e geração de OS, mas ainda falta um orçamento formal vinculado ao cliente e veículo, com versões, validade, aprovação parcial/total, recusa e conversão em OS. Esse fluxo é essencial para evitar executar serviços sem autorização e para preservar o histórico comercial.

### 3.3 Agenda e capacidade da oficina

A tela de agendamentos existe, mas precisa ser operacional: calendário por dia/semana, baia, mecânico, duração, conflito de horário, encaixe, no-show, confirmação e conversão do agendamento em atendimento.

### 3.4 Integração OS–estoque–financeiro

Vendas diretas já estão bem encaminhadas. O próximo passo é fazer a OS consumir peças e serviços de forma explícita, reservando estoque no orçamento aprovado, baixando no momento definido pela oficina e revertendo corretamente em caso de cancelamento ou devolução.

### 3.5 Dados de oficina e pós-venda

O cadastro deve evoluir para histórico por veículo: serviços anteriores, quilometragem, próximas revisões, garantias, alertas e comunicação de retorno. Também são úteis lembretes de troca de óleo, correia, pneus, revisão e inspeção.

## 4. Roadmap recomendado

### Fase 1 — Núcleo da OS e orçamento

1. Criar entidades persistentes de `work_orders`, `work_order_items`, `work_order_status_history`, `quotes` e `quote_items`.
2. Implementar API dedicada para criar, consultar, editar e mudar status de OS.
3. Implementar orçamento com aprovação, recusa, validade e conversão para OS.
4. Separar peças, serviços e descontos nas linhas da OS.
5. Criar histórico imutável das alterações relevantes.
6. Atualizar a impressão A4 para refletir itens, autorização e assinaturas reais.

**Critério de aceite:** uma recepcionista consegue abrir o atendimento, montar orçamento, registrar aprovação, executar a OS, baixar peças, finalizar e imprimir o documento sem editar o banco ou depender de snapshot manual.

### Fase 2 — Execução da oficina

1. Checklist de entrada e saída do veículo.
2. Diagnóstico e observações técnicas.
3. Fotos locais vinculadas à OS.
4. Quadro de trabalho por status, mecânico e baia.
5. Apontamento de tempo e produtividade.
6. Controle de serviços adicionais com nova aprovação.

### Fase 3 — Agenda e relacionamento

1. Agenda por mecânico e baia com prevenção de conflitos.
2. Confirmação e reagendamento.
3. Histórico completo por cliente e veículo.
4. Próxima revisão e alertas de manutenção.
5. Registro de garantia e retorno.

### Fase 4 — Gestão e confiabilidade

1. Indicadores de conversão de orçamento, ticket médio, margem e ocupação.
2. Relatórios de produtividade por mecânico e tempo de ciclo da OS.
3. Testes de concorrência e recuperação após interrupção.
4. Rotina automática de backup e teste de restauração.
5. Validação física em Windows e Ubuntu.
6. Revisão do runtime Electron antes de qualquer modo remoto.

## 5. Riscos atuais

- O Electron 22 está fora de suporte; deve permanecer offline/local até uma migração planejada.
- A auditoria de dependências de desenvolvimento ainda apresenta vulnerabilidades conhecidas; não aplicar atualizações forçadas sem validar o empacotamento.
- A instalação física em Windows 7/8/10/11 e Ubuntu ainda precisa de validação em máquinas reais.
- O backup local sozinho não protege contra perda do computador; é necessário copiar para mídia ou servidor externo e testar restauração.
- A presença de credenciais demonstrativas no HTML deve ser removida do fluxo de produção e mantida apenas em ambiente de desenvolvimento.

## 6. Ordem de execução sugerida

A recomendação é começar pela **Fase 1**, nesta sequência:

1. modelagem e migração SQLite da OS/orçamento;
2. endpoints e testes de API;
3. serviço de transição de status com auditoria;
4. tela de detalhes da OS;
5. orçamento e aprovação;
6. integração de itens com estoque e financeiro;
7. impressão e comprovantes;
8. testes de regressão e migração de dados existentes.

Essa ordem reduz o risco de criar uma nova interface bonita sobre regras que ainda não estão persistidas e permite evoluir o sistema sem perder as vendas, clientes, estoque e lançamentos já existentes.

## 7. Estado da validação desta análise

- Testes backend: **7 aprovados**.
- Sintaxe `backend/server.py`: **aprovada**.
- Sintaxe `app.js`: **aprovada**.
- Sintaxe `desktop/main.cjs`: **aprovada**.
- Alterações de código nesta etapa: **nenhuma**; esta etapa consolidou o diagnóstico e a sequência segura de implementação.
