# AutoCar Sistema Integrado — Manual de uso

## 1. Primeiro acesso

Abra o cliente ou a interface web. Informe login e senha. Se o administrador tiver definido uma senha temporária, o sistema exigirá a troca antes de acessar os módulos protegidos.

O administrador deve revisar usuários, permissões, dados da empresa e política de backup antes de iniciar a operação.

## 2. Cadastros

### Empresa

Em **Sistema > Empresa**, informe razão social, nome fantasia, documento, contatos e endereço. Esses dados aparecem nos documentos e impressões A4.

### Usuários e permissões

Em **Sistema > Usuários e permissões**, o administrador pode criar, editar, desativar, reativar e redefinir senhas. As permissões devem seguir a função da pessoa:

- `orders`: ordens de serviço e agenda;
- `sales`: vendas;
- `finance`: financeiro, caixa e contas;
- `inventory`: estoque e movimentações;
- `inventory_transfer`: transferências entre locais;
- `inventory_lots`: lotes, validade e garantia;
- `material_requests`: requisições internas;
- `inventory_approve`: aprovação de inventários;
- `audit`: consulta dos eventos de auditoria.

Administradores possuem acesso total. Não desative o último administrador ativo.

## 3. Clientes, veículos e OS

1. Cadastre o cliente.
2. Cadastre ou selecione o veículo pertencente ao cliente.
3. Crie a OS com serviços, peças, responsável e previsão.
4. Registre checklist de entrada, condição do veículo, diagnóstico e anexos.
5. Envie orçamento quando houver aprovação necessária.
6. Autorize itens adicionais antes da execução.
7. Avance a OS para execução. As peças planejadas serão consumidas transacionalmente.
8. Registre apontamentos de tempo, checklist de saída e termo de entrega.
9. Ao entregar, confirme pagamento e garantia quando aplicável.

Se faltar estoque ou faltar autorização exigida, a transição é recusada sem baixar parcialmente os itens.

## 4. Estoque

### Cadastro e compras

Cadastre peças, óleos, fluidos, baterias, pneus e consumíveis com código, unidade, estoque mínimo, custo, preço, fornecedor e localização. Compras podem informar documento, local, lote, validade e garantia.

O documento de compra é protegido contra importação duplicada. A compra atualiza saldo global, saldo por local, lote, movimentação e conta a pagar em uma transação.

### Locais e transferências

Use **Transferir** para mover material entre almoxarifado, oficina, pneus, baterias ou outros locais. A transferência exige saldo suficiente na origem e não altera o saldo global.

### Inventário físico

1. Abra **Estoque e peças > Inventário físico**.
2. Informe a contagem encontrada.
3. Salve como rascunho.
4. Envie para aprovação.
5. Outro usuário autorizado deve aprovar ou rejeitar.
6. Somente a aprovação aplica divergências ao saldo.

O conferente não pode aprovar ou rejeitar a própria sessão.

### Requisições internas

Crie a requisição para uma OS ou área da oficina. O fluxo é:

```text
requested → separated → delivered → consumed
```

Uma requisição também pode ser cancelada. O estoque somente é baixado na etapa `consumed`, e o lote indicado é validado dentro da mesma transação.

## 5. Vendas e financeiro

Em **Vendas**, registre produtos, serviços, cliente, vendedor, forma de pagamento, recebimento e parcelas. A venda baixa o estoque e cria os registros financeiros relacionados.

Em **Financeiro**, acompanhe:

- caixa aberto e fechado;
- entradas, saídas, sangrias e suprimentos;
- contas a receber;
- contas a pagar;
- categorias;
- comissões;
- relatórios por período.

Cancelamentos exigem motivo e revertem, quando aplicável, valores recebidos, estoque, parcelas e comissão. O histórico permanece auditável.

## 6. Auditoria e sessões

Administradores podem consultar sessões persistentes e revogar acessos em **Sistema > Sessões**. Em **Sistema > Auditoria**, filtre por usuário, ação, entidade e período.

Senhas, salts e hashes nunca aparecem na interface ou nos snapshots. A alteração administrativa de senha invalida as sessões existentes.

## 7. Relatórios e impressões

Use as telas de OS, financeiro e estoque para gerar documentos A4 pelo diálogo nativo de impressão. É possível escolher impressora ou **Salvar como PDF**.

## 8. Rotina diária recomendada

- Abrir o caixa e conferir saldo inicial.
- Conferir OS recebidas e autorizações pendentes.
- Registrar entradas e requisições de materiais.
- Conferir alertas de estoque baixo e validade.
- Fechar caixa no fim do expediente.
- Validar o backup diário.
- Revisar eventos de auditoria sensíveis.

## 9. Rotina de segurança

- Não compartilhe contas.
- Use uma conta individual por colaborador.
- Não use senhas de demonstração em produção.
- Revogue sessões de funcionários desligados.
- Faça backup fora da máquina principal.
- Teste restauração periodicamente.
- Mantenha o servidor atrás de HTTPS quando houver acesso remoto.
