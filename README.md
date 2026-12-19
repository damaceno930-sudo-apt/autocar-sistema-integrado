# AutoCar Sistema Integrado

Sistema de gestão **offline** para oficinas mecânicas: clientes, veículos, ordens de serviço, estoque, vendas e financeiro, em um único aplicativo.

O projeto é composto por:

- **Interface** em HTML/CSS/JavaScript puro (`index.html`, `styles.css`, `app.js`);
- **Cliente desktop** em Electron, que carrega a interface localmente e inicia o backend automaticamente;
- **Backend** em Python (somente biblioteca padrão, sem dependências de terceiros) com banco **SQLite**, que expõe uma API HTTP local.

Depois de instalado, o aplicativo funciona sem Internet, sem API externa e sem CDN.

## Funcionalidades

- **Ordens de serviço e orçamentos**: checklist de entrada e saída, diagnóstico, anexos (até 10 MB), autorização de itens adicionais, apontamento de horas, termo de entrega e garantias.
- **Agenda**: agendamento por mecânico/baia, com detecção de conflito de horários, e conversão do agendamento em OS.
- **Estoque**: peças e consumíveis, movimentações, múltiplos locais, transferências, lotes com validade e garantia, requisições internas, inventário físico com aprovação por um segundo usuário e curva ABC.
- **Compras**: entrada manual ou por importação de XML de NF-e, com bloqueio de documento duplicado e geração automática de conta a pagar.
- **Vendas**: venda direta de peças sem abrir OS, carrinho com desconto por item, vendedor, comissão e cálculo de troco.
- **Financeiro**: caixa (abertura, sangria, suprimento e fechamento), contas a pagar e a receber, categorias, comissões e relatórios por período.
- **Segurança e administração**: usuários com permissões por módulo, senhas com PBKDF2-HMAC-SHA256, sessões persistentes revogáveis, troca obrigatória de senha, trilha de auditoria e backup/restauração.
- **Relatórios**: vendas, serviços prestados, fluxo de caixa, estoque, aniversariantes e impressão em A4 ou PDF.

## Estrutura do repositório

```text
.
├── index.html, styles.css, app.js   # interface
├── desktop/main.cjs                 # processo principal do Electron
├── backend/                         # API Python + SQLite (server.py e serviços)
├── tests/                           # testes automatizados (unittest)
├── scripts/                         # scripts de build e empacotamento
├── deploy/                          # modelos de systemd, Nginx, .env e backup
├── public/                          # logotipo e rotas
└── .github/workflows/               # CI e builds de release
```

## Requisitos

