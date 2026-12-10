# Manual do servidor AutoCar no Ubuntu

Este manual descreve a instalação do servidor AutoCar em Ubuntu, o acesso por navegador na LAN ou na VPS e as rotinas de manutenção. O servidor mantém o banco SQLite em `/var/lib/autocar`. Os computadores Windows acessam pelo navegador e não precisam instalar o cliente Electron.

## Arquitetura

```text
Navegador Windows -> Nginx/HTTPS -> 127.0.0.1:8765 -> AutoCar -> SQLite
```

O backend deve permanecer ligado em `127.0.0.1`. Não exponha a porta `8765` diretamente na Internet. O Nginx serve os arquivos web e encaminha `/api/` para o backend.

O pacote `autocar-server` amd64 gerado nesta etapa usa `/usr/bin/python3` e inclui o código Python do backend. O Ubuntu precisa ter o pacote `python3` instalado.

## 1. Instalação do servidor

Copie o pacote para o Ubuntu e instale:

```bash
sudo apt update
sudo apt install -y python3 systemd nginx sqlite3
sudo apt install ./autocar-server-0.1.1-amd64.deb
```

Confira os arquivos instalados:

```bash
dpkg -L autocar-server
systemctl status autocar-server.service --no-pager
```

## 2. Configuração inicial

Edite o arquivo de ambiente:

```bash
sudo nano /etc/autocar/autocar.env
```

Use uma configuração semelhante:

```ini
AUTOCAR_ENV=production
AUTOCAR_ADMIN_LOGIN=admin@oficina.local
AUTOCAR_ADMIN_PASSWORD=troque-por-uma-senha-exclusiva-com-12-ou-mais-caracteres
AUTOCAR_ALLOWED_ORIGINS=http://192.168.1.50
```

Substitua `192.168.1.50` pelo IP do Ubuntu. Em uma VPS, use a origem HTTPS do domínio:

```ini
AUTOCAR_ALLOWED_ORIGINS=https://autocar.seudominio.com
```

Proteja o arquivo:

```bash
sudo chown root:autocar /etc/autocar/autocar.env
sudo chmod 640 /etc/autocar/autocar.env
```

