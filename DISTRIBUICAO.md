# Distribuição AutoCar

## Artefatos Linux

O build Linux gera dois pacotes separados:

- `autocar-server-<versão>-<arquitetura>.deb`: backend/servidor systemd.
- `autocar-sistema-integrado-<versão>-<arquitetura>.deb`: cliente Electron.

O cliente também pode gerar AppImage quando o Electron Builder estiver disponível.

## Artefatos Windows

O build Windows deve ser executado em runner ou máquina Windows nativa:

```powershell
npm ci
python -m pip install pyinstaller
.\scripts\package-windows-release.ps1 -Architecture x64
```

Ele gera instalador NSIS, cliente portátil e kit do servidor Windows. O workflow `.github/workflows/windows-release.yml` faz o mesmo em GitHub Actions.

## Validação mínima

Para qualquer release:

```bash
npm run check
sha256sum release/*
dpkg-deb --info release/*.deb
```

No Windows, validar o instalador em uma máquina limpa, executar o smoke test do backend e confirmar login, criação do banco e persistência de um snapshot.

## Limitações deste ambiente

O ambiente Linux atual gera artefatos Linux. Ele não contém Wine, NSIS nativo nem um Python Windows para produzir um executável Windows confiável. Por isso, os binários Windows devem ser produzidos pelo script PowerShell em Windows ou pelo workflow nativo de CI, nunca renomeando um executável Linux.