| Para | Você precisa de |
| --- | --- |
| Rodar em desenvolvimento | Node.js 20+, npm e Python 3 |
| Gerar o backend nativo | Python 3 e [PyInstaller](https://pyinstaller.org) |
| Gerar instaladores Windows | Uma máquina Windows (ou o workflow do GitHub Actions) |
| Gerar pacotes Linux | Ubuntu/Debian com `dpkg-deb` |

O Electron está fixado na versão `22.3.27` para manter compatibilidade com Windows 7/8/10. Por isso ele deve ser usado **apenas no modo local/offline**, sem carregar conteúdo remoto.

## Início rápido (desenvolvimento)

```bash
git clone https://github.com/damaceno930-sudo-apt/autocar-sistema-integrado.git
cd autocar-sistema-integrado
npm install

# Opção 1: abrir o aplicativo desktop (inicia o backend sozinho)
npm run start:desktop

# Opção 2: rodar só o backend
npm run start:backend
```

O backend fica em `http://127.0.0.1:8765`. Para conferir se está no ar:

```bash
curl http://127.0.0.1:8765/api/health
```

O banco padrão fica em `~/.autocar-sistema/autocar.db`.

## Configuração

O backend é configurado por variáveis de ambiente:

| Variável | Descrição |
| --- | --- |
| `AUTOCAR_ENV` | Use `production` para criar uma base vazia, apenas com o administrador. |
| `AUTOCAR_ADMIN_LOGIN` | Login do administrador inicial. |
| `AUTOCAR_ADMIN_PASSWORD` | Senha do administrador inicial (12 caracteres ou mais em produção). |
| `AUTOCAR_HOST` / `AUTOCAR_PORT` | Endereço e porta do backend (padrão `127.0.0.1:8765`). |
| `AUTOCAR_DATA_DIR` | Pasta onde ficam o banco e os arquivos anexados. |
| `AUTOCAR_DB` | Caminho do arquivo SQLite (alternativa ao `AUTOCAR_DATA_DIR`). |
| `AUTOCAR_ALLOWED_ORIGINS` | Lista de origens permitidas (CORS), sem curingas. |

> **Segurança:** nunca coloque senhas reais no Git. Não use a senha de demonstração em produção e troque a senha do administrador depois do primeiro login. Use `deploy/autocar.env.example` como modelo e mantenha o arquivo real fora do repositório.

## Testes e verificação

```bash
npm run check          # valida o backend e o JavaScript e roda os testes
npm test               # apenas os testes Python
```

O workflow de CI (`.github/workflows/ci.yml`) roda essas verificações a cada push na branch `main` e gera os artefatos para Ubuntu e Windows.

## Gerando os instaladores

### Linux (Ubuntu)

```bash
python3 -m pip install pyinstaller
npm run build:backend          # compila o backend nativo
npm run package:linux          # gera .deb e AppImage em release/
npm run package:server:linux   # gera o pacote do servidor (.deb com systemd)
```

### Windows

Os binários Windows precisam ser gerados em uma máquina Windows, porque o PyInstaller produz executáveis nativos de cada sistema operacional. No PowerShell, na raiz do projeto:

```powershell
npm ci
python -m pip install pyinstaller
.\scripts\package-windows-release.ps1 -Architecture x64
```

Isso gera o instalador NSIS, o cliente portátil e o kit do servidor Windows. Também é possível usar o workflow **Build Windows packages** na aba *Actions* do GitHub.

> **Aviso do Windows ao instalar:** os instaladores **não são assinados digitalmente** (`signExecutable: false`). O Windows SmartScreen pode bloquear ou avisar sobre "editor desconhecido". Em uma máquina em que você confia no instalador, clique em **Mais informações > Executar assim mesmo**. Para eliminar o aviso, é preciso assinar o executável com um certificado de assinatura de código.

Mais detalhes em [`DESKTOP-README.md`](DESKTOP-README.md) e [`DISTRIBUICAO.md`](DISTRIBUICAO.md).

## Implantação em servidor (VPS ou LAN)

Para vários usuários acessarem uma base central, o backend roda em um servidor Linux atrás do Nginx com HTTPS, e os clientes usam a interface web pelo navegador. A porta `8765` deve ficar restrita a `127.0.0.1` e nunca ser exposta diretamente na Internet. O passo a passo, os modelos de configuração e a rotina de backup estão em:

- [`DEPLOY.md`](DEPLOY.md): implantação em VPS com HTTPS;
- [`MANUAL-SERVIDOR-UBUNTU-LAN-VPS.md`](MANUAL-SERVIDOR-UBUNTU-LAN-VPS.md): servidor Ubuntu em LAN ou VPS;
- `deploy/`: modelos de systemd, Nginx, variáveis de ambiente e backup SQLite.

## Documentação

| Documento | Conteúdo |
| --- | --- |
| [`MANUAL-INSTALACAO.md`](MANUAL-INSTALACAO.md) | Instalação do servidor e do cliente (Linux e Windows), backup e atualização. |
| [`MANUAL-USO.md`](MANUAL-USO.md) | Uso do sistema: cadastros, OS, estoque, vendas, financeiro e rotina diária. |
| [`backend/README.md`](backend/README.md) | API do backend, endpoints, migrações e builds nativos. |
| [`DESKTOP-README.md`](DESKTOP-README.md) | Empacotamento do aplicativo desktop. |
| [`TODO.md`](TODO.md), [`PLANO-EXECUCAO-MELHORIAS.md`](PLANO-EXECUCAO-MELHORIAS.md), [`ANALISE-EVOLUCAO.md`](ANALISE-EVOLUCAO.md) | Roadmap e histórico de evolução. |

## Backup

Faça backup do banco SQLite diariamente e guarde cópias **fora do servidor**. O script `deploy/backup-sqlite.sh` faz um backup consistente com retenção local de 14 dias. Teste a restauração em uma máquina separada antes de depender dele.

## Licença

Projeto proprietário (`UNLICENSED`). Todos os direitos reservados.
