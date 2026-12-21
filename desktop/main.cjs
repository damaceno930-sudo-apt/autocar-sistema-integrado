const { app, BrowserWindow, Menu } = require('electron');
const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');
const isDevelopment = !app.isPackaged;
const projectRoot = path.join(__dirname, '..');
let backendProcess = null;
let backendLogStream = null;

function startBackend() {
  const packagedRoot = app.isPackaged ? path.join(process.resourcesPath, 'app.asar.unpacked', 'backend') : null;
  const executableName = process.platform === 'win32' ? 'autocar-backend.exe' : 'autocar-backend';
  const binaryPath = packagedRoot && path.join(packagedRoot, 'bin', executableName);
  const sourcePath = isDevelopment
    ? path.join(projectRoot, 'backend', 'server.py')
    : path.join(packagedRoot, 'server.py');
  const pythonRoot = packagedRoot ? path.dirname(packagedRoot) : projectRoot;
  const configuredPython = process.env.AUTOCAR_PYTHON || (process.platform === 'win32' ? 'python' : 'python3');
  const command = binaryPath && fs.existsSync(binaryPath) ? binaryPath : configuredPython;
  const args = command === binaryPath ? [] : [sourcePath];
  const workingDirectory = packagedRoot || projectRoot;
  if (!fs.existsSync(workingDirectory)) {
    throw new Error(`Diretório de execução do backend não existe: ${workingDirectory}`);
  }
  if (!fs.existsSync(sourcePath) && command !== binaryPath) {
    throw new Error(`Arquivo do backend não encontrado: ${sourcePath}`);
  }
  const logPath = path.join(app.getPath('userData'), 'logs', 'backend.log');
  fs.mkdirSync(path.dirname(logPath), { recursive: true });
  backendLogStream = fs.createWriteStream(logPath, { flags: 'a' });
  backendLogStream.write(`\n[${new Date().toISOString()}] Iniciando backend: ${command} ${args.join(' ')}\n`);
  backendProcess = spawn(command, args, {
    cwd: workingDirectory,
    env: { ...process.env, PYTHONPATH: [pythonRoot, process.env.PYTHONPATH].filter(Boolean).join(path.delimiter), AUTOCAR_PORT: '8765', AUTOCAR_DATA_DIR: path.join(app.getPath('userData'), 'data') },
    stdio: ['ignore', 'pipe', 'pipe'],
    windowsHide: true
  });
  backendProcess.stdout.pipe(backendLogStream, { end: false });
  backendProcess.stderr.pipe(backendLogStream, { end: false });
  backendProcess.on('error', (error) => {
    const message = `Não foi possível iniciar o backend: ${error.message}`;
    console.error(message);
    backendLogStream?.write(`[${new Date().toISOString()}] ${message}\n`);
  });
  backendProcess.on('exit', (code, signal) => {
    const message = `Backend encerrado (código=${code ?? 'n/a'}, sinal=${signal ?? 'n/a'}).`;
    console.warn(message);
    backendLogStream?.write(`[${new Date().toISOString()}] ${message}\n`);
  });
}

function createWindow() {
  const window = new BrowserWindow({
    width: 1440,
    height: 920,
    minWidth: 1120,
    minHeight: 720,
    backgroundColor: '#071521',
    show: false,
    autoHideMenuBar: true,
    webPreferences: {
      contextIsolation: true,
      nodeIntegration: false,
      sandbox: true,
      devTools: isDevelopment
    }
  });

  window.once('ready-to-show', () => window.show());
  window.webContents.setWindowOpenHandler(({ url }) => {
    if (url.startsWith('file://')) return { action: 'allow' };
    return { action: 'deny' };
  });

  window.loadFile(path.join(__dirname, '..', 'index.html'));
}

app.whenReady().then(() => {
  Menu.setApplicationMenu(null);
  try {
    startBackend();
  } catch (error) {
    console.error('Falha na preparação do backend:', error.message);
  }
  createWindow();
  app.on('activate', () => {
    if (BrowserWindow.getAllWindows().length === 0) createWindow();
  });
});

app.on('window-all-closed', () => {
  if (process.platform !== 'darwin') app.quit();
});
app.on('before-quit', () => {
  if (backendProcess && !backendProcess.killed) backendProcess.kill();
  if (backendLogStream) backendLogStream.end();
});

app.on('web-contents-created', (_event, contents) => {
  contents.on('will-navigate', (event, url) => {
    if (!url.startsWith('file://')) event.preventDefault();
  });
});
