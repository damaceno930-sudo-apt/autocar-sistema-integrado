# AutoCar Sistema Integrado — Manual de instalação

Versão do pacote: 0.1.1

Este manual cobre a instalação do **servidor AutoCar** e do **cliente Electron** para uma oficina mecânica. O servidor mantém o SQLite e a API; o cliente fornece a interface operacional.

## 1. Pacotes disponíveis

- `autocar-server-VERSAO-ARQUITETURA.deb`: servidor Linux com backend nativo, unidade systemd e diretórios de dados.
- `autocar-sistema-integrado-VERSAO-ARQUITETURA.deb`: cliente Electron Linux.
- `AutoCar Sistema Integrado-VERSAO-win-x64-setup.exe`: instalador cliente Windows, gerado em máquina Windows.
- `AutoCar Sistema Integrado-VERSAO-win-x64-portable.exe`: cliente portátil Windows.
- `AutoCar-Server-Windows-x64`: kit do servidor Windows com backend nativo e instruções.

Os pacotes Windows precisam ser gerados em Windows porque o PyInstaller produz executáveis nativos por sistema operacional e arquitetura.

## 2. Instalação rápida no Linux com servidor e cliente na mesma máquina

```bash
sudo apt update
sudo apt install ./autocar-server-0.1.1-amd64.deb
sudo nano /etc/autocar/autocar.env
sudo chmod 640 /etc/autocar/autocar.env
sudo systemctl enable --now autocar-server.service
curl http://127.0.0.1:8765/api/health
sudo apt install ./autocar-sistema-integrado-0.1.1-amd64.deb
```

No arquivo `/etc/autocar/autocar.env`, defina pelo menos:

```ini
AUTOCAR_ENV=production
AUTOCAR_ADMIN_LOGIN=admin@oficina.local
AUTOCAR_ADMIN_PASSWORD=troque-por-uma-senha-exclusiva-com-12-ou-mais-caracteres
AUTOCAR_ALLOWED_ORIGINS=null
```

Nunca coloque senhas reais no Git ou em arquivos enviados sem proteção.

## 3. Servidor Linux separado

O servidor deve usar um usuário de sistema sem privilégios. O pacote cria o usuário `autocar`, o diretório `/var/lib/autocar` e o diretório `/var/backups/autocar`.

Verificações principais:

```bash
systemctl status autocar-server.service
journalctl -u autocar-server.service -n 100 --no-pager
curl http://127.0.0.1:8765/api/health
```

A porta 8765 deve ficar restrita a `127.0.0.1`. Para acesso remoto, publique a interface por Nginx/HTTPS e encaminhe `/api/` para o backend. Não exponha o SQLite nem a porta 8765 diretamente na Internet.

## 4. Backup Linux

Configure uma rotina diária usando:

```bash
sudo install -m 0750 deploy/backup-sqlite.sh /usr/local/sbin/autocar-backup
sudo AUTOCAR_DB=/var/lib/autocar/autocar.db AUTOCAR_BACKUP_DIR=/var/backups/autocar /usr/local/sbin/autocar-backup
```

Mantenha cópias fora do servidor e teste restaurações em uma máquina separada.

## 5. Cliente Linux

O cliente `.deb` inicia o backend local automaticamente e armazena os dados do usuário no diretório de dados do Electron. Para instalar:

```bash
sudo apt install ./autocar-sistema-integrado-0.1.1-amd64.deb
```

O cliente Linux é recomendado para operação offline local. Se a oficina usar servidor central, utilize a interface web HTTPS conforme `DEPLOY.md`; não carregue a aplicação remota dentro do Electron local.

## 6. Cliente Windows

No Windows x64:

1. Execute `AutoCar Sistema Integrado-0.1.1-win-x64-setup.exe`.
2. Escolha o diretório de instalação.
3. Abra o atalho do menu Iniciar ou da área de trabalho.
4. O backend local será iniciado pelo cliente.
5. Faça login com a conta administrativa configurada no primeiro uso.

O pacote portátil exige que todos os arquivos da pasta permaneçam juntos. Não execute apenas o `.exe` removendo os arquivos vizinhos.

## 7. Servidor Windows

O servidor Windows é entregue como kit porque a forma de execução como serviço varia entre as empresas. O kit contém `autocar-backend.exe`, o exemplo de ambiente e os manuais.

Configure variáveis de ambiente do serviço:

```text
AUTOCAR_ENV=production
AUTOCAR_HOST=127.0.0.1
AUTOCAR_PORT=8765
AUTOCAR_DATA_DIR=C:\ProgramData\AutoCar\data
AUTOCAR_ADMIN_LOGIN=admin@oficina.local
AUTOCAR_ADMIN_PASSWORD=senha-exclusiva
```

Crie `C:\ProgramData\AutoCar\data` com permissões restritas e execute o backend com o Agendador de Tarefas ou um gerenciador de serviços aprovado pela empresa. Depois valide:

```powershell
Invoke-RestMethod http://127.0.0.1:8765/api/health
```

Não use `admin123` em produção. Use uma senha exclusiva e altere-a depois do primeiro login.

## 8. Atualização

Antes de atualizar:

1. Faça backup SQLite.
2. Pare o serviço ou feche o cliente.
3. Instale o novo pacote.
4. Inicie o serviço.
5. Valide `/api/health` e faça login.
6. Confirme clientes, OS, estoque e financeiro.

Nunca substitua manualmente o banco sem manter uma cópia anterior.

## 9. Desinstalação

A remoção do pacote não deve apagar automaticamente `/var/lib/autocar` ou os backups. Preserve esses diretórios até confirmar que a retenção e a restauração foram concluídas.