Inicie o serviço:

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now autocar-server.service
```

Teste localmente:

```bash
curl http://127.0.0.1:8765/api/health
```

O banco será criado em:

```text
/var/lib/autocar/autocar.db
```

A senha definida em `AUTOCAR_ADMIN_PASSWORD` é usada somente na criação de um banco novo. Alterar esse arquivo depois não troca a senha de um banco existente.

## 3. Publicar a interface web

Crie a pasta pública e copie os arquivos do frontend:

```bash
sudo mkdir -p /var/www/autocar
sudo cp index.html styles.css app.js manus-routes.json /var/www/autocar/
sudo cp -r public /var/www/autocar/
sudo chown -R root:root /var/www/autocar
```

Crie uma configuração LAN por IP:

```bash
sudo nano /etc/nginx/sites-available/autocar
```

Conteúdo mínimo para teste na LAN:

```nginx
server {
    listen 80;
    server_name _;
    root /var/www/autocar;
    index index.html;
    client_max_body_size 64m;

    location /api/ {
        proxy_pass http://127.0.0.1:8765;
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_read_timeout 120s;
    }

    location / {
        try_files $uri $uri/ /index.html;
    }
}
```

Ative o site:

```bash
sudo ln -sf /etc/nginx/sites-available/autocar /etc/nginx/sites-enabled/autocar
sudo rm -f /etc/nginx/sites-enabled/default
sudo nginx -t
sudo systemctl reload nginx
```

Descubra o IP do Ubuntu:

```bash
hostname -I
```

No Windows, abra:

```text
http://IP-DO-UBUNTU/
```

HTTP serve apenas para teste em uma LAN confiável. Para uso real, utilize HTTPS.

## 4. HTTPS na VPS ou na LAN

Na VPS, aponte o DNS para o IP do servidor e instale o certificado:

```bash
sudo apt install -y certbot python3-certbot-nginx
sudo certbot --nginx -d autocar.seudominio.com
```

Depois altere a origem:

```bash
sudo sed -i 's#^AUTOCAR_ALLOWED_ORIGINS=.*#AUTOCAR_ALLOWED_ORIGINS=https://autocar.seudominio.com#' /etc/autocar/autocar.env
sudo systemctl restart autocar-server.service
```

Na LAN, use um certificado interno confiável ou uma autoridade certificadora da empresa. O acesso deve ser:

```text
https://autocar.seudominio.local/
```

## 5. Status, iniciar, parar e reiniciar

```bash
sudo systemctl status autocar-server.service --no-pager
sudo systemctl start autocar-server.service
sudo systemctl stop autocar-server.service
sudo systemctl restart autocar-server.service
sudo systemctl enable autocar-server.service
sudo systemctl disable autocar-server.service
```

Verifique processos e portas:

```bash
sudo systemctl is-active autocar-server.service
sudo ss -ltnp | grep -E ':8765|:80|:443'
curl http://127.0.0.1:8765/api/health
```

## 6. Logs e diagnóstico

```bash
sudo journalctl -u autocar-server.service -n 100 --no-pager
sudo journalctl -u autocar-server.service -f
sudo nginx -t
sudo tail -n 100 /var/log/nginx/error.log
```

Se o serviço não iniciar, confira:

```bash
sudo systemctl cat autocar-server.service
sudo ls -la /var/lib/autocar
sudo ls -la /etc/autocar/autocar.env
sudo python3 -m py_compile /opt/autocar-server/backend/server.py
```

## 7. Trocar a porta do backend

O serviço instalado usa a porta `8765`. Para mudar para `8879`, crie um override do systemd:

```bash
sudo mkdir -p /etc/systemd/system/autocar-server.service.d
sudo tee /etc/systemd/system/autocar-server.service.d/port.conf >/dev/null <<'EOF'
[Service]
Environment=AUTOCAR_PORT=8879
EOF
```

Altere também o Nginx:

```bash
sudo sed -i 's/127.0.0.1:8765/127.0.0.1:8879/g' /etc/nginx/sites-available/autocar
sudo nginx -t
sudo systemctl daemon-reload
sudo systemctl restart autocar-server.service
sudo systemctl reload nginx
```

Teste:

```bash
curl http://127.0.0.1:8879/api/health
```

Não abra a nova porta no firewall. Ela deve continuar acessível apenas pelo Nginx local.

## 8. Backup manual e automático

Faça um backup consistente antes de qualquer atualização:

```bash
sudo install -d -o autocar -g autocar -m 0700 /var/backups/autocar
sudo sqlite3 /var/lib/autocar/autocar.db ".backup '/var/backups/autocar/autocar-$(date +%Y%m%d-%H%M%S).db'"
sudo cp /var/lib/autocar/autocar.db "/var/backups/autocar/autocar-$(date +%Y%m%d-%H%M%S)-raw.db"
```

Use o script do projeto para retenção:

```bash
sudo AUTOCAR_DB=/var/lib/autocar/autocar.db \
  AUTOCAR_BACKUP_DIR=/var/backups/autocar \
  /usr/lib/autocar/backup-sqlite.sh
```

Configure um timer simples:

```bash
sudo tee /etc/cron.d/autocar-backup >/dev/null <<'EOF'
30 2 * * * root AUTOCAR_DB=/var/lib/autocar/autocar.db AUTOCAR_BACKUP_DIR=/var/backups/autocar /usr/lib/autocar/backup-sqlite.sh >>/var/log/autocar-backup.log 2>&1
EOF
sudo chmod 644 /etc/cron.d/autocar-backup
```

Mantenha uma cópia fora do Ubuntu. Um backup armazenado no mesmo disco não protege contra defeito do disco, roubo ou ransomware.

## 9. Restaurar um backup

Pare o serviço e preserve o banco atual:

```bash
sudo systemctl stop autocar-server.service
sudo cp /var/lib/autocar/autocar.db "/var/backups/autocar/autocar-antes-da-restauracao-$(date +%Y%m%d-%H%M%S).db"
```

Restaure para um arquivo temporário e substitua somente depois da validação:

```bash
sudo sqlite3 /tmp/autocar-restore.db "PRAGMA integrity_check;"
sudo sqlite3 /tmp/autocar-restore.db < /dev/null
sudo install -o autocar -g autocar -m 0600 /tmp/autocar-restore.db /var/lib/autocar/autocar.db
sudo systemctl start autocar-server.service
curl http://127.0.0.1:8765/api/health
```

Se o arquivo for uma cópia direta do banco:

```bash
sudo sqlite3 /var/lib/autocar/autocar.db 'PRAGMA integrity_check;'
```

Nunca restaure por cima do banco sem manter uma cópia do arquivo atual.

## 10. Troca de senha do administrador

Com acesso administrativo, altere a senha pela tela de usuários ou pelo fluxo de alteração de senha. A senha deve ter pelo menos oito caracteres; em produção, use uma senha longa e exclusiva.

Para redefinir a senha de outro usuário, entre com um administrador e use a edição do usuário. O sistema invalida as sessões antigas e exige troca da senha no próximo login.

Se a senha do único administrador for perdida, não apague o banco e não recrie o serviço. Preserve primeiro o arquivo:

```bash
sudo systemctl stop autocar-server.service
sudo cp /var/lib/autocar/autocar.db "/var/backups/autocar/autocar-antes-da-recuperacao-$(date +%Y%m%d-%H%M%S).db"
```

A recuperação emergencial deve ser feita por um administrador técnico usando uma cópia do banco e o mesmo `password_hash` PBKDF2-HMAC-SHA256 do backend. Depois valide o login em uma instância separada e só então substitua o banco de produção. Não altere `AUTOCAR_ADMIN_PASSWORD` esperando que ele mude uma conta existente.

## 11. Atualizar o sistema

Faça backup e pare o serviço:

```bash
sudo /usr/lib/autocar/backup-sqlite.sh
sudo systemctl stop autocar-server.service
```

Instale o novo pacote:

```bash
sudo apt install ./autocar-server-NOVA-VERSAO-amd64.deb
```

Atualize os arquivos web:

```bash
sudo cp index.html styles.css app.js manus-routes.json /var/www/autocar/
sudo rm -rf /var/www/autocar/public
sudo cp -r public /var/www/autocar/
```

Inicie e valide:

```bash
sudo systemctl daemon-reload
sudo systemctl start autocar-server.service
sudo systemctl status autocar-server.service --no-pager
curl http://127.0.0.1:8765/api/health
```

No navegador, confirme login, clientes, veículos, OS, estoque e financeiro. Só remova o backup depois de confirmar a operação.

## 12. Firewall

Na VPS, permita somente SSH, HTTP e HTTPS:

```bash
sudo apt install -y ufw
sudo ufw allow OpenSSH
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw deny 8765/tcp
sudo ufw enable
sudo ufw status verbose
```

Na LAN sem HTTPS, limite a porta 80 à rede interna. Em produção, prefira HTTPS mesmo dentro da LAN.

## 13. Desinstalação sem apagar dados

Pare e remova o pacote sem apagar o banco:

```bash
sudo systemctl disable --now autocar-server.service
sudo apt remove autocar-server
```

Preserve estes diretórios:

```text
/var/lib/autocar
/var/backups/autocar
/etc/autocar
```

Não use `apt purge` nem `rm -rf /var/lib/autocar` antes de confirmar os backups.

## 14. Checklist de funcionamento

```bash
systemctl is-active autocar-server.service
curl http://127.0.0.1:8765/api/health
sudo nginx -t
curl -I http://127.0.0.1/
ss -ltnp | grep -E ':80|:443|:8765'
```

No Windows, abra o endereço publicado pelo Nginx, por exemplo:

```text
http://192.168.1.50/
```

Em VPS, use:

```text
https://autocar.seudominio.com/
```

O navegador Windows acessa a aplicação central. O SQLite permanece somente no Ubuntu.
