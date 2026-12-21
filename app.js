const icons = {
  dashboard: '<path d="M4 4h6v6H4zM14 4h6v6h-6zM4 14h6v6H4zM14 14h6v6h-6z"/>',
  clipboard: '<rect x="5" y="4" width="14" height="16" rx="2"/><path d="M9 4V3h6v1M8 9h8M8 13h6M8 17h3"/>',
  users: '<path d="M16 19v-1.2a3.8 3.8 0 0 0-3.8-3.8H7.8A3.8 3.8 0 0 0 4 17.8V19M10 10a3 3 0 1 0 0-6 3 3 0 0 0 0 6ZM16 5.2a3 3 0 0 1 0 5.6M17 14.2a3.8 3.8 0 0 1 3 3.6V19"/>',
  box: '<path d="m4 7 8-4 8 4-8 4-8-4Z"/><path d="M4 7v10l8 4 8-4V7M12 11v10M8 5l8 4"/>',
  wrench: '<path d="m14.7 6.3 3-3a5 5 0 0 0-6.4 6.4L4 17a2.1 2.1 0 1 0 3 3l7.3-7.3a5 5 0 0 0 6.4-6.4l-3 3-3.1-.9-.9-3.1Z"/>',
  calendar: '<rect x="3" y="4" width="18" height="17" rx="2"/><path d="M16 2v4M8 2v4M3 10h18M7 14h3M14 14h3M7 17h3"/>',
  scan: '<path d="M4 8V5a1 1 0 0 1 1-1h3M16 4h3a1 1 0 0 1 1 1v3M20 16v3a1 1 0 0 1-1 1h-3M8 20H5a1 1 0 0 1-1-1v-3"/><path d="M8 12h8M12 8v8"/>',
  wallet: '<path d="M4 6h15a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h13"/><path d="M16 13h5M16 13a2 2 0 1 0 0 4h5v-4"/>',
  car: '<path d="m5 16-1 3h2M19 16l1 3h-2M4 16h16l-1.1-5.1A2.4 2.4 0 0 0 16.6 9H7.4a2.4 2.4 0 0 0-2.3 1.9L4 16Z"/><path d="M7 9 8.5 5h7L17 9M7 16h.1M17 16h.1"/>',
  chart: '<path d="M4 19V5M4 19h17"/><path d="m7 15 3-4 3 2 5-7"/><path d="M17 6h3v3"/>',
  settings: '<path d="M12 15.2a3.2 3.2 0 1 0 0-6.4 3.2 3.2 0 0 0 0 6.4Z"/><path d="m19.4 15 .1.1a1.7 1.7 0 0 1-2.4 2.4l-.1-.1a1.7 1.7 0 0 0-2.9 1.2v.2a1.7 1.7 0 0 1-3.4 0v-.2a1.7 1.7 0 0 0-2.9-1.2l-.1.1a1.7 1.7 0 0 1-2.4-2.4l.1-.1a1.7 1.7 0 0 0-1.2-2.9H4a1.7 1.7 0 0 1 0-3.4h.2a1.7 1.7 0 0 0 1.2-2.9l-.1-.1a1.7 1.7 0 0 1 2.4-2.4l.1.1a1.7 1.7 0 0 0 2.9-1.2V2a1.7 1.7 0 0 1 3.4 0v.2a1.7 1.7 0 0 0 2.9 1.2l.1-.1a1.7 1.7 0 0 1 2.4 2.4l-.1.1a1.7 1.7 0 0 0 1.2 2.9h.2a1.7 1.7 0 0 1 0 3.4h-.2a1.7 1.7 0 0 0-1.2 2.9Z"/>',
  database: '<ellipse cx="12" cy="5" rx="8" ry="3"/><path d="M4 5v7c0 1.7 3.6 3 8 3s8-1.3 8-3V5M4 12v7c0 1.7 3.6 3 8 3s8-1.3 8-3v-7"/>',
  search: '<circle cx="10.8" cy="10.8" r="6.5"/><path d="m16 16 4 4"/>',
  bell: '<path d="M18 8a6 6 0 0 0-12 0c0 7-3 7-3 9h18c0-2-3-2-3-9M10 21h4"/>',
  plus: '<path d="M12 5v14M5 12h14"/>',
  arrow: '<path d="M5 12h14M13 6l6 6-6 6"/>',
  trend: '<path d="m4 16 5-5 3 3 7-8M15 6h4v4"/>',
  alert: '<path d="M10.3 4.2 2.8 17a2 2 0 0 0 1.7 3h15a2 2 0 0 0 1.7-3L13.7 4.2a2 2 0 0 0-3.4 0ZM12 9v4M12 17h.1"/>',
  check: '<path d="m5 12 4 4L19 6"/>',
  receipt: '<path d="M5 3h14v18l-3-2-4 2-4-2-3 2V3ZM8 8h8M8 12h8M8 16h4"/>',
  fuel: '<path d="M6 20V5a2 2 0 0 1 2-2h6a2 2 0 0 1 2 2v15M4 20h14M9 7h4M18 8l2 2v7a2 2 0 0 1-2 2"/>',
  menu: '<path d="M4 6h16M4 12h16M4 18h16"/>'
};

const state = {
  view: 'dashboard',
  authenticated: false,
  currentUser: null,
  search: '',
  status: 'all',
  inventoryCategory: 'all',
  inventoryStatus: 'all',
  inventoryMovements: [],
  inventoryMovementsLoaded: false,
  inventoryReport: null,
  inventoryReportOpen: false,
  physicalInventoryOpen: false,
  lastPhysicalCount: null,
  lastPhysicalCountId: localStorage.getItem('autocar-last-inventory-session-id') || '',
  lastSaleId: localStorage.getItem('autocar-last-sale-id') || '',
  saleClientId: 1,
  saleVehicleId: 101,
  saleMechanicId: 2,
  saleSellerId: 3,
  saleReceived: 0,
  salePaymentMethod: 'PIX',
  saleInstallments: 1,
  saleSearch: '',
  saleCart: [],
  ordersTab: 'orders',
  selectedOrderId: '',
  selectedOrder: null,
  selectedInspection: { checklists: [], diagnostics: [], attachments: [] },
  servicesTab: 'catalog',
  financeTab: 'cash',
  financeSummary: null,
  financeData: { transactions: [], receivables: [], payables: [], movements: [], commissions: [] },
  financeReport: null,
  passwordResetUserId: null,
  editingUserId: null,
  sessions: [],
  auditLogs: [],
  securityLoadedTab: '',
  securityLoading: false,
  operationsMetrics: null,
  settingsTab: 'company',
  company: { legalName: 'Auto Service Prime Serviços Automotivos Ltda.', tradeName: 'Auto Service Prime', document: '12.345.678/0001-90', phone: '(11) 3333-9090', email: 'contato@autoserviceprime.local', address: 'Av. das Oficinas, 500 • Vila Mariana • São Paulo/SP', city: 'São Paulo', state: 'SP', zip: '04100-000', taxRegime: 'Simples Nacional' },
  users: [
    { id: 1, name: 'Rafael Costa', login: 'admin@autocar.local', role: 'Administrador', admin: true, isMechanic: false, permissions: ['all'] },
    { id: 2, name: 'João Mendes', login: 'joao.mendes', role: 'Técnico', admin: false, isMechanic: true, permissions: ['dashboard', 'orders', 'customers', 'diagnostics'] },
    { id: 3, name: 'Camila Prado', login: 'camila.prado', role: 'Recepção', admin: false, permissions: ['dashboard', 'orders', 'customers', 'sales', 'schedule'] }
  ],
  orders: [
    { id: 'OS-0248', customer: 'Marcos Almeida', plate: 'RZD-4H81', vehicle: 'Toyota Corolla 2020', service: 'Revisão preventiva', technician: 'João Mendes', status: 'progress', statusLabel: 'Em serviço', delivery: 'Hoje, 16:30', total: 1280.5 },
    { id: 'OS-0247', customer: 'Camila Rocha', plate: 'GKA-9B62', vehicle: 'Honda HR-V 2022', service: 'Freios e suspensão', technician: 'Lucas Ferreira', status: 'waiting', statusLabel: 'Aguardando peça', delivery: 'Hoje, 18:00', total: 845.0 },
    { id: 'OS-0246', customer: 'André Carvalho', plate: 'QWE-3D17', vehicle: 'Jeep Renegade 2019', service: 'Diagnóstico eletrônico', technician: 'Bruno Santos', status: 'done', statusLabel: 'Pronto para entrega', delivery: 'Hoje, 14:00', total: 540.0 },
    { id: 'OS-0245', customer: 'Patrícia Nunes', plate: 'FTR-8C44', vehicle: 'Volkswagen T-Cross 2021', service: 'Troca de óleo e filtros', technician: 'João Mendes', status: 'late', statusLabel: 'Atrasado', delivery: 'Ontem, 17:30', total: 390.0 },
    { id: 'OS-0244', customer: 'Eduardo Lima', plate: 'MNO-1A09', vehicle: 'Chevrolet Onix 2023', service: 'Alinhamento e balanceamento', technician: 'Lucas Ferreira', status: 'progress', statusLabel: 'Em serviço', delivery: 'Amanhã, 10:00', total: 260.0 }
  ],
  clients: [
    { id: 1, name: 'Marcos Almeida', cpf: '248.913.760-12', email: 'marcos.almeida@email.com', phone: '(11) 99842-1200', birth: '18/04/1987', address: 'Rua das Flores, 120 • São Paulo/SP', vehicles: [{ id: 101, plate: 'RZD-4H81', brand: 'Toyota', model: 'Corolla XEi', year: '2020', color: 'Prata', vin: '9BRBD3HE5L4012345', mileage: 68420 }], visits: 8, last: 'Hoje' },
    { id: 2, name: 'Camila Rocha', cpf: '327.541.880-05', email: 'camila.rocha@email.com', phone: '(11) 99102-3771', birth: '02/09/1991', address: 'Av. Central, 845 • Santo André/SP', vehicles: [{ id: 102, plate: 'GKA-9B62', brand: 'Honda', model: 'HR-V EXL', year: '2022', color: 'Cinza', vin: '93HRV3F58NY501234', mileage: 39210 }], visits: 4, last: 'Hoje' },
    { id: 3, name: 'André Carvalho', cpf: '119.708.440-66', email: 'andre.carvalho@email.com', phone: '(11) 99810-4453', birth: '26/11/1979', address: 'Rua do Comércio, 60 • São Paulo/SP', vehicles: [{ id: 103, plate: 'QWE-3D17', brand: 'Jeep', model: 'Renegade Longitude', year: '2019', color: 'Preto', vin: '98861115XKT601234', mileage: 92100 }], visits: 11, last: 'Ontem' },
    { id: 4, name: 'Patrícia Nunes', cpf: '451.632.990-40', email: 'patricia.nunes@email.com', phone: '(11) 98831-2220', birth: '11/06/1994', address: 'Rua do Sol, 48 • São Bernardo/SP', vehicles: [{ id: 104, plate: 'FTR-8C44', brand: 'Volkswagen', model: 'T-Cross Comfortline', year: '2021', color: 'Branco', vin: '9BWBH6BF7M401234', mileage: 55800 }], visits: 3, last: 'Ontem' }
  ],
  inventory: [
    { name: 'Óleo 5W30 sintético', code: 'LUB-5W30-1L', category: 'Lubrificantes', stock: 4, min: 10, max: 40, unit: 'un.', price: 42.9, cost: 28.5, location: 'Prateleira A1', supplier: 'LubriMax' },
    { name: 'Pastilha de freio dianteira', code: 'FR-DI-482', category: 'Freios', stock: 2, min: 6, max: 20, unit: 'jogo', price: 189.9, cost: 125.0, location: 'Gaveta B3', supplier: 'AutoParts Brasil' },
    { name: 'Filtro de óleo Tecfil', code: 'FO-153', category: 'Filtros', stock: 18, min: 8, max: 35, unit: 'pc', price: 28.5, cost: 16.9, location: 'Prateleira A2', supplier: 'Tecfil' },
    { name: 'Fluido de freio DOT 4', code: 'FL-DOT4-500', category: 'Fluidos', stock: 7, min: 5, max: 20, unit: 'ml', price: 31.9, cost: 18.2, location: 'Armário C1', supplier: 'Bosch' },
    { name: 'Mangueira cristal 8 mm', code: 'MAN-08-CR', category: 'Materiais', stock: 42, min: 15, max: 100, unit: 'm', price: 12.5, cost: 7.1, location: 'Rolo D1', supplier: 'HidroFlex' },
    { name: 'Abraçadeira metálica 12 mm', code: 'ABR-12-M', category: 'Materiais', stock: 3, min: 10, max: 60, unit: 'cx', price: 48.0, cost: 31.0, location: 'Gaveta D2', supplier: 'FixParts' }
  ],
  units: ['un.', 'pc', 'jogo', 'par', 'kit', 'cx', 'm', 'cm', 'mm', 'ml', 'l', 'g', 'kg', 'rolo']
  ,suppliers: [{ id: 1, name: 'AutoParts Brasil', document: '45.210.908/0001-20', phone: '(11) 3322-1190', category: 'Peças' }, { id: 2, name: 'LubriMax Distribuidora', document: '09.481.220/0001-44', phone: '(11) 4012-8830', category: 'Lubrificantes' }],
  sales: [],
  financeEntries: []
};

const API_BASE = (() => {
  if (window.location.protocol === 'file:') return 'http://127.0.0.1:8765/api';
  if (['localhost', '127.0.0.1'].includes(window.location.hostname) && ['3000', ''].includes(window.location.port)) return 'http://127.0.0.1:8765/api';
  return `${window.location.origin}/api`;
})();
if (window.location.protocol !== 'file:' && !['localhost', '127.0.0.1'].includes(window.location.hostname)) {
  document.querySelector('.auth-demo')?.remove();
  const footnote = document.querySelector('.auth-footnote');
  if (footnote) footnote.textContent = 'Acesso seguro • Dados centralizados • Conexão HTTPS';
}
let apiToken = '';
let backendOnline = false;
let stateHydrated = false;
let persistTimer = null;

async function apiRequest(path, options = {}) {
  const headers = { ...(options.headers || {}) };
  if (apiToken) headers['X-AutoCar-Token'] = apiToken;
  if (options.body && typeof options.body !== 'string' && !(options.body instanceof Blob)) {
    headers['Content-Type'] = 'application/json';
    options.body = JSON.stringify(options.body);
  }
  const response = await fetch(`${API_BASE}${path}`, { ...options, headers });
  const contentType = response.headers.get('content-type') || '';
  const data = contentType.includes('json') ? await response.json() : await response.blob();
  if (!response.ok) throw new Error(data?.message || data?.error || `API ${response.status}`);
  return data;
}

function hydrateState(serverState) {
  const preserved = { view: state.view, search: state.search, status: state.status, inventoryCategory: state.inventoryCategory, inventoryStatus: state.inventoryStatus, inventoryMovements: state.inventoryMovements, inventoryMovementsLoaded: state.inventoryMovementsLoaded, inventoryReport: state.inventoryReport, inventoryReportOpen: state.inventoryReportOpen, physicalInventoryOpen: state.physicalInventoryOpen, saleCart: state.saleCart, saleSearch: state.saleSearch, saleReceived: state.saleReceived, salePaymentMethod: state.salePaymentMethod, saleInstallments: state.saleInstallments, servicesTab: state.servicesTab, financeTab: state.financeTab, settingsTab: state.settingsTab, financeSummary: state.financeSummary, financeData: state.financeData, financeReport: state.financeReport, operationsMetrics: state.operationsMetrics, ordersTab: state.ordersTab, selectedOrderId: state.selectedOrderId, selectedOrder: state.selectedOrder, selectedInspection: state.selectedInspection };
  ['company', 'clients', 'orders', 'inventory', 'services', 'units', 'suppliers', 'users'].forEach((key) => {
    if (serverState[key] !== undefined) state[key] = serverState[key];
  });
  if (Array.isArray(serverState.services)) {
    serviceCatalog.splice(0, serviceCatalog.length, ...serverState.services);
  }
  Object.assign(state, preserved);
  if (state.clients[0]) { state.saleClientId = state.saleClientId || state.clients[0].id; state.saleVehicleId = state.saleVehicleId || state.clients[0].vehicles?.[0]?.id || null; }
  stateHydrated = true;
}

async function loadFinanceData() {
  if (!backendOnline || !apiToken) return;
  try {
    const result = await apiRequest('/finance/summary');
    state.financeSummary = result.summary;
    state.financeData = { transactions: result.transactions || [], receivables: result.receivables || [], payables: result.payables || [], movements: result.movements || [], commissions: result.commissions || [] };
    if (state.view === 'finance') { document.getElementById('view').innerHTML = renderFinance(); renderIcons(); }
  } catch (error) { showToast(`Financeiro indisponível: ${error.message}`, 'error'); }
}

async function loadOperationsMetrics() {
  if (!backendOnline || !apiToken) return;
  try {
    const result = await apiRequest('/metrics');
    state.operationsMetrics = result.metrics || null;
    if (state.view === 'reports') { document.getElementById('view').innerHTML = renderReports(); renderIcons(); }
  } catch (error) { showToast(`Indicadores indisponíveis: ${error.message}`, 'error'); }
}

async function loadFinanceReport(startDate, endDate) {
  if (!backendOnline || !apiToken) return;
  const params = new URLSearchParams(); if (startDate) params.set('startDate', startDate); if (endDate) params.set('endDate', endDate);
  try { state.financeReport = await apiRequest(`/finance/report?${params.toString()}`); if (state.view === 'finance') { document.getElementById('view').innerHTML = renderFinance(); renderIcons(); } } catch (error) { showToast(`Relatório indisponível: ${error.message}`, 'error'); }
}

async function loadInventoryMovements() {
  if (!backendOnline || !apiToken) return;
  try { const result = await apiRequest('/inventory/movements?limit=100'); state.inventoryMovements = result.items || []; state.inventoryMovementsLoaded = true; if (state.view === 'inventory') { document.getElementById('view').innerHTML = renderInventory(); renderIcons(); } } catch (error) { showToast(`Histórico de estoque indisponível: ${error.message}`, 'error'); }
}

async function loadInventoryReport(startDate, endDate) {
  if (!backendOnline || !apiToken) return;
  const params = new URLSearchParams(); if (startDate) params.set('startDate', startDate); if (endDate) params.set('endDate', endDate);
  try { state.inventoryReport = await apiRequest(`/inventory/report?${params.toString()}`); if (state.view === 'inventory') { document.getElementById('view').innerHTML = renderInventory(); renderIcons(); } } catch (error) { showToast(`Relatório de estoque indisponível: ${error.message}`, 'error'); }
}

async function financeRequest(path, options = {}) {
  if (!backendOnline) throw new Error('O backend local precisa estar conectado.');
  const result = await apiRequest(path, options);
  await loadFinanceData();
  return result;
}

const orderStatusLabels = { draft: 'Rascunho', waiting_approval: 'Aguardando aprovação', approved: 'Aprovada', scheduled: 'Agendada', received: 'Veículo recebido', diagnosis: 'Em diagnóstico', in_progress: 'Em execução', waiting_parts: 'Aguardando peças', waiting_customer: 'Aguardando cliente', quality_check: 'Em revisão', ready: 'Pronta para entrega', delivered: 'Entregue', cancelled: 'Cancelada' };
const nextOrderStatuses = { draft: ['waiting_approval', 'cancelled'], waiting_approval: ['approved', 'cancelled'], approved: ['received', 'scheduled', 'cancelled'], scheduled: ['received', 'cancelled'], received: ['diagnosis', 'cancelled'], diagnosis: ['in_progress', 'waiting_parts', 'cancelled'], in_progress: ['waiting_parts', 'waiting_customer', 'quality_check', 'cancelled'], waiting_parts: ['in_progress', 'cancelled'], waiting_customer: ['in_progress', 'cancelled'], quality_check: ['in_progress', 'ready', 'cancelled'], ready: ['delivered', 'cancelled'] };
const intakeChecklist = [{ code: 'body', label: 'Avarias externas e pintura' }, { code: 'glass', label: 'Vidros, faróis e retrovisores' }, { code: 'tires', label: 'Pneus e rodas' }, { code: 'fuel', label: 'Nível de combustível' }, { code: 'belongings', label: 'Pertences no veículo' }];
const deliveryChecklist = [{ code: 'tools', label: 'Ferramentas e acessórios devolvidos' }, { code: 'cleanliness', label: 'Limpeza e acabamento conferidos' }, { code: 'warning_lights', label: 'Luzes de advertência conferidas' }, { code: 'test_drive', label: 'Teste final realizado' }];

async function openOrderDetail(orderId) {
  state.selectedOrderId = orderId; state.selectedOrder = null; state.selectedInspection = { checklists: [], diagnostics: [], attachments: [] }; state.view = 'orders'; renderView();
  if (backendOnline) {
    try { const [orderResult, inspectionResult] = await Promise.all([apiRequest(`/work-orders/${encodeURIComponent(orderId)}`), apiRequest(`/work-orders/${encodeURIComponent(orderId)}/inspection`)]); state.selectedOrder = orderResult.item; state.selectedInspection = inspectionResult.inspection || state.selectedInspection; renderView(); return; } catch (error) { console.info('OS persistida não encontrada; usando registro legado.', error.message); }
  }
  const legacy = state.orders.find((item) => item.id === orderId);
  state.selectedOrder = legacy ? { ...legacy, legacy: true } : { id: orderId, legacy: true, customer: 'Ordem não encontrada', service: 'Sem detalhes', total: 0 }; renderView();
}

async function transitionOrder(orderId, status) {
  if (!backendOnline) { showToast('A transição persistente exige o backend conectado.', 'error'); return; }
  const reason = status === 'cancelled' ? window.prompt('Informe o motivo do cancelamento:') : ''; if (status === 'cancelled' && !reason) return;
  try { const result = await apiRequest(`/work-orders/${encodeURIComponent(orderId)}/transition`, { method: 'POST', body: { to_status: status, reason } }); state.selectedOrder = result.item; renderView(); showToast(`OS atualizada para ${orderStatusLabels[status] || status}.`); } catch (error) { showToast(error.message, 'error'); }
}

async function reverseWorkOrder(orderId, reversalType) {
  if (!backendOnline) { showToast('A reversão exige o backend conectado.', 'error'); return; }
  const full = reversalType === 'full_cancellation';
  if (!window.confirm(full ? 'Cancelar a OS, estornar o pagamento e devolver as peças consumidas ao estoque?' : 'Estornar o pagamento recebido desta OS e devolver o valor ao caixa?')) return;
  const reason = window.prompt('Informe o motivo da reversão:');
  if (!reason) return;
  try {
    const result = await apiRequest(`/work-orders/${encodeURIComponent(orderId)}/reverse`, { method: 'POST', body: { type: reversalType, reason, payment_method: 'Estorno' } });
    state.selectedOrder = result.item.work_order;
    showToast(full ? `OS cancelada; ${result.item.stock_items_reversed || 0} item(ns) devolvido(s) ao estoque.` : `Pagamento estornado: ${money(result.item.reversed_amount || 0)}.`);
    renderView();
  } catch (error) { showToast(error.message, 'error'); }
}

async function reloadInspection() {
  if (!backendOnline || !state.selectedOrderId) return;
  const result = await apiRequest(`/work-orders/${encodeURIComponent(state.selectedOrderId)}/inspection`); state.selectedInspection = result.inspection || { checklists: [], diagnostics: [], attachments: [] }; renderView();
}

async function saveInspectionChecklist(form) {
  if (!backendOnline) throw new Error('Conecte o backend para salvar o checklist.');
  const data = new FormData(form); const codes = data.getAll('item_code'); const labels = data.getAll('item_label'); const results = data.getAll('result'); const notes = data.getAll('notes');
  await apiRequest(`/work-orders/${encodeURIComponent(state.selectedOrderId)}/checklist`, { method: 'POST', body: { checklist_type: data.get('checklist_type'), items: codes.map((code, index) => ({ item_code: code, item_label: labels[index], result: results[index], notes: notes[index] })) } }); await reloadInspection(); showToast('Checklist salvo com auditoria.');
}

async function saveInspectionDiagnosis(form) {
  if (!backendOnline) throw new Error('Conecte o backend para salvar o diagnóstico.');
  await apiRequest(`/work-orders/${encodeURIComponent(state.selectedOrderId)}/diagnosis`, { method: 'POST', body: Object.fromEntries(new FormData(form).entries()) }); form.reset(); await reloadInspection(); showToast('Diagnóstico técnico registrado.');
}

async function uploadOrderAttachment(form) {
  if (!backendOnline) throw new Error('Conecte o backend para anexar arquivos.');
  const file = form.querySelector('input[type="file"]').files?.[0]; if (!file) throw new Error('Selecione um arquivo.'); if (file.size > 10 * 1024 * 1024) throw new Error('O arquivo excede o limite de 10 MB.');
  const encoded = await new Promise((resolve, reject) => { const reader = new FileReader(); reader.onload = () => resolve(String(reader.result)); reader.onerror = reject; reader.readAsDataURL(file); });
  const data = new FormData(form); await apiRequest(`/work-orders/${encodeURIComponent(state.selectedOrderId)}/attachments`, { method: 'POST', body: { attachment_type: data.get('attachment_type'), original_name: file.name, mime_type: file.type, description: data.get('description'), content_base64: encoded } }); form.reset(); await reloadInspection(); showToast('Anexo salvo localmente e vinculado à OS.');
}

function queuePersist() {
  if (!backendOnline || !stateHydrated || !apiToken || state.currentUser?.mustChangePassword) return;
  clearTimeout(persistTimer);
  persistTimer = setTimeout(() => {
    apiRequest('/state', { method: 'PUT', body: snapshotData() }).catch((error) => {
      backendOnline = false;
      console.warn('Persistência SQLite indisponível:', error.message);
    });
  }, 250);
}

const titles = {
  dashboard: ['Visão geral', 'Dashboard'], orders: ['Operação', 'Ordens de serviço'], customers: ['Operação', 'Clientes e veículos'], sales: ['Operação', 'Vendas e nova OS'], inventory: ['Operação', 'Estoque e peças'], services: ['Operação', 'Serviços e preços'], schedule: ['Operação', 'Agendamentos'], diagnostics: ['Gestão', 'Diagnóstico'], finance: ['Gestão', 'Financeiro'], reports: ['Gestão', 'Relatórios'], settings: ['Sistema', 'Configurações'], backup: ['Sistema', 'Backup local']
};

const moduleCatalog = [
  { id: 'dashboard', label: 'Dashboard', icon: 'dashboard' }, { id: 'orders', label: 'Ordens de serviço', icon: 'clipboard' }, { id: 'customers', label: 'Clientes e veículos', icon: 'users' }, { id: 'sales', label: 'Vendas e nova OS', icon: 'receipt' }, { id: 'inventory', label: 'Estoque e peças', icon: 'box' }, { id: 'services', label: 'Serviços e preços', icon: 'wrench' }, { id: 'schedule', label: 'Agendamentos', icon: 'calendar' }, { id: 'diagnostics', label: 'Diagnóstico', icon: 'scan' }, { id: 'finance', label: 'Financeiro', icon: 'wallet' }, { id: 'reports', label: 'Relatórios', icon: 'chart' }, { id: 'settings', label: 'Configurações', icon: 'settings' }, { id: 'backup', label: 'Backup local', icon: 'database' }, { id: 'inventory_transfer', label: 'Transferir estoque', icon: 'arrow' }, { id: 'inventory_lots', label: 'Lotes e validade', icon: 'receipt' }, { id: 'material_requests', label: 'Requisições internas', icon: 'clipboard' }, { id: 'inventory_approve', label: 'Aprovar inventário', icon: 'check' }, { id: 'audit', label: 'Consultar auditoria', icon: 'clipboard' }
];

const serviceCatalog = [
  { id: 'svc-1', kind: 'service', name: 'Revisão preventiva', code: 'SRV-001', category: 'Serviço', price: 480 },
  { id: 'svc-2', kind: 'service', name: 'Troca de óleo e filtros', code: 'SRV-002', category: 'Serviço', price: 249 },
  { id: 'svc-3', kind: 'service', name: 'Freios e suspensão', code: 'SRV-003', category: 'Serviço', price: 320 },
  { id: 'svc-4', kind: 'service', name: 'Diagnóstico eletrônico', code: 'SRV-004', category: 'Serviço', price: 180 }
];

function icon(name, className = '') {
  return `<svg class="${className}" viewBox="0 0 24 24" aria-hidden="true">${icons[name] || icons.dashboard}</svg>`;
}
function money(value) { return value.toLocaleString('pt-BR', { style: 'currency', currency: 'BRL' }); }
function esc(value) { return String(value).replace(/[&<>"']/g, (char) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#039;' }[char])); }
function matches(item) { return JSON.stringify(item).toLowerCase().includes(state.search.trim().toLowerCase()); }
function statusPill(status, label) { return `<span class="status-pill ${status}">${esc(label)}</span>`; }
function pageHeader(eyebrow, title, subtitle, action = '') { return `<div class="page-heading"><div><span class="eyebrow">${eyebrow}</span><h1>${title}</h1><p class="subtitle">${subtitle}</p></div>${action ? `<div class="heading-actions">${action}</div>` : ''}</div>`; }
function buttonNewOrder() { return `<button class="button button-primary" data-action="new-order">${icon('plus')} Nova ordem</button>`; }
function panelHeader(title, subtitle = '', action = '') { return `<div class="panel-header"><div><h2>${title}</h2>${subtitle ? `<p>${subtitle}</p>` : ''}</div>${action}</div>`; }

function renderIcons() {
  document.querySelectorAll('[data-icon]').forEach((el) => {
    const name = el.dataset.icon;
    if (!el.querySelector('svg')) el.innerHTML = icon(name);
  });
}

function canAccess(view) { return Boolean(state.currentUser && (state.currentUser.admin || state.currentUser.permissions.includes(view))); }
function permissionLabel(id) { return moduleCatalog.find((module) => module.id === id)?.label || id; }
function initials(name) { return name.split(' ').map((part) => part[0]).slice(0, 2).join('').toUpperCase(); }
function updateSessionUI() {
  if (!state.currentUser) return;
  document.getElementById('session-user-name').textContent = state.currentUser.name;
  document.getElementById('session-user-role').textContent = state.currentUser.role;
  document.getElementById('session-avatar').textContent = initials(state.currentUser.name);
  document.querySelectorAll('.nav-item').forEach((item) => { item.style.display = canAccess(item.dataset.view) ? 'flex' : 'none'; });
}
function login(user) {
  state.currentUser = user;
  state.authenticated = true;
  document.getElementById('auth-screen').classList.add('is-hidden');
  document.getElementById('app-shell').classList.remove('is-hidden');
  document.getElementById('login-error').textContent = '';
  state.view = 'dashboard';
  updateSessionUI();
  renderView();
  showToast(`Olá, ${user.name.split(' ')[0]}. Acesso liberado.`);
  if (user.mustChangePassword) setTimeout(() => openPasswordModal(true), 120);
}
async function loginWithBackend(loginValue, password) {
  const result = await apiRequest('/auth/login', { method: 'POST', body: { login: loginValue, password } });
  apiToken = result.token;
  backendOnline = true;
  hydrateState(result.state);
  login(result.user);
}
function logout() {
  if (apiToken) apiRequest('/auth/logout', { method: 'POST' }).catch(() => {});
  apiToken = '';
  backendOnline = false;
  stateHydrated = false;
  state.authenticated = false;
  state.currentUser = null;
  document.getElementById('app-shell').classList.add('is-hidden');
  document.getElementById('auth-screen').classList.remove('is-hidden');
  document.getElementById('login-form').reset();
  document.querySelector('#login-form input[name="login"]').focus();
}

function renderDashboard() {
  const recent = state.orders.filter(matches).slice(0, 4);
  return `${pageHeader('Visão geral', 'Bom dia, Rafael.', 'Acompanhe a operação da Auto Service Prime em tempo real.', buttonNewOrder())}
    <section class="hero-panel"><div class="hero-copy"><span class="eyebrow">Operação da oficina</span><h2>Seu dia começa com tudo sob controle.</h2><p>Você tem <strong>4 veículos</strong> em atendimento e <strong>2 entregas</strong> programadas para hoje. O estoque está atualizado até agora.</p></div><div class="hero-metrics"><div class="hero-metric"><strong>08</strong><span>OS abertas</span><em>+12% este mês</em></div><div class="hero-metric"><strong>R$ 18,4k</strong><span>faturamento no mês</span><em>+8,6% este mês</em></div></div></section>
    <section class="kpi-grid"><article class="kpi-card"><div class="kpi-top"><span class="kpi-icon orange">${icon('clipboard')}</span><span class="kpi-change">+12,5%</span></div><strong class="kpi-value">08</strong><span class="kpi-label">Ordens em andamento</span></article><article class="kpi-card"><div class="kpi-top"><span class="kpi-icon cyan">${icon('car')}</span><span class="kpi-change">+3 hoje</span></div><strong class="kpi-value">24</strong><span class="kpi-label">Veículos no mês</span></article><article class="kpi-card"><div class="kpi-top"><span class="kpi-icon green">${icon('wallet')}</span><span class="kpi-change">+8,6%</span></div><strong class="kpi-value">R$ 18,4k</strong><span class="kpi-label">Receita acumulada</span></article><article class="kpi-card"><div class="kpi-top"><span class="kpi-icon amber">${icon('box')}</span><span class="kpi-change down">4 alertas</span></div><strong class="kpi-value">12</strong><span class="kpi-label">Itens em estoque crítico</span></article></section>
    <section class="dashboard-grid"><article class="panel">${panelHeader('Fluxo de serviços', 'Distribuição das ordens abertas hoje.', '<button class="text-link" data-view="orders">Ver detalhes →</button>')}<div class="progress-list"><div class="progress-line"><span>Em serviço</span><div class="progress-track"><div class="progress-fill" style="width:72%"></div></div><b>6</b></div><div class="progress-line"><span>Aguardando peça</span><div class="progress-track"><div class="progress-fill amber" style="width:34%"></div></div><b>2</b></div><div class="progress-line"><span>Diagnóstico</span><div class="progress-track"><div class="progress-fill cyan" style="width:48%"></div></div><b>3</b></div><div class="progress-line"><span>Pronto / entrega</span><div class="progress-track"><div class="progress-fill green" style="width:25%"></div></div><b>2</b></div></div></article><article class="panel">${panelHeader('Agenda de hoje', 'Próximos movimentos da oficina.', '<button class="text-link" data-view="schedule">Abrir agenda →</button>')}<div class="timeline"><div class="timeline-item"><span class="timeline-time">09:30</span><i class="timeline-marker"></i><div class="timeline-copy"><strong>Entrada • QWE-3D17</strong><span>Jeep Renegade • André Carvalho</span></div></div><div class="timeline-item"><span class="timeline-time">11:00</span><i class="timeline-marker"></i><div class="timeline-copy"><strong>Diagnóstico • MNO-1A09</strong><span>Chevrolet Onix • Baia 02</span></div></div><div class="timeline-item"><span class="timeline-time">16:30</span><i class="timeline-marker"></i><div class="timeline-copy"><strong>Entrega • RZD-4H81</strong><span>Toyota Corolla • OS-0248</span></div></div></div></article></section>
    <section class="panel table-panel">${panelHeader('Ordens em acompanhamento', 'Últimas movimentações da equipe.', '<button class="text-link" data-view="orders">Ver todas →</button>')}<div class="table-wrap"><table><thead><tr><th>Ordem / cliente</th><th>Veículo</th><th>Serviço</th><th>Status</th><th>Entrega</th><th></th></tr></thead><tbody>${recent.map(orderRow).join('')}</tbody></table></div></section>`;
}

function orderRow(order) { return `<tr><td><div class="cell-primary"><span class="vehicle-symbol">${icon('car')}</span><div>${esc(order.id)}<span class="cell-secondary">${esc(order.customer)}</span></div></div></td><td>${esc(order.plate)}<span class="cell-secondary">${esc(order.vehicle)}</span></td><td>${esc(order.service)}<span class="cell-secondary">${esc(order.technician)}</span></td><td>${statusPill(order.status, order.statusLabel)}</td><td>${esc(order.delivery)}</td><td><button class="action-dots" data-print-order="${esc(order.id)}" title="Imprimir OS">▣</button><button class="action-dots" data-order-id="${esc(order.id)}" title="Concluir ordem">•••</button></td></tr>`; }

function renderOrders() {
  if (state.selectedOrderId) return renderOrderDetail();
  const visible = state.orders.filter((item) => (state.status === 'all' || item.status === state.status) && matches(item));
  const tabs = `<div class="module-tabs"><button class="service-tab active" data-orders-tab="orders">${icon('clipboard')} Ordens de serviço <span>${state.orders.length}</span></button></div>`;
  return `${pageHeader('Operação', 'Ordens de serviço', 'Acompanhe cada veículo desde a entrada até a entrega. Emitido por ' + esc(state.company.tradeName) + ' • ' + esc(state.company.document) + '.', buttonNewOrder())}${tabs}<div class="filter-bar"><div class="filter-group"><span class="filter-label">Exibir:</span><select class="select-control" id="status-filter"><option value="all" ${state.status === 'all' ? 'selected' : ''}>Todos os status</option><option value="progress" ${state.status === 'progress' ? 'selected' : ''}>Em serviço</option><option value="waiting" ${state.status === 'waiting' ? 'selected' : ''}>Aguardando peça</option><option value="done" ${state.status === 'done' ? 'selected' : ''}>Pronto para entrega</option><option value="late" ${state.status === 'late' ? 'selected' : ''}>Atrasado</option></select></div><span class="filter-label">${visible.length} ordens encontradas</span></div><section class="panel table-panel"><div class="table-wrap"><table><thead><tr><th>Ordem / cliente</th><th>Veículo</th><th>Serviço</th><th>Técnico</th><th>Status</th><th>Previsão</th><th>Valor</th><th></th></tr></thead><tbody>${visible.length ? visible.map(orderRowExtended).join('') : `<tr><td colspan="8"><div class="empty-state"><div class="empty-state-icon">${icon('search')}</div><h3>Nenhuma ordem encontrada</h3><p>Tente ajustar a busca ou selecionar outro status.</p></div></td></tr>`}</tbody></table></div></section>`;
}
function orderRowExtended(order) { return `<tr class="is-clickable" data-open-order="${esc(order.id)}"><td><div class="cell-primary"><span class="vehicle-symbol">${icon('receipt')}</span><div>${esc(order.id)}<span class="cell-secondary">${esc(order.customer)}</span></div></div></td><td>${esc(order.plate)}<span class="cell-secondary">${esc(order.vehicle)}</span></td><td>${esc(order.service)}</td><td>${esc(order.technician)}</td><td>${statusPill(order.status, order.statusLabel)}</td><td>${esc(order.delivery)}</td><td><strong style="color:var(--slate-300)">${money(order.total)}</strong></td><td><button class="action-dots" data-print-order="${esc(order.id)}" title="Imprimir OS">▣</button></td></tr>`; }

function renderOrderDetail() {
  const order = state.selectedOrder; if (!order) return `${pageHeader('Operação', 'Carregando OS', 'Buscando os dados persistidos da Ordem de Serviço.')}<div class="empty-state"><p>Carregando detalhes...</p></div>`;
  const legacy = Boolean(order.legacy); const inspection = state.selectedInspection || { checklists: [], diagnostics: [], attachments: [] };
  const client = state.clients.find((item) => item.id === order.client_id); const vehicle = client?.vehicles?.find((item) => item.id === order.vehicle_id); const items = order.items || [{ description: order.service || 'Serviço não detalhado', item_type: 'service', quantity: 1, unit: 'serviço', unit_price: order.total || 0, total: order.total || 0, status: 'planned' }];
  const history = order.status_history || []; const transitions = legacy ? [] : (nextOrderStatuses[order.status] || []);
  const saved = (type, code) => inspection.checklists.find((item) => item.checklist_type === type && item.item_code === code) || {};
  const checklistForm = (type, title, entries) => `<article class="panel inspection-panel"><div class="section-heading"><div><h3>${title}</h3><p>Registre a condição do veículo e observações da entrega.</p></div></div>${legacy ? '<p class="access-note">Checklist disponível apenas para OS persistidas.</p>' : `<form id="${type}-checklist-form"><input type="hidden" name="checklist_type" value="${type}" /><div class="inspection-list">${entries.map((item) => { const row = saved(type, item.code); return `<div class="inspection-row"><input type="hidden" name="item_code" value="${item.code}" /><input type="hidden" name="item_label" value="${esc(item.label)}" /><strong>${esc(item.label)}</strong><select name="result"><option value="not_checked" ${row.result === 'not_checked' || !row.result ? 'selected' : ''}>Não verificado</option><option value="ok" ${row.result === 'ok' ? 'selected' : ''}>OK</option><option value="attention" ${row.result === 'attention' ? 'selected' : ''}>Atenção</option><option value="damaged" ${row.result === 'damaged' ? 'selected' : ''}>Avariado</option><option value="not_applicable" ${row.result === 'not_applicable' ? 'selected' : ''}>Não se aplica</option></select><input name="notes" value="${esc(row.notes || '')}" placeholder="Observação" /></div>`; }).join('')}</div><button class="button button-primary" type="submit">Salvar checklist</button></form>`}</article>`;
  const diagnosis = inspection.diagnostics[0] || {};
  const diagnosisForm = legacy ? '<p class="access-note">Diagnóstico disponível apenas para OS persistidas.</p>' : `<form id="order-diagnosis-form"><div class="form-grid"><label class="field field-span-2"><span>Queixa / solicitação</span><textarea name="complaint" rows="2">${esc(diagnosis.complaint || order.customer_complaint || '')}</textarea></label><label class="field field-span-2"><span>Constatações</span><textarea name="findings" rows="3" required>${esc(diagnosis.findings || '')}</textarea></label><label class="field"><span>Causa provável</span><textarea name="cause" rows="2">${esc(diagnosis.cause || '')}</textarea></label><label class="field"><span>Solução executada</span><textarea name="solution" rows="2">${esc(diagnosis.solution || '')}</textarea></label><label class="field field-span-2"><span>Recomendações</span><textarea name="recommendations" rows="2">${esc(diagnosis.recommendations || '')}</textarea></label><label class="field"><span>Status</span><select name="diagnostic_status"><option value="open">Em aberto</option><option value="inconclusive"> inconclusivo</option><option value="completed" selected>Concluído</option></select></label></div><button class="button button-primary" type="submit">Registrar diagnóstico</button></form>`;
  const attachmentForm = legacy ? '<p class="access-note">Anexos disponíveis apenas para OS persistidas.</p>' : `<form id="order-attachment-form"><div class="form-grid"><label class="field"><span>Tipo</span><select name="attachment_type"><option value="damage_photo">Foto de avaria</option><option value="diagnostic_photo">Foto do diagnóstico</option><option value="document">Documento</option><option value="other">Outro</option></select></label><label class="field"><span>Arquivo</span><input type="file" accept="image/*,.pdf,.txt,.doc,.docx" required /></label><label class="field field-span-2"><span>Descrição</span><input name="description" placeholder="Ex.: avaria na porta dianteira direita" /></label></div><button class="button button-primary" type="submit">Anexar arquivo</button></form>`;
  const reversalActions = !legacy && order.status !== 'cancelled' ? `<div class="transition-actions"><button class="button button-ghost" data-reverse-order="${esc(order.id)}" data-reversal-type="payment">Estornar pagamento</button><button class="button button-danger" data-reverse-order="${esc(order.id)}" data-reversal-type="full_cancellation">Cancelar OS e devolver peças</button></div>` : '';
  return `${pageHeader('Operação', `Ordem ${esc(order.id)}`, legacy ? 'Registro legado — detalhes resumidos disponíveis.' : 'Ficha operacional persistida com execução, checklist, diagnóstico e anexos.', '<button class="button button-ghost" data-action="back-orders">← Voltar para ordens</button><button class="button button-ghost" data-print-order="'+esc(order.id)+'">Imprimir OS</button>')}<section class="order-detail-grid"><article class="panel order-detail-main"><div class="order-detail-hero"><div><span class="eyebrow">${legacy ? 'Registro histórico' : 'Ordem de serviço'}</span><h2>${esc(order.customer_name || order.customer || client?.name || 'Cliente')}</h2><p>${esc(order.vehicle || `${vehicle?.brand || ''} ${vehicle?.model || ''}`)} • ${esc(order.plate || vehicle?.plate || '')}</p></div>${statusPill(legacy ? order.status : (order.status || 'draft'), legacy ? (order.statusLabel || 'Histórico') : (orderStatusLabels[order.status] || order.status))}</div><div class="detail-grid"><div><span>Cliente</span><b>${esc(order.customer_name || order.customer || client?.name || '—')}</b></div><div><span>Veículo</span><b>${esc(order.vehicle || `${vehicle?.brand || ''} ${vehicle?.model || ''}`)}</b></div><div><span>Placa</span><b>${esc(order.plate || vehicle?.plate || '—')}</b></div><div><span>Responsável</span><b>${esc(order.technician || order.mechanic_name || 'A definir')}</b></div><div><span>Previsão</span><b>${esc(order.delivery || order.expected_delivery_at || 'A definir')}</b></div><div><span>Total</span><b>${money(order.total || 0)}</b></div></div><div class="section-heading"><div><h3>Itens da ordem</h3><p>Serviços e peças vinculados ao atendimento.</p></div></div><div class="table-wrap"><table><thead><tr><th>Item</th><th>Tipo</th><th>Qtd.</th><th>Preço</th><th>Status</th><th>Total</th></tr></thead><tbody>${items.map((item) => `<tr><td><strong>${esc(item.description || item.name)}</strong><span class="cell-secondary">${esc(item.stock_item_code || item.catalog_service_id || '')}</span></td><td>${esc(item.item_type === 'product' ? 'Peça' : item.item_type === 'labor' ? 'Mão de obra' : 'Serviço')}</td><td>${item.quantity} ${esc(item.unit || 'un.')}</td><td>${money(item.unit_price || 0)}</td><td>${statusPill(item.status === 'consumed' ? 'done' : 'progress', item.status === 'consumed' ? 'Consumido' : 'Planejado')}</td><td>${money(item.total || 0)}</td></tr>`).join('')}</tbody></table></div>${checklistForm('intake', 'Checklist de entrada', intakeChecklist)}${checklistForm('delivery', 'Checklist de saída', deliveryChecklist)}<article class="panel inspection-panel"><div class="section-heading"><div><h3>Diagnóstico técnico</h3><p>Registre sintomas, causa, solução e recomendações.</p></div></div>${diagnosisForm}</article><article class="panel inspection-panel"><div class="section-heading"><div><h3>Anexos locais</h3><p>Fotos e documentos ficam armazenados no diretório local da OS.</p></div></div>${attachmentForm}${inspection.attachments.length ? `<div class="attachment-list">${inspection.attachments.map((item) => `<div class="attachment-row"><strong>${esc(item.original_name)}</strong><span>${esc(item.attachment_type)} • ${item.file_size || 0} bytes</span><small>${esc(item.description || 'Sem descrição')}</small></div>`).join('')}</div>` : '<div class="empty-state compact-empty"><p>Nenhum anexo vinculado.</p></div>'}</article></article><aside class="order-detail-side"><article class="panel">${panelHeader('Próxima ação', legacy ? 'Este registro ainda usa o fluxo legado.' : 'Avance a OS conforme a operação da oficina.')}${legacy ? '<p class="access-note">Crie uma nova OS para usar os controles persistentes.</p>' : transitions.length ? `<div class="transition-actions">${transitions.map((status) => `<button class="button ${status === 'cancelled' ? 'button-danger' : 'button-primary'}" data-transition-order="${esc(order.id)}" data-transition-status="${status}">${esc(orderStatusLabels[status])}</button>`).join('')}</div>` : '<p class="access-note">Esta OS não possui novas transições disponíveis.</p>'}${reversalActions}</article><article class="panel">${panelHeader('Histórico de status', 'Linha do tempo auditada.')}${history.length ? `<div class="timeline">${history.map((entry) => `<div class="timeline-item"><span class="timeline-time">${financeDate(entry.changed_at)}</span><i class="timeline-marker"></i><div class="timeline-copy"><strong>${esc(orderStatusLabels[entry.to_status] || entry.to_status)}</strong><span>${entry.from_status ? `${esc(orderStatusLabels[entry.from_status] || entry.from_status)} → ` : ''}${esc(entry.reason || 'Transição registrada')}</span></div></div>`).join('')}</div>` : '<div class="empty-state compact-empty"><p>Sem histórico detalhado disponível.</p></div>'}</article></aside></section>`;
}

function renderCustomers() {
  const visible = state.clients.filter((client) => JSON.stringify(client).toLowerCase().includes(state.search.trim().toLowerCase()));
  const selected = state.clients.find((client) => client.id === state.saleClientId) || state.clients[0];
  const vehicle = selected?.vehicles[0];
  return `${pageHeader('Operação', 'Clientes e veículos', 'Cadastro completo, histórico e veículos vinculados em um único relacionamento.', '<button class="button button-primary" data-action="new-client">'+icon('plus')+' Novo cliente</button>')}<section class="split-layout"><div class="panel table-panel" style="margin-top:0">${panelHeader('Base de clientes', `${state.clients.length} clientes cadastrados e ${state.clients.reduce((sum, client) => sum + client.vehicles.length, 0)} veículos vinculados.`, '<button class="text-link" data-view="sales">Abrir vendas →</button>')}<div class="table-wrap"><table><thead><tr><th>Cliente</th><th>Contato</th><th>Veículos</th><th>Último atendimento</th><th>Ações</th></tr></thead><tbody>${visible.map((client) => `<tr class="is-clickable" data-select-client="${client.id}"><td><div class="cell-primary"><span class="user-avatar">${initials(client.name)}</span><div>${esc(client.name)}<span class="cell-secondary">${esc(client.type || 'PF')} • ${esc(client.cpf)}</span></div></div></td><td>${esc(client.phone)}<span class="cell-secondary">${esc(client.email)}</span></td><td><strong style="color:var(--slate-300)">${client.vehicles.length}</strong><span class="cell-secondary">${client.vehicles.map((car) => esc(car.plate)).join(' • ')}</span></td><td>${esc(client.last || client.last_visit || 'Novo cadastro')}</td><td><button class="action-dots" data-edit-client="${client.id}" title="Editar cliente">✎</button><button class="action-dots" data-delete-client="${client.id}" title="Excluir cliente">×</button></td></tr>`).join('')}</tbody></table></div></div><div class="card-list"><article class="panel">${panelHeader('Ficha do cliente', 'Dados cadastrais e contato principal.')}<div class="profile-summary"><span class="user-avatar large">${initials(selected.name)}</span><div><h3>${esc(selected.name)}</h3><p>${esc(selected.email)}</p><p>${esc(selected.phone)} • ${esc(selected.address)}</p></div></div><div class="detail-grid"><div><span>CPF</span><b>${esc(selected.cpf)}</b></div><div><span>Nascimento</span><b>${esc(selected.birth)}</b></div></div></article><article class="panel">${panelHeader('Veículo vinculado', 'Acessível diretamente na abertura da OS.', '<button class="text-link" data-action="new-vehicle">Adicionar veículo →</button>')}<div class="vehicle-card"><span class="vehicle-symbol">${icon('car')}</span><div><strong>${esc(vehicle?.brand || '')} ${esc(vehicle?.model || '')}</strong><span>${esc(vehicle?.plate || '')} • ${esc(vehicle?.year || '')} • ${esc(vehicle?.color || '')}</span><small>Chassi ${esc(vehicle?.vin || 'Não informado')} • ${vehicle?.mileage || 0} km</small></div></div><button class="button button-primary full-action" data-view="sales">Vender serviço para este cliente ${icon('arrow')}</button></article></div></section>`;
}

async function editClientFrontend(clientId) {
  const client = state.clients.find((item) => item.id === clientId); if (!client) return;
  const name = window.prompt('Nome do cliente:', client.name); if (name === null) return;
  const phone = window.prompt('Telefone:', client.phone || ''); if (phone === null) return;
  const email = window.prompt('E-mail:', client.email || ''); if (email === null) return;
  try { const result = await apiRequest(`/clients/${clientId}`, { method: 'PUT', body: { ...client, name: name.trim(), phone, email } }); const index = state.clients.findIndex((item) => item.id === clientId); state.clients[index] = result.item; renderView(); showToast('Cliente atualizado com sucesso.'); } catch (error) { showToast(error.message, 'error'); }
}

async function deleteClientFrontend(clientId) {
  const client = state.clients.find((item) => item.id === clientId); if (!client || !window.confirm(`Excluir o cadastro de ${client.name}? O sistema bloqueará a operação se houver histórico.`)) return;
  try { await apiRequest(`/clients/${clientId}`, { method: 'DELETE' }); state.clients = state.clients.filter((item) => item.id !== clientId); if (state.saleClientId === clientId) { state.saleClientId = state.clients[0]?.id || null; state.saleVehicleId = state.clients[0]?.vehicles[0]?.id || null; } renderView(); showToast('Cliente excluído com segurança.'); } catch (error) { showToast(error.message, 'error'); }
}

function renderSales() {
  const client = state.clients.find((item) => item.id === Number(state.saleClientId)) || state.clients[0];
  if (!client) return `${pageHeader('Operação', 'Vendas e nova OS', 'Cadastre um cliente antes de iniciar uma venda.')}<div class="empty-state"><h3>Nenhum cliente cadastrado</h3></div>`;
  const vehicle = client.vehicles.find((item) => item.id === Number(state.saleVehicleId)) || client.vehicles[0]; state.saleVehicleId = vehicle.id;
  const seller = state.users.find((item) => item.id === Number(state.saleSellerId)) || state.currentUser;
  const catalog = [...serviceCatalog, ...state.inventory.map((item) => ({ id: `prod-${item.code}`, kind: 'product', name: item.name, code: item.code, category: item.category || 'Produto', brand: item.brand, price: item.price, unit: item.unit, stock: item.stock }))];
  const results = catalog.filter((item) => JSON.stringify(item).toLowerCase().includes(state.saleSearch.trim().toLowerCase()));
  const subtotal = state.saleCart.reduce((sum, item) => sum + item.price * item.quantity, 0);
  const discounts = state.saleCart.reduce((sum, item) => sum + (Number(item.discount) || 0) * item.quantity, 0);
  const total = Math.max(0, subtotal - discounts);
  const change = Math.max(0, Number(state.saleReceived || 0) - total);
  const commission = total * ((seller?.commissionRate || 3) / 100);
  return `${pageHeader('Operação', 'Vendas e nova OS', 'Venda rápida de peças e serviços, com ou sem abertura de OS.', '<button class="button button-ghost" data-action="new-client">'+icon('plus')+' Novo cliente</button>')}<section class="sale-context panel"><div><span class="eyebrow">Atendimento</span><div class="context-selects"><select class="select-control" id="sale-client">${state.clients.map((item) => `<option value="${item.id}" ${item.id === client.id ? 'selected' : ''}>${esc(item.name)} • ${esc(item.type || 'PF')}</option>`).join('')}</select><select class="select-control" id="sale-vehicle">${client.vehicles.map((item) => `<option value="${item.id}" ${item.id === vehicle.id ? 'selected' : ''}>${esc(item.plate)} • ${esc(item.brand)} ${esc(item.model)}</option>`).join('')}</select><select class="select-control" id="sale-mechanic">${mechanicOptions(state.saleMechanicId)}</select><select class="select-control" id="sale-seller">${state.users.map((item) => `<option value="${item.id}" ${item.id === seller?.id ? 'selected' : ''}>Vendedor: ${esc(item.name)}</option>`).join('')}</select></div><p class="context-detail">CPF/CNPJ ${esc(client.cpf)} • ${esc(client.email)} • Comissão prevista: ${money(commission)}</p></div><button class="text-link" data-view="customers">Ver cadastro completo →</button></section><section class="sale-grid"><article class="panel catalog-panel">${panelHeader('Catálogo rápido de produtos e serviços', 'Pesquisa, estoque, preço e marca para vender sem abrir OS.')}<label class="search-box sale-search"><span class="search-icon" data-icon="search"></span><input id="sale-search" type="search" value="${esc(state.saleSearch)}" placeholder="Buscar produto, marca, código ou serviço..." autocomplete="off" /></label><div class="catalog-list">${results.map((item) => `<div class="catalog-item">${item.photo ? `<img class="catalog-product-photo" src="${item.photo}" alt="${esc(item.name)}" />` : `<div class="catalog-item-icon ${item.kind === 'product' ? 'cyan' : 'orange'}">${icon(item.kind === 'product' ? 'box' : 'wrench')}</div>`}<div class="catalog-item-copy"><strong>${esc(item.name)}</strong><span>${esc(item.code)} • ${esc(item.brand || item.category || 'Serviço')}${item.unit ? ` • ${esc(item.unit)}` : ''}${item.kind === 'product' ? ` • estoque: ${item.stock}` : ''}</span></div><b>${money(item.price)}</b><button class="button button-ghost compact-button" data-add-sale="${esc(item.id)}">Adicionar</button></div>`).join('') || '<div class="empty-state"><h3>Nenhum resultado</h3><p>Altere os termos da busca para localizar um item.</p></div>'}</div></article><article class="panel sale-cart-panel">${panelHeader('Carrinho da venda', `${state.saleCart.length} itens adicionados.`)}<div class="sale-cart">${state.saleCart.length ? state.saleCart.map((item) => `<div class="cart-item"><div><strong>${esc(item.name)}</strong><span>${esc(item.code)} • ${item.quantity} ${esc(item.unit || 'serviço')}</span><label class="discount-inline">Desconto por item <input type="number" min="0" step="0.01" value="${item.discount || 0}" data-sale-discount="${esc(item.id)}" /></label></div><b>${money(Math.max(0, item.price - (item.discount || 0)) * item.quantity)}</b><button class="action-dots" data-remove-sale="${esc(item.id)}">×</button></div>`).join('') : '<div class="cart-empty">Adicione serviços ou produtos do catálogo para montar a venda.</div>'}</div><div class="sale-summary"><div><span>Subtotal</span><b>${money(subtotal)}</b></div><div><span>Descontos</span><b class="discount-value">- ${money(discounts)}</b></div><div class="cart-total"><span>Total</span><strong>${money(total)}</strong></div><label class="field"><span>Valor recebido</span><input id="sale-received" type="number" min="0" step="0.01" value="${state.saleReceived || ''}" placeholder="0,00" /></label><label class="field"><span>Forma de pagamento</span><select id="sale-payment-method"><option ${state.salePaymentMethod === 'PIX' ? 'selected' : ''}>PIX</option><option ${state.salePaymentMethod === 'Dinheiro' ? 'selected' : ''}>Dinheiro</option><option ${state.salePaymentMethod === 'Cartão' ? 'selected' : ''}>Cartão</option><option ${state.salePaymentMethod === 'Boleto' ? 'selected' : ''}>Boleto</option></select></label><label class="field"><span>Parcelas</span><input id="sale-installments" type="number" min="1" max="48" step="1" value="${state.saleInstallments || 1}" /></label><div class="change-line"><span>Troco</span><strong>${money(change)}</strong></div><div class="change-line"><span>Comissão do vendedor</span><strong>${money(commission)}</strong></div></div><div class="sale-actions"><button class="button button-ghost" data-action="finalize-sale" ${state.saleCart.length ? '' : 'disabled'}>Finalizar venda direta</button><button class="button button-primary" data-action="generate-os" ${state.saleCart.length ? '' : 'disabled'}>${icon('clipboard')} Gerar OS</button></div>${state.lastSaleId ? `<button class="text-link" data-action="reprint-last-sale">Reimprimir comprovante ${esc(state.lastSaleId)} →</button>` : ''}</article></section>`;
}
function exportInventoryReport(format) {
  const report = state.inventoryReport; if (!report) { showToast('Gere o relatório antes de exportar.', 'error'); return; }
  if (format === 'print') { printInventoryReport(); return; }
  if (format === 'json') downloadData('autocar-relatorio-estoque.json', JSON.stringify(report, null, 2), 'application/json');
  else { const rows = [['classe_abc', 'codigo', 'item', 'categoria', 'saldo', 'unidade', 'entradas', 'consumo', 'ajustes', 'giro', 'cobertura_dias', 'valor_consumo', 'valor_estoque']]; report.items.forEach((item) => rows.push([item.abc, item.code, item.name, item.category, item.current_stock, item.unit, item.entries, item.exits, item.adjustments, item.turnover, item.coverage_days ?? '', item.consumption_value, item.stock_value])); const csv = rows.map((row) => row.map((cell) => `"${String(cell ?? '').replace(/"/g, '""')}"`).join(';')).join('\n'); downloadData('autocar-relatorio-estoque.csv', csv, 'text/csv;charset=utf-8'); }
  showToast(`Relatório de estoque exportado em ${format.toUpperCase()}.`);
}

function printInventoryReport() {
  const report = state.inventoryReport; const company = state.company; const printRoot = document.getElementById('print-root');
  const itemRows = report.items.map((item) => `<tr><td><strong>Classe ${item.abc}</strong></td><td>${esc(item.name)}<br><small>${esc(item.code)} • ${esc(item.category)}</small></td><td class="print-align-right">${item.current_stock} ${esc(item.unit)}</td><td class="print-align-right">${item.entries}</td><td class="print-align-right">${item.exits}</td><td class="print-align-right">${item.turnover}x</td><td class="print-align-right">${item.coverage_days === null ? '—' : `${item.coverage_days} d`}</td><td class="print-align-right">${money(item.consumption_value)}</td><td class="print-align-right">${money(item.stock_value)}</td></tr>`).join('');
  const dailyRows = report.daily.map((item) => `<tr><td>${financeDate(item.date)}</td><td class="print-align-right">${item.entries}</td><td class="print-align-right">${item.exits}</td><td class="print-align-right">${item.adjustments}</td></tr>`).join('');
  printRoot.innerHTML = `<div class="print-document"><header class="print-header"><div><div class="print-brand">Auto<span>Car</span></div><div class="print-brand-subtitle">SISTEMA INTEGRADO</div></div><div class="print-company"><strong>${esc(company.tradeName || 'Empresa prestadora')}</strong><span>${esc(company.legalName || '')}</span><span>${esc(company.document || '')} • ${esc(company.phone || '')}</span><span>${esc(company.address || '')}</span></div></header><div class="print-title-row"><div><span class="print-eyebrow">Relatório operacional</span><h1>Relatório de Estoque</h1></div><strong class="print-number">${financeDate(report.period.start)}<br>${financeDate(report.period.end)}</strong></div><section class="print-meta-grid"><div><span>Valor em estoque</span><strong>${money(report.summary.stock_value)}</strong></div><div><span>Consumo no período</span><strong>${report.summary.exits}</strong></div><div><span>Valor consumido</span><strong>${money(report.summary.consumption_value)}</strong></div><div><span>Entradas</span><strong>${report.summary.entries}</strong></div><div><span>Classe A</span><strong>${report.summary.class_a} item(ns)</strong></div><div><span>Classe B / C</span><strong>${report.summary.class_b} / ${report.summary.class_c}</strong></div></section><section class="print-services"><div class="print-section-heading"><h2>Curva ABC, giro e cobertura</h2><span>Itens classificados por valor consumido</span></div><table><thead><tr><th>ABC</th><th>Item</th><th class="print-align-right">Saldo</th><th class="print-align-right">Entradas</th><th class="print-align-right">Consumo</th><th class="print-align-right">Giro</th><th class="print-align-right">Cobertura</th><th class="print-align-right">Valor consumo</th><th class="print-align-right">Valor estoque</th></tr></thead><tbody>${itemRows || '<tr><td colspan="9">Nenhum item movimentado no período.</td></tr>'}</tbody></table></section><section class="print-services"><div class="print-section-heading"><h2>Movimentação diária</h2><span>Entradas, saídas e ajustes</span></div><table><thead><tr><th>Data</th><th class="print-align-right">Entradas</th><th class="print-align-right">Saídas</th><th class="print-align-right">Ajustes</th></tr></thead><tbody>${dailyRows || '<tr><td colspan="4">Nenhuma movimentação no período.</td></tr>'}</tbody></table></section><section class="print-notes"><h2>Critério de análise</h2><p>A curva ABC considera o valor financeiro consumido no período. O giro usa o consumo dividido pelo estoque médio observado, e a cobertura estima os dias de atendimento com base no consumo médio diário.</p></section><footer class="print-footer"><span>${esc(company.tradeName || 'Empresa prestadora')} • ${esc(company.document || '')}</span><span>Emitido em ${new Date().toLocaleDateString('pt-BR')}</span></footer></div>`;
  document.body.classList.add('is-printing'); printRoot.setAttribute('aria-hidden', 'false');
  const cleanup = () => { document.body.classList.remove('is-printing'); printRoot.setAttribute('aria-hidden', 'true'); printRoot.innerHTML = ''; window.removeEventListener('afterprint', cleanup); };
  window.addEventListener('afterprint', cleanup); window.print();
}

function renderInventoryReport() {
  const report = state.inventoryReport || { period: {}, summary: { items: 0, stock_value: 0, entries: 0, exits: 0, consumption_value: 0, class_a: 0, class_b: 0, class_c: 0 }, items: [], daily: [] }; const summary = report.summary;
  return `<section class="inventory-report panel"><div class="section-heading"><div><span class="eyebrow">Análise operacional</span><h2>Relatório de estoque</h2><p>Consumo, giro e curva ABC calculados a partir das movimentações persistidas.</p></div><button class="text-link" data-action="close-inventory-report">Fechar relatório</button></div><form id="inventory-report-form" class="inline-finance-form"><label class="field"><span>Data inicial</span><input name="startDate" type="date" value="${esc(report.period.start || '')}" required /></label><label class="field"><span>Data final</span><input name="endDate" type="date" value="${esc(report.period.end || '')}" required /></label><button class="button button-primary" type="submit">Gerar relatório</button><button class="button button-ghost" type="button" data-inventory-export="print">Imprimir / salvar PDF</button><button class="button button-ghost" type="button" data-inventory-export="json">Exportar JSON</button><button class="button button-ghost" type="button" data-inventory-export="csv">Exportar CSV</button></form><section class="kpi-grid"><article class="kpi-card"><strong class="kpi-value">${money(summary.stock_value)}</strong><span class="kpi-label">Valor atual em estoque</span></article><article class="kpi-card"><strong class="kpi-value">${summary.exits}</strong><span class="kpi-label">Consumo no período</span></article><article class="kpi-card"><strong class="kpi-value">${money(summary.consumption_value)}</strong><span class="kpi-label">Valor consumido</span></article><article class="kpi-card"><strong class="kpi-value">A ${summary.class_a} • B ${summary.class_b} • C ${summary.class_c}</strong><span class="kpi-label">Classificação ABC</span></article></section><section class="panel table-panel"><div class="table-wrap"><table><thead><tr><th>ABC</th><th>Item / código</th><th>Saldo</th><th>Entradas</th><th>Consumo</th><th>Giro</th><th>Cobertura</th><th>Valor consumido</th><th>Valor estoque</th></tr></thead><tbody>${report.items.length ? report.items.map((item) => `<tr><td><span class="permission-chip ${item.abc === 'A' ? 'admin' : ''}">Classe ${item.abc}</span></td><td><strong>${esc(item.name)}</strong><span class="cell-secondary">${esc(item.code)} • ${esc(item.category)}</span></td><td>${item.current_stock} ${esc(item.unit)}</td><td>${item.entries}</td><td>${item.exits}</td><td>${item.turnover}x</td><td>${item.coverage_days === null ? 'Sem consumo' : `${item.coverage_days} dias`}</td><td>${money(item.consumption_value)}</td><td>${money(item.stock_value)}</td></tr>`).join('') : '<tr><td colspan="9">Nenhuma movimentação no período.</td></tr>'}</tbody></table></div></section>${report.daily.length ? `<section class="panel table-panel"><div class="table-wrap"><table><thead><tr><th>Data</th><th>Entradas</th><th>Saídas</th><th>Ajustes</th></tr></thead><tbody>${report.daily.map((item) => `<tr><td>${financeDate(item.date)}</td><td>${item.entries}</td><td>${item.exits}</td><td>${item.adjustments}</td></tr>`).join('')}</tbody></table></div></section>` : ''}</section>`;
}

async function submitPhysicalInventory() {
  const session=state.lastPhysicalCount; if (!session) return;
  try { const result=await apiRequest(`/inventory/physical-count/${encodeURIComponent(session.sessionId)}/submit`,{method:'POST',body:{}}); state.lastPhysicalCount=result.result; renderView(); showToast('Conferência enviada para aprovação.'); } catch(error){ showToast(error.message,'error'); }
}
async function approvePhysicalInventory(approved) {
  const session=state.lastPhysicalCount; if (!session) return;
  const reason=approved ? '' : window.prompt('Motivo da rejeição:','Divergência precisa ser recontada'); if (!approved && !reason) return;
  try { const result=await apiRequest(`/inventory/physical-count/${encodeURIComponent(session.sessionId)}/approve`,{method:'POST',body:{approved,reason}}); state.lastPhysicalCount=result.result; renderView(); showToast(approved?'Inventário aprovado e ajustes aplicados.':'Inventário rejeitado.'); } catch(error){ showToast(error.message,'error'); }
}
async function createLotFrontend() {
  const code=window.prompt('Código do material:'); const lotNumber=window.prompt('Número do lote:'); const quantity=Number(window.prompt('Quantidade:','1')); if(!code||!lotNumber||quantity<=0)return;
  try { await apiRequest('/inventory/lots',{method:'POST',body:{itemCode:code,lotNumber,quantity,expiryDate:window.prompt('Validade (AAAA-MM-DD), opcional:')||null,warrantyUntil:window.prompt('Garantia até (AAAA-MM-DD), opcional:')||null}}); showToast('Lote registrado.'); } catch(error){showToast(error.message,'error');}
}
async function transferStockFrontend() {
  const code=window.prompt('Código do material:'); const sourceLocationId=Number(window.prompt('ID do local de origem:')); const targetLocationId=Number(window.prompt('ID do local de destino:')); const quantity=Number(window.prompt('Quantidade:','1')); if(!code||!sourceLocationId||!targetLocationId||quantity<=0)return;
  try { await apiRequest('/inventory/transfer',{method:'POST',body:{code,sourceLocationId,targetLocationId,quantity,reason:'Transferência operacional'}}); showToast('Transferência concluída.'); } catch(error){showToast(error.message,'error');}
}
async function requestMaterialFrontend() {
  const code=window.prompt('Código do material:'); const quantity=Number(window.prompt('Quantidade:','1')); if(!code||quantity<=0)return;
  try { await apiRequest('/inventory/material-requests',{method:'POST',body:{orderId:window.prompt('ID da OS, opcional:')||null,notes:'Solicitação criada pelo almoxarifado',items:[{code,quantity}]}}); showToast('Requisição interna criada.'); } catch(error){showToast(error.message,'error');}
}
function renderPhysicalInventory() {
  return `<section class="panel physical-inventory-panel"><div class="section-heading"><div><span class="eyebrow">Conferência auditada</span><h2>Inventário físico</h2><p>Informe a quantidade encontrada. A conferência será salva como rascunho e só alterará o estoque após aprovação por outro usuário autorizado.</p></div><div>${state.lastPhysicalCount ? `<button class="text-link" data-action="print-physical-count">Imprimir sessão ${esc(state.lastPhysicalCount.sessionId)} →</button>${state.lastPhysicalCount.status === 'draft' ? `<button class="button button-ghost compact-button" data-action="submit-physical-count">Enviar para aprovação</button>` : ''}${state.lastPhysicalCount.status === 'pending_approval' && state.currentUser?.admin && String(state.currentUser.id) !== String(state.lastPhysicalCount.actor_id) ? `<button class="button button-primary compact-button" data-action="approve-physical-count">Aprovar</button><button class="button button-danger compact-button" data-action="reject-physical-count">Rejeitar</button>` : ''}` : state.lastPhysicalCountId ? `<button class="text-link" data-action="print-last-physical-count">Reimprimir sessão ${esc(state.lastPhysicalCountId)} →</button>` : ''}<button class="text-link" data-action="close-physical-inventory">Cancelar</button></div></div><form id="physical-inventory-form"><div class="inline-finance-form"><label class="field"><span>Motivo da conferência</span><input name="reason" value="Inventário físico" required /></label><span class="filter-label">${state.inventory.length} itens para conferência</span></div><div class="table-wrap"><table><thead><tr><th>Item / código</th><th>Saldo no sistema</th><th>Contagem física</th><th>Divergência esperada</th></tr></thead><tbody>${state.inventory.map((item) => `<tr><td><strong>${esc(item.name)}</strong><span class="cell-secondary">${esc(item.code)} • ${esc(item.unit)} • ${esc(item.location)}</span><input type="hidden" name="code" value="${esc(item.code)}" /></td><td>${item.stock} ${esc(item.unit)}</td><td><input class="input-control physical-count-input" type="number" min="0" step="0.001" name="count" value="${item.stock}" data-system-stock="${item.stock}" data-unit="${esc(item.unit)}" data-code="${esc(item.code)}" /></td><td><span class="physical-variance" data-variance-for="${esc(item.code)}">0 ${esc(item.unit)}</span></td></tr>`).join('')}</tbody></table></div><div class="sale-actions"><button class="button button-ghost" type="button" data-action="close-physical-inventory">Cancelar</button><button class="button button-primary" type="submit">Salvar conferência para aprovação</button></div></form></section>`;
}

function renderInventory() {
  const categories = [...new Set(state.inventory.map((item) => item.category))];
  const filtered = state.inventory.filter((item) => { const low = item.stock <= item.min; return matches(item) && (state.inventoryCategory === 'all' || item.category === state.inventoryCategory) && (state.inventoryStatus === 'all' || (state.inventoryStatus === 'low' ? low : !low)); });
  const lowStock = state.inventory.filter((item) => item.stock <= item.min).length;
  const totalUnits = state.inventory.reduce((sum, item) => sum + item.stock, 0);
  const totalValue = state.inventory.reduce((sum, item) => sum + item.stock * item.cost, 0);
  return `${pageHeader('Operação', 'Estoque e peças', 'Controle completo de cadastro, inventário, movimentações e reposição.', '<button class="button button-ghost" data-action="import-xml">'+icon('receipt')+' Importar XML</button><button class="button button-ghost" data-action="show-toast">'+icon('users')+' Fornecedores</button><button class="button button-ghost" data-action="inventory-report">'+icon('chart')+' Relatório</button><button class="button button-ghost" data-action="physical-inventory">'+icon('clipboard')+' Inventário físico</button><button class="button button-ghost" data-action="inventory-lot">'+icon('receipt')+' Novo lote</button><button class="button button-ghost" data-action="inventory-transfer">'+icon('arrow')+' Transferir</button><button class="button button-ghost" data-action="material-request">'+icon('clipboard')+' Requisitar material</button><button class="button button-primary" data-action="new-stock">'+icon('plus')+' Cadastrar item</button>')}<section class="kpi-grid"><article class="kpi-card"><div class="kpi-top"><span class="kpi-icon amber">${icon('alert')}</span><span class="kpi-change down">atenção</span></div><strong class="kpi-value">${String(lowStock).padStart(2, '0')}</strong><span class="kpi-label">Itens abaixo do mínimo</span></article><article class="kpi-card"><div class="kpi-top"><span class="kpi-icon cyan">${icon('box')}</span><span class="kpi-change">+18 hoje</span></div><strong class="kpi-value">${totalUnits}</strong><span class="kpi-label">Unidades em estoque</span></article><article class="kpi-card"><div class="kpi-top"><span class="kpi-icon green">${icon('trend')}</span><span class="kpi-change">custo atual</span></div><strong class="kpi-value">${money(totalValue)}</strong><span class="kpi-label">Valor de custo armazenado</span></article><article class="kpi-card"><div class="kpi-top"><span class="kpi-icon orange">${icon('receipt')}</span><span class="kpi-change">este mês</span></div><strong class="kpi-value">R$ 8,6k</strong><span class="kpi-label">Consumo em ordens</span></article></section><section class="filter-bar"><div class="filter-group"><span class="filter-label">Categoria:</span><select class="select-control" id="inventory-category"><option value="all">Todas as categorias</option>${categories.map((category) => `<option value="${esc(category)}" ${state.inventoryCategory === category ? 'selected' : ''}>${esc(category)}</option>`).join('')}</select><span class="filter-label">Situação:</span><select class="select-control" id="inventory-status"><option value="all" ${state.inventoryStatus === 'all' ? 'selected' : ''}>Todos</option><option value="low" ${state.inventoryStatus === 'low' ? 'selected' : ''}>Reposição necessária</option><option value="normal" ${state.inventoryStatus === 'normal' ? 'selected' : ''}>Estoque normal</option></select></div><span class="filter-label">${filtered.length} itens exibidos • ${state.units.length} unidades disponíveis</span></section><section class="panel table-panel" style="margin-top:0">${panelHeader('Inventário de peças e materiais', 'Controle por unidade, localização, estoque mínimo e máximo.', '<button class="text-link" data-action="inventory-adjust">Ajustar inventário →</button>')}<div class="table-wrap"><table><thead><tr><th>Item / código</th><th>Categoria</th><th>Saldo</th><th>Unidade</th><th>Localização</th><th>Reposição</th><th>Custo unit.</th><th>Situação</th><th></th></tr></thead><tbody>${filtered.length ? filtered.map((item) => `<tr><td><div class="cell-primary"><span class="vehicle-symbol">${icon('box')}</span><div>${esc(item.name)}<span class="cell-secondary">${esc(item.code)} • ${esc(item.brand || 'Marca não informada')} • ${esc(item.supplier)}</span></div></div></td><td>${esc(item.category)}</td><td><strong style="color:${item.stock <= item.min ? 'var(--red)' : 'var(--slate-300)'}">${item.stock}</strong><span class="cell-secondary">máx. ${item.max}</span></td><td><span class="permission-chip">${esc(item.unit)}</span></td><td>${esc(item.location)}</td><td>${item.min} ${esc(item.unit)}</td><td>${money(item.cost)}</td><td>${item.stock <= item.min ? statusPill('late', 'Repor') : statusPill('done', 'Normal')}</td><td><button class="action-dots" data-edit-stock="${esc(item.code)}" title="Editar produto">✎</button></td></tr>`).join('') : `<tr><td colspan="9"><div class="empty-state"><div class="empty-state-icon">${icon('search')}</div><h3>Nenhum item encontrado</h3><p>Ajuste os filtros ou cadastre uma nova peça.</p></div></td></tr>`}</tbody></table></div></section><section class="dashboard-grid"><article class="panel">${panelHeader('Unidades cadastradas', 'Use a unidade correta para cada tipo de material.', '<button class="text-link" data-action="new-unit">Cadastrar unidade →</button>')}<div class="permission-list">${state.units.map((unit) => `<span class="permission-chip">${esc(unit)}</span>`).join('')}</div></article><article class="panel">${panelHeader('Resumo de movimentações', 'Últimas entradas e saídas registradas.')}${state.inventoryMovements.length ? state.inventoryMovements.slice(0, 6).map((movement) => `<div class="timeline-item"><span class="timeline-time">${financeDate(movement.created_at)}</span><i class="timeline-marker"></i><div class="timeline-copy"><strong>${movement.kind === 'exit' ? 'Saída' : movement.kind === 'adjustment' ? 'Ajuste' : 'Entrada'} • ${esc(movement.item_name || movement.item_code)}</strong><span>${movement.quantity > 0 ? ' +' : ' ' }${movement.quantity} ${esc(movement.unit || 'un.')} • ${esc(movement.reason || 'Movimentação')}</span></div></div>`).join('') : '<div class="empty-state"><p>Nenhuma movimentação registrada ainda.</p></div>'}</article><section class="panel table-panel supplier-panel">${panelHeader('Fornecedores cadastrados', 'Parceiros e origens das peças e materiais.', '<button class="text-link" data-action="new-supplier">Novo fornecedor →</button>')}<div class="table-wrap"><table><thead><tr><th>Fornecedor</th><th>Documento</th><th>Telefone</th><th>Categoria</th><th>Ações</th></tr></thead><tbody>${state.suppliers.map((supplier) => `<tr><td><div class="cell-primary"><span class="user-row-avatar">${initials(supplier.name)}</span><div>${esc(supplier.name)}</div></div></td><td>${esc(supplier.document)}</td><td>${esc(supplier.phone)}</td><td><span class="permission-chip">${esc(supplier.category)}</span></td><td><button class="action-dots" data-edit-supplier="${supplier.id}" title="Editar fornecedor">✎</button></td></tr>`).join('')}</tbody></table></div>${state.inventoryReportOpen ? renderInventoryReport() : ""}${state.physicalInventoryOpen ? renderPhysicalInventory() : ""}</section></section>`;
}

function renderServices() {
  const catalogView = `<section class="module-grid">${serviceCatalog.map((service) => `<article class="module-card"><span class="module-icon ${service.id === 'svc-1' ? 'cyan' : service.id === 'svc-2' ? 'orange' : service.id === 'svc-3' ? 'amber' : 'green'}">${icon(service.id === 'svc-4' ? 'scan' : service.id === 'svc-3' ? 'settings' : service.id === 'svc-1' ? 'car' : 'wrench')}</span><h3>${esc(service.name)}</h3><p>${esc(service.description || 'Serviço padronizado para orçamento e ordem de serviço.')}</p><div class="metric-inline"><b>${money(service.price)}</b><span>${esc(service.duration || 'sob consulta')}</span></div><small class="service-code">${esc(service.code)} • ${esc(service.category)}</small></article>`).join('')}</section>`;
  const formView = `<section class="panel service-form-panel"><div class="form-section-title"><span>Novo serviço</span><small>Cadastre o serviço que ficará disponível no catálogo e nas vendas.</small></div><form id="new-service-form"><div class="form-grid"><label class="field field-span-2"><span>Nome do serviço</span><input name="name" required placeholder="Ex.: Higienização completa do ar-condicionado" /></label><label class="field"><span>Código</span><input name="code" required placeholder="SRV-005" /></label><label class="field"><span>Categoria</span><input name="category" required placeholder="Ex.: Higienização" /></label><label class="field"><span>Preço de venda</span><input name="price" type="number" min="0" step="0.01" required placeholder="0,00" /></label><label class="field"><span>Duração estimada</span><input name="duration" required placeholder="Ex.: 2h30" /></label><label class="field field-span-2"><span>Descrição</span><textarea name="description" rows="4" required placeholder="Explique o que está incluído no serviço."></textarea></label></div><div class="modal-footer"><button type="button" class="button button-ghost" data-service-tab="catalog">Cancelar</button><button type="submit" class="button button-primary">${icon('check')} Salvar serviço</button></div></form></section>`;
  return `${pageHeader('Operação', 'Serviços e preços', 'Catálogo padronizado para orçamentos mais rápidos.', '<button class="button button-primary" data-action="new-service">'+icon('plus')+' Novo serviço</button>')}<div class="service-tabs"><button class="service-tab ${state.servicesTab === 'catalog' ? 'active' : ''}" data-service-tab="catalog">${icon('wrench')} Catálogo de serviços <span>${serviceCatalog.length}</span></button><button class="service-tab ${state.servicesTab === 'new' ? 'active' : ''}" data-service-tab="new">${icon('plus')} Cadastrar novo serviço</button></div>${state.servicesTab === 'catalog' ? catalogView : formView}`;
}

function renderSchedule() { return `${pageHeader('Operação', 'Agendamentos', 'Organize baias, técnicos e horários de entrega.', '<button class="button button-primary" data-action="show-toast">'+icon('plus')+' Novo agendamento</button>')}<section class="split-layout"><div class="panel" style="min-height:380px">${panelHeader('Quarta-feira, 05 de novembro', 'Agenda de baias e compromissos da equipe.', '<span class="status-pill progress">Hoje</span>')}<div class="timeline"><div class="timeline-item"><span class="timeline-time">08:00</span><i class="timeline-marker"></i><div class="timeline-copy"><strong>Entrada • Revisão preventiva</strong><span>RZD-4H81 • Marcos Almeida • Baia 01 • João Mendes</span></div></div><div class="timeline-item"><span class="timeline-time">09:30</span><i class="timeline-marker"></i><div class="timeline-copy"><strong>Diagnóstico eletrônico</strong><span>QWE-3D17 • André Carvalho • Baia 03 • Bruno Santos</span></div></div><div class="timeline-item"><span class="timeline-time">11:00</span><i class="timeline-marker"></i><div class="timeline-copy"><strong>Troca de óleo e filtros</strong><span>MNO-1A09 • Eduardo Lima • Baia 02 • Lucas Ferreira</span></div></div><div class="timeline-item"><span class="timeline-time">16:30</span><i class="timeline-marker"></i><div class="timeline-copy"><strong>Entrega prevista • OS-0248</strong><span>RZD-4H81 • Marcos Almeida • Recepção</span></div></div></div></div><div class="card-list"><article class="panel">${panelHeader('Baias disponíveis')}<div class="progress-list"><div class="progress-line"><span>Baia 01</span><div class="progress-track"><div class="progress-fill" style="width:90%"></div></div><b>ocupada</b></div><div class="progress-line"><span>Baia 02</span><div class="progress-track"><div class="progress-fill amber" style="width:55%"></div></div><b>livre 13h</b></div><div class="progress-line"><span>Baia 03</span><div class="progress-track"><div class="progress-fill cyan" style="width:75%"></div></div><b>ocupada</b></div></div></article></div></section>`; }

function renderDiagnostics() { return `${pageHeader('Gestão', 'Diagnóstico', 'Transforme sintomas em decisões técnicas rastreáveis.', '<button class="button button-primary" data-action="show-toast">'+icon('plus')+' Iniciar diagnóstico</button>')}<section class="module-grid"><article class="module-card"><span class="module-icon cyan">${icon('scan')}</span><h3>Fila de diagnósticos</h3><p>Veículos aguardando avaliação técnica.</p><div class="metric-inline"><b>03</b><span>na fila</span></div></article><article class="module-card"><span class="module-icon amber">${icon('alert')}</span><h3>Itens reprovados</h3><p>Recomendações aguardando aprovação do cliente.</p><div class="metric-inline"><b>07</b><span>pendências</span></div></article><article class="module-card"><span class="module-icon green">${icon('check')}</span><h3>Laudos concluídos</h3><p>Diagnósticos fechados nos últimos 30 dias.</p><div class="metric-inline"><b>42</b><span>laudos</span></div></article></section><section class="panel table-panel">${panelHeader('Últimos diagnósticos', 'Histórico de avaliações técnicas.')}<div class="table-wrap"><table><thead><tr><th>Veículo</th><th>Sintoma informado</th><th>Técnico</th><th>Resultado</th><th>Data</th></tr></thead><tbody><tr><td><div class="cell-primary"><span class="vehicle-symbol">${icon('car')}</span><div>QWE-3D17<span class="cell-secondary">Jeep Renegade 2019</span></div></div></td><td>Luz da injeção acesa</td><td>Bruno Santos</td><td>${statusPill('done', 'Laudo pronto')}</td><td>Hoje, 09:42</td></tr><tr><td><div class="cell-primary"><span class="vehicle-symbol">${icon('car')}</span><div>FTR-8C44<span class="cell-secondary">Volkswagen T-Cross 2021</span></div></div></td><td>Ruído na suspensão</td><td>João Mendes</td><td>${statusPill('waiting', 'Aguardando aprovação')}</td><td>Ontem, 16:20</td></tr></tbody></table></div></section>`; }

function financePill(status) { const labels = { pending: 'Pendente', partial: 'Parcial', paid: 'Pago', late: 'Atrasado', cancelled: 'Cancelado' }; return statusPill(status === 'paid' ? 'done' : status === 'late' ? 'late' : status === 'cancelled' ? 'waiting' : 'waiting', labels[status] || status); }
function financeDate(value) { return value ? new Date(`${String(value).slice(0, 10)}T12:00:00`).toLocaleDateString('pt-BR') : '—'; }
function renderFinance() {
  const summary = state.financeSummary || { register: null, receivable_total: 0, receivable_count: 0, payable_total: 0, payable_count: 0, today_entries: 0, today_exits: 0, today_result: 0 };
  const data = state.financeData || { transactions: [], receivables: [], payables: [], movements: [], commissions: [] };
  const tabs = `<div class="finance-tabs"><button class="finance-tab ${state.financeTab === 'cash' ? 'active' : ''}" data-finance-tab="cash">${icon('wallet')} Caixa</button><button class="finance-tab ${state.financeTab === 'receivable' ? 'active' : ''}" data-finance-tab="receivable">${icon('arrow')} A receber</button><button class="finance-tab ${state.financeTab === 'payable' ? 'active' : ''}" data-finance-tab="payable">${icon('receipt')} A pagar</button><button class="finance-tab ${state.financeTab === 'expenses' ? 'active' : ''}" data-finance-tab="expenses">${icon('chart')} Despesas e comissões</button><button class="finance-tab ${state.financeTab === 'report' ? 'active' : ''}" data-finance-tab="report">${icon('trend')} Relatórios</button></div>`;
  const kpis = `<section class="kpi-grid"><article class="kpi-card"><div class="kpi-top"><span class="kpi-icon green">${icon('wallet')}</span><span class="kpi-change">${summary.register ? 'aberto' : 'fechado'}</span></div><strong class="kpi-value">${money(summary.register?.current_balance || 0)}</strong><span class="kpi-label">Saldo atual do caixa</span></article><article class="kpi-card"><div class="kpi-top"><span class="kpi-icon cyan">${icon('arrow')}</span><span class="kpi-change">hoje</span></div><strong class="kpi-value">${money(summary.today_entries)}</strong><span class="kpi-label">Entradas do dia</span></article><article class="kpi-card"><div class="kpi-top"><span class="kpi-icon red">${icon('alert')}</span><span class="kpi-change down">${summary.payable_count} contas</span></div><strong class="kpi-value">${money(summary.payable_total)}</strong><span class="kpi-label">Compromissos em aberto</span></article></section>`;
  const cashForm = summary.register ? `<form id="cash-movement-form" class="inline-finance-form"><input name="description" required placeholder="Descrição da movimentação" /><select name="kind"><option value="entry">Entrada</option><option value="supply">Suprimento</option><option value="bleed">Sangria</option><option value="withdrawal">Saída</option></select><select name="paymentMethod"><option>Dinheiro</option><option>PIX</option><option>Cartão</option><option>Transferência</option></select><input name="amount" type="number" min="0.01" step="0.01" required placeholder="Valor" /><button class="button button-primary" type="submit">Registrar</button></form><button class="button button-ghost" data-action="finance-close-cash">Fechar caixa</button>` : `<form id="cash-open-form" class="inline-finance-form"><input name="openingBalance" type="number" min="0" step="0.01" required placeholder="Saldo inicial" /><input name="notes" placeholder="Observação opcional" /><button class="button button-primary" type="submit">Abrir caixa</button></form>`;
  const cash = `${kpis}<section class="dashboard-grid"><article class="panel">${panelHeader('Controle de caixa', summary.register ? 'Caixa aberto e pronto para movimentações.' : 'Nenhum caixa aberto no momento.')}${cashForm}</article><article class="panel">${panelHeader('Resumo do dia', 'Valores calculados a partir do caixa local.')}<div class="progress-list"><div class="progress-line"><span>Entradas</span><b>${money(summary.today_entries)}</b></div><div class="progress-line"><span>Saídas</span><b>${money(summary.today_exits)}</b></div><div class="progress-line"><span>Resultado</span><b>${money(summary.today_result)}</b></div></div></article></section><section class="panel table-panel">${panelHeader('Movimentações recentes', `${data.movements.length} registros`)}<div class="table-wrap"><table><thead><tr><th>Descrição</th><th>Tipo</th><th>Forma</th><th>Valor</th><th>Data</th></tr></thead><tbody>${data.movements.length ? data.movements.map((item) => `<tr><td>${esc(item.description)}</td><td>${esc(item.kind)}</td><td>${esc(item.payment_method || '—')}</td><td>${money(item.amount)}</td><td>${financeDate(item.created_at)}</td></tr>`).join('') : '<tr><td colspan="5">Nenhuma movimentação registrada.</td></tr>'}</tbody></table></div></section>`;
  const accountForm = (type) => `<form id="finance-account-form" data-account-type="${type}" class="inline-finance-form"><input name="description" required placeholder="Descrição" /><input name="${type === 'receivable' ? 'customer' : 'supplier'}" placeholder="${type === 'receivable' ? 'Cliente' : 'Fornecedor'}" /><input name="amount" type="number" min="0.01" step="0.01" required placeholder="Valor" /><input name="dueDate" type="date" required /><select name="paymentMethod"><option>PIX</option><option>Dinheiro</option><option>Cartão</option><option>Boleto</option><option>Transferência</option></select><button class="button button-primary" type="submit">Cadastrar</button></form>`;
  const accountsTable = (items, kind) => `<section class="panel table-panel">${panelHeader(kind === 'receivable' ? 'Contas a receber' : 'Contas a pagar', `${items.length} registros`)}<div class="table-wrap"><table><thead><tr><th>${kind === 'receivable' ? 'Cliente' : 'Fornecedor'}</th><th>Descrição</th><th>Vencimento</th><th>Valor</th><th>Status</th><th></th></tr></thead><tbody>${items.length ? items.map((item) => `<tr><td>${esc(item[kind === 'receivable' ? 'customer' : 'supplier'] || '—')}</td><td>${esc(item.description)}</td><td>${financeDate(item.due_date)}</td><td>${money(item.amount - (item.paid_amount || 0))}</td><td>${financePill(item.status)}</td><td>${item.status !== 'paid' ? `<button class="button button-ghost compact-button" data-finance-settle="${esc(item.id)}" data-finance-kind="${kind}">Baixar</button>` : ''}</td></tr>`).join('') : `<tr><td colspan="6">Nenhuma conta cadastrada.</td></tr>`}</tbody></table></div></section>`;
  const receivable = `${kpis}<section class="panel">${panelHeader('Nova conta a receber', 'Registre parcelas, vendas ou outros valores futuros.')}${accountForm('receivable')}</section>${accountsTable(data.receivables, 'receivable')}`;
  const payable = `${kpis}<section class="panel">${panelHeader('Nova conta a pagar', 'Registre fornecedores, despesas e compromissos futuros.')}${accountForm('payable')}</section>${accountsTable(data.payables, 'payable')}`;
  const transactionForm = `<form id="finance-transaction-form" class="inline-finance-form"><select name="kind"><option value="expense">Despesa</option><option value="income">Receita</option></select><input name="category" required placeholder="Categoria" /><input name="description" required placeholder="Descrição" /><input name="amount" type="number" min="0.01" step="0.01" required placeholder="Valor" /><select name="status"><option value="pending">Pendente</option><option value="paid">Pago</option></select><button class="button button-primary" type="submit">Lançar</button></form>`;
  const expenses = `<section class="panel">${panelHeader('Novo lançamento', 'Receita ou despesa manual com auditoria local.')}${transactionForm}</section><section class="panel table-panel">${panelHeader('Lançamentos recentes', `${data.transactions.length} registros`)}<div class="table-wrap"><table><thead><tr><th>Tipo</th><th>Categoria</th><th>Descrição</th><th>Valor</th><th>Status</th><th></th></tr></thead><tbody>${data.transactions.length ? data.transactions.map((item) => `<tr><td>${item.kind === 'income' ? 'Receita' : 'Despesa'}</td><td>${esc(item.category)}</td><td>${esc(item.description)}</td><td>${money(item.amount)}</td><td>${financePill(item.status)}</td><td>${item.sale_id && item.status !== 'cancelled' ? `<button class="button button-ghost compact-button" data-cancel-sale="${esc(item.sale_id)}">Reverter venda</button>` : ''}</td></tr>`).join('') : '<tr><td colspan="6">Nenhum lançamento manual.</td></tr>'}</tbody></table></div></section><section class="panel table-panel">${panelHeader('Comissões', 'Comissões registradas por vendas concluídas.')}<div class="table-wrap"><table><thead><tr><th>Vendedor</th><th>Base</th><th>Percentual</th><th>Valor</th><th>Status</th></tr></thead><tbody>${data.commissions.length ? data.commissions.map((item) => `<tr><td>${esc(item.seller_name || '—')}</td><td>${money(item.base_amount)}</td><td>${item.rate}%</td><td>${money(item.amount)}</td><td>${financePill(item.status)}</td></tr>`).join('') : '<tr><td colspan="5">Nenhuma comissão registrada.</td></tr>'}</tbody></table></div></section>`;
  const report = state.financeReport || { period: {}, cash: { entries: 0, exits: 0, result: 0 }, accrual: { revenue: 0, expense: 0, result: 0 }, categories: [], daily: [], pending: { receivable: { total: 0, count: 0 }, payable: { total: 0, count: 0 } } };
  const reportContent = `<section class="panel"><form id="finance-report-form" class="inline-finance-form"><label class="field"><span>Data inicial</span><input name="startDate" type="date" value="${esc(report.period.start || '')}" required /></label><label class="field"><span>Data final</span><input name="endDate" type="date" value="${esc(report.period.end || '')}" required /></label><button class="button button-primary" type="submit">Gerar relatório</button><button class="button button-ghost" type="button" data-finance-export="print">Imprimir / salvar PDF</button><button class="button button-ghost" type="button" data-finance-export="json">Exportar JSON</button><button class="button button-ghost" type="button" data-finance-export="csv">Exportar CSV</button></form></section><section class="kpi-grid"><article class="kpi-card"><strong class="kpi-value">${money(report.cash.entries)}</strong><span class="kpi-label">Entradas no caixa</span></article><article class="kpi-card"><strong class="kpi-value">${money(report.cash.exits)}</strong><span class="kpi-label">Saídas no caixa</span></article><article class="kpi-card"><strong class="kpi-value">${money(report.accrual.revenue)}</strong><span class="kpi-label">Receitas</span></article><article class="kpi-card"><strong class="kpi-value">${money(report.accrual.expense)}</strong><span class="kpi-label">Despesas</span></article></section><section class="dashboard-grid"><article class="panel">${panelHeader('Resultado do período', `${financeDate(report.period.start)} a ${financeDate(report.period.end)}`)}<div class="progress-list"><div class="progress-line"><span>Resultado de caixa</span><b>${money(report.cash.result)}</b></div><div class="progress-line"><span>Resultado receitas/despesas</span><b>${money(report.accrual.result)}</b></div><div class="progress-line"><span>A receber no período</span><b>${money(report.pending.receivable.total)} (${report.pending.receivable.count})</b></div><div class="progress-line"><span>A pagar no período</span><b>${money(report.pending.payable.total)} (${report.pending.payable.count})</b></div></div></article><article class="panel table-panel">${panelHeader('Receitas e despesas por categoria', 'Lançamentos não cancelados no período.')}<div class="table-wrap"><table><thead><tr><th>Tipo</th><th>Categoria</th><th>Valor</th></tr></thead><tbody>${report.categories.length ? report.categories.map((item) => `<tr><td>${item.kind === 'income' ? 'Receita' : 'Despesa'}</td><td>${esc(item.category)}</td><td>${money(item.amount)}</td></tr>`).join('') : '<tr><td colspan="3">Nenhum lançamento no período.</td></tr>'}</tbody></table></div></article></section><section class="panel table-panel">${panelHeader('Fluxo de caixa diário', 'Entradas, saídas e resultado por dia.')}<div class="table-wrap"><table><thead><tr><th>Data</th><th>Entradas</th><th>Saídas</th><th>Resultado caixa</th><th>Receitas</th><th>Despesas</th></tr></thead><tbody>${report.daily.length ? report.daily.map((item) => `<tr><td>${financeDate(item.date)}</td><td>${money(item.entries)}</td><td>${money(item.exits)}</td><td>${money(item.result)}</td><td>${money(item.revenue)}</td><td>${money(item.expense)}</td></tr>`).join('') : '<tr><td colspan="6">Nenhuma movimentação no período.</td></tr>'}</tbody></table></div></section>`;
  const content = state.financeTab === 'cash' ? cash : state.financeTab === 'receivable' ? receivable : state.financeTab === 'payable' ? payable : state.financeTab === 'expenses' ? expenses : reportContent;
  return `${pageHeader('Gestão', 'Financeiro', 'Caixa, contas, despesas, faturamento e comissões em um só lugar.')} ${tabs}${content}`;
}
function renderReports() {
  const metrics = state.operationsMetrics || {};
  const productivity = Array.isArray(metrics.productivity) ? metrics.productivity : [];
  return `${pageHeader('Gestão', 'Relatórios estratégicos', 'Indicadores reais de operação, margem, conversão e produtividade.', '<button class="button button-primary" data-action="show-toast">'+icon('chart')+' Exportar relatório</button>')}<section class="report-grid"><article class="report-card"><span class="module-icon orange">${icon('trend')}</span><h3>Faturamento de OS</h3><strong>${money(metrics.revenue || 0)}</strong><p>${metrics.work_orders || 0} ordens não canceladas</p></article><article class="report-card"><span class="module-icon cyan">${icon('wrench')}</span><h3>Ticket médio</h3><strong>${money(metrics.average_ticket || 0)}</strong><p>Ciclo médio: ${Number(metrics.average_cycle_hours || 0).toFixed(1)} h</p></article><article class="report-card"><span class="module-icon amber">${icon('chart')}</span><h3>Conversão de orçamento</h3><strong>${Number(metrics.quote_conversion_rate || 0).toFixed(1)}%</strong><p>Margem registrada: ${money(metrics.margin || 0)}</p></article></section><section class="dashboard-grid"><article class="panel">${panelHeader('Capacidade e pós-venda', 'Acompanhamento operacional consolidado.')}<div class="progress-list"><div class="progress-line"><span>Agendamentos ativos</span><b>${metrics.appointments || 0}</b></div><div class="progress-line"><span>No-show</span><b>${metrics.no_shows || 0}</b></div><div class="progress-line"><span>Garantias ativas</span><b>${metrics.active_warranties || 0}</b></div><div class="progress-line"><span>Minutos apontados</span><b>${metrics.recorded_minutes || 0}</b></div></div></article><article class="panel table-panel">${panelHeader('Produtividade por mecânico', 'Tempo apontado e quantidade de registros.')}<div class="table-wrap"><table><thead><tr><th>Mecânico</th><th>Registros</th><th>Minutos</th></tr></thead><tbody>${productivity.length ? productivity.map((item) => `<tr><td>${esc(item.mechanic_id || 'Não informado')}</td><td>${item.entries}</td><td>${item.minutes}</td></tr>`).join('') : '<tr><td colspan="3">Nenhum apontamento registrado.</td></tr>'}</tbody></table></div></article></section><section class="panel">${panelHeader('Próximas evoluções', 'Relatórios A4 e notificações serão conectados na próxima etapa visual.')}<p class="access-note">Os indicadores acima são calculados diretamente no SQLite por <code>/api/metrics</code>.</p></section>`;
}
async function loadSecurityAdministration() {
  if (!backendOnline || !state.currentUser?.admin || state.securityLoading) return;
  state.securityLoading = true;
  try {
    if (state.settingsTab === 'sessions') state.sessions = (await apiRequest('/auth/sessions')).items || [];
    if (state.settingsTab === 'audit') state.auditLogs = (await apiRequest('/audit-logs')).items || [];
    state.securityLoadedTab = state.settingsTab;
    state.securityLoading = false;
    renderView();
  } catch (error) { state.securityLoading = false; showToast(error.message, 'error'); }
}
async function revokeSession(sessionId) {
  try { await apiRequest(`/auth/sessions/${encodeURIComponent(sessionId)}`, { method: 'DELETE' }); state.sessions = state.sessions.map((item) => item.id === sessionId ? { ...item, revoked_at: new Date().toISOString(), revoke_reason: 'admin_revoke' } : item); renderView(); showToast('Sessão revogada.'); } catch (error) { showToast(error.message, 'error'); }
}
function renderSettings() {
  const tabs = `<div class="settings-tabs"><button class="settings-tab ${state.settingsTab === 'company' ? 'active' : ''}" data-settings-tab="company">${icon('settings')} Empresa</button><button class="settings-tab ${state.settingsTab === 'users' ? 'active' : ''}" data-settings-tab="users">${icon('users')} Usuários e permissões</button><button class="settings-tab ${state.settingsTab === 'mechanics' ? 'active' : ''}" data-settings-tab="mechanics">${icon('wrench')} Mecânicos</button><button class="settings-tab ${state.settingsTab === 'sessions' ? 'active' : ''}" data-settings-tab="sessions">${icon('shield')} Sessões</button><button class="settings-tab ${state.settingsTab === 'audit' ? 'active' : ''}" data-settings-tab="audit">${icon('clipboard')} Auditoria</button><button class="settings-tab ${state.settingsTab === 'data' ? 'active' : ''}" data-settings-tab="data">${icon('database')} Dados e backup</button></div>`;
  const company = `<section class="panel settings-form-panel"><div class="settings-panel-heading"><div><span class="eyebrow">Cadastro da empresa</span><h2>Dados da prestadora</h2><p>Estas informações serão usadas nas OS, orçamentos e relatórios.</p></div><span class="status-pill ${state.company.legalName ? 'done' : 'waiting'}">${state.company.legalName ? 'Cadastro preenchido' : 'Configuração inicial'}</span></div><form id="company-form"><div class="form-grid"><label class="field field-span-2"><span>Razão social</span><input name="legalName" required value="${esc(state.company.legalName)}" /></label><label class="field"><span>Nome fantasia</span><input name="tradeName" required value="${esc(state.company.tradeName)}" /></label><label class="field"><span>CPF / CNPJ</span><input name="document" required value="${esc(state.company.document)}" /></label><label class="field"><span>Telefone</span><input name="phone" required value="${esc(state.company.phone)}" /></label><label class="field"><span>E-mail</span><input name="email" type="email" required value="${esc(state.company.email)}" /></label><label class="field field-span-2"><span>Endereço completo</span><input name="address" required value="${esc(state.company.address)}" /></label><label class="field"><span>Cidade</span><input name="city" required value="${esc(state.company.city)}" /></label><label class="field"><span>UF</span><input name="state" required maxlength="2" value="${esc(state.company.state)}" /></label><label class="field"><span>CEP</span><input name="zip" required value="${esc(state.company.zip)}" /></label><label class="field"><span>Regime tributário</span><select name="taxRegime"><option ${state.company.taxRegime === 'Simples Nacional' ? 'selected' : ''}>Simples Nacional</option><option ${state.company.taxRegime === 'Lucro Presumido' ? 'selected' : ''}>Lucro Presumido</option><option ${state.company.taxRegime === 'Lucro Real' ? 'selected' : ''}>Lucro Real</option><option ${state.company.taxRegime === 'MEI' ? 'selected' : ''}>MEI</option></select></label></div><div class="company-output-preview"><span class="eyebrow">Cabeçalho dos documentos</span><strong>${esc(state.company.tradeName || 'Nome da empresa')}</strong><small>${esc(state.company.legalName || 'Razão social')} • ${esc(state.company.document || 'CNPJ')} • ${esc(state.company.phone || 'Telefone')}</small><small>${esc(state.company.address || 'Endereço')}</small></div><div class="modal-footer"><button type="submit" class="button button-primary">${icon('check')} Salvar dados da empresa</button></div></form></section>`;
  const users = `<section class="panel table-panel" style="margin-top:0">${panelHeader('Acessos da equipe', 'Cada login possui permissões próprias dentro do mesmo sistema.', '<button class="button button-primary" data-action="new-user">'+icon('plus')+' Novo login</button>')}<div class="table-wrap"><table><thead><tr><th>Usuário</th><th>Login</th><th>Perfil</th><th>Módulos liberados</th><th>Status</th><th></th></tr></thead><tbody>${state.users.map((user) => `<tr><td><div class="cell-primary"><span class="user-row-avatar">${initials(user.name)}</span><div>${esc(user.name)}<span class="cell-secondary">ID ${String(user.id).padStart(3, '0')}</span></div></div></td><td>${esc(user.login)}</td><td><span class="role-label">${esc(user.role)}<small>${user.admin ? 'Acesso administrativo total' : 'Permissões personalizadas'}</small></span></td><td><div class="permission-list">${user.admin ? '<span class="permission-chip admin">Todos os módulos</span>' : user.permissions.map((permission) => `<span class="permission-chip">${esc(permissionLabel(permission))}</span>`).join('')}</div></td><td>${statusPill(user.active === false ? 'late' : 'done', user.active === false ? 'Desativado' : 'Ativo')}</td><td>${user.active === false ? `<button class="button button-ghost compact-button" data-reactivate-user="${user.id}">Reativar</button>` : `<button class="button button-ghost compact-button" data-edit-user="${user.id}">Editar</button> ${!user.admin ? `<button class="button button-ghost compact-button" data-reset-password-user="${user.id}">Redefinir senha</button> <button class="button button-danger compact-button" data-deactivate-user="${user.id}">Desativar</button>` : ''}`}</td></tr>`).join('')}</tbody></table></div></section>`;
  const mechanics = `<section class="panel table-panel" style="margin-top:0">${panelHeader('Equipe mecânica', 'Marque quais usuários podem ser indicados como responsáveis técnicos nas OS.')}<div class="mechanic-list">${state.users.map((user) => `<div class="mechanic-row"><div class="cell-primary"><span class="user-row-avatar">${initials(user.name)}</span><div><strong>${esc(user.name)}</strong><span class="cell-secondary">${esc(user.role)} • ${esc(user.login)}</span></div></div><label class="mechanic-toggle"><input type="checkbox" data-toggle-mechanic="${user.id}" ${user.isMechanic ? 'checked' : ''} ${user.admin || !state.currentUser?.admin ? 'disabled' : ''} /><span>${user.isMechanic ? 'Mecânico habilitado' : 'Não é mecânico'}</span></label></div>`).join('')}</div><div class="access-note">${icon('wrench')}<span>Somente usuários marcados como mecânicos aparecerão na seleção de responsável das novas OS e vendas.</span></div></section>`;
  const data = `<section class="data-settings-grid"><article class="panel">${panelHeader('Importar e exportar dados', 'Formatos previstos para migração e backup local.')}<div class="data-actions"><button class="quick-action" data-action="export-sqlite">${icon('database')} Exportar banco SQLite <span>→</span></button><button class="quick-action" data-action="export-csv">${icon('receipt')} Exportar tabelas CSV <span>→</span></button><button class="quick-action" data-action="export-json">${icon('clipboard')} Exportar estrutura JSON <span>→</span></button><button class="quick-action" data-action="import-data">${icon('arrow')} Importar SQLite, CSV ou JSON <span>→</span></button><input id="import-data-file" type="file" accept=".sqlite,.db,.csv,.json,application/json,text/csv" hidden /></div><div class="access-note">${icon('database')}<span>O fluxo definitivo usará o banco SQLite local. CSV e JSON ficam disponíveis para intercâmbio de tabelas e migração.</span></div></article><article class="panel danger-panel">${panelHeader('Limpeza completa do sistema', 'Apaga os dados operacionais para iniciar um novo cadastro.')}<p>Remove clientes, veículos, ordens, estoque, serviços cadastrados e usuários não administradores. O login administrador permanece para permitir a configuração inicial.</p><button class="button button-danger" data-action="clear-data">${icon('alert')} Limpar todos os dados</button></article></section>`;
  const sessions = `<section class="panel table-panel">${panelHeader('Sessões persistentes', 'Tokens ativos, dispositivo, origem e expiração.')}<div class="table-wrap"><table><thead><tr><th>Usuário</th><th>Origem</th><th>Criada em</th><th>Última atividade</th><th>Status</th><th></th></tr></thead><tbody>${state.sessions.length ? state.sessions.map((item) => `<tr><td><strong>${esc(item.name || item.login)}</strong><span class="cell-secondary">${esc(item.login)}</span></td><td>${esc(item.ip_address || '—')}<span class="cell-secondary">${esc(item.user_agent || '—')}</span></td><td>${esc(item.created_at)}</td><td>${esc(item.last_seen_at)}</td><td>${item.revoked_at ? statusPill('late', 'Revogada') : statusPill('done', 'Ativa')}</td><td>${!item.revoked_at ? `<button class="button button-danger compact-button" data-revoke-session="${esc(item.id)}">Revogar</button>` : ''}</td></tr>`).join('') : '<tr><td colspan="6">Nenhuma sessão persistente encontrada.</td></tr>'}</tbody></table></div></section>`;
  const audit = `<section class="panel table-panel">${panelHeader('Eventos de auditoria', 'Ações de autenticação, usuários e operações protegidas.')}<div class="table-wrap"><table><thead><tr><th>Data</th><th>Usuário</th><th>Ação</th><th>Entidade</th><th>Detalhe</th></tr></thead><tbody>${state.auditLogs.length ? state.auditLogs.map((item) => `<tr><td>${esc(item.created_at)}</td><td>${esc(item.user_name || 'Usuário removido')}</td><td><span class="permission-chip">${esc(item.action)}</span></td><td>${esc(item.entity || '—')}</td><td>${esc(item.detail || '—')}</td></tr>`).join('') : '<tr><td colspan="5">Nenhum evento registrado.</td></tr>'}</tbody></table></div></section>`;
  const content = state.settingsTab === 'company' ? company : state.settingsTab === 'users' ? users : state.settingsTab === 'mechanics' ? mechanics : state.settingsTab === 'sessions' ? sessions : state.settingsTab === 'audit' ? audit : data;
  return `${pageHeader('Sistema', 'Configurações', 'Cadastre a empresa, controle mecânicos e administre os dados locais.')} ${tabs}${content}`;
}
function renderBackup() { return `${pageHeader('Sistema', 'Backup local', 'Proteja os dados da oficina com cópias simples e restauráveis.', '<button class="button button-primary" data-action="backup">'+icon('database')+' Fazer backup agora</button>')}<section class="split-layout"><article class="panel">${panelHeader('Status do banco local', 'O SQLite ficará armazenado neste computador quando o backend for conectado.')}<div class="offline-status" style="padding:9px 0 17px"><span class="status-pulse"></span><div><strong style="font-size:12px">Banco local protegido</strong><small style="font-size:10px">Última sincronização: hoje às 08:14</small></div></div><div class="progress-list"><div class="progress-line"><span>Uso do armazenamento</span><div class="progress-track"><div class="progress-fill cyan" style="width:28%"></div></div><b>28%</b></div></div></article><article class="panel">${panelHeader('Histórico de backups')}<div class="alert-list"><div class="alert-item"><div class="alert-icon" style="background:var(--green-soft);color:var(--green)">${icon('check')}</div><div class="alert-copy"><strong>backup-2026-11-05-0814.db</strong><span>Hoje • 2,4 MB</span></div><button class="text-link" data-action="show-toast">Restaurar</button></div><div class="alert-item"><div class="alert-icon" style="background:rgba(139,215,245,.1);color:var(--cyan)">${icon('database')}</div><div class="alert-copy"><strong>backup-2026-11-04-1810.db</strong><span>Ontem • 2,3 MB</span></div><button class="text-link" data-action="show-toast">Restaurar</button></div></div></article></section>`; }

function renderGeneric(view) { const [section, title] = titles[view]; return `${pageHeader(section, title, 'Módulo disponível para integração com o banco local.')}<div class="empty-state"><div><div class="empty-state-icon" style="margin-left:auto;margin-right:auto">${icon('settings')}</div><h3>Área em construção</h3><p>Esta tela será liberada quando o fluxo operacional correspondente estiver conectado ao SQLite.</p></div></div>`; }

function renderView() {
  if (!state.authenticated || !state.currentUser) return;
  if (!canAccess(state.view)) state.view = 'dashboard';
  const views = { dashboard: renderDashboard, orders: renderOrders, customers: renderCustomers, sales: renderSales, inventory: renderInventory, services: renderServices, schedule: renderSchedule, diagnostics: renderDiagnostics, finance: renderFinance, reports: renderReports, settings: renderSettings, backup: renderBackup };
  document.getElementById('view').innerHTML = (views[state.view] || (() => renderGeneric(state.view)))();
  const [section, current] = titles[state.view] || titles.dashboard;
  document.getElementById('breadcrumb-section').textContent = section;
  document.getElementById('breadcrumb-current').textContent = current;
  document.querySelectorAll('.nav-item').forEach((item) => item.classList.toggle('active', item.dataset.view === state.view));
  updateSessionUI();
  renderIcons();
  queuePersist();
  if (state.view === 'finance' && backendOnline && !state.financeSummary) loadFinanceData();
  if (state.view === 'finance' && state.financeTab === 'report' && backendOnline && !state.financeReport) loadFinanceReport();
  if (state.view === 'inventory' && backendOnline && !state.inventoryMovementsLoaded) loadInventoryMovements();
  if (state.view === 'inventory' && state.inventoryReportOpen && backendOnline && !state.inventoryReport) loadInventoryReport();
  if (state.view === 'reports' && backendOnline && !state.operationsMetrics) loadOperationsMetrics();
  if (state.view === 'settings' && ['sessions', 'audit'].includes(state.settingsTab) && backendOnline && state.securityLoadedTab !== state.settingsTab) loadSecurityAdministration();
}

async function printOrder(id) {
  let order = state.selectedOrder?.id === id ? state.selectedOrder : state.orders.find((item) => item.id === id);
  if (!order) return;
  let inspection = state.selectedOrder?.id === id ? state.selectedInspection : { checklists: [], diagnostics: [], attachments: [] };
  if (backendOnline && apiToken && !order.legacy && !order.items) {
    try {
      const [orderResult, inspectionResult] = await Promise.all([apiRequest(`/work-orders/${encodeURIComponent(id)}`), apiRequest(`/work-orders/${encodeURIComponent(id)}/inspection`)]);
      order = orderResult.item;
      inspection = inspectionResult.inspection || inspection;
    } catch (error) { showToast(`Não foi possível carregar a OS para impressão: ${error.message}`, 'error'); return; }
  }
  const company = state.company;
  const items = Array.isArray(order.items) && order.items.length ? order.items : [{ description: order.service || 'Serviço registrado', item_type: 'service', quantity: 1, unit: 'un.', unit_price: Number(order.total || 0), total: Number(order.total || 0), status: 'planned' }];
  const authorizations = new Map((order.item_authorizations || []).map((item) => [String(item.work_order_item_id), item]));
  const itemRows = items.map((item) => {
    const authorization = authorizations.get(String(item.id));
    const decision = authorization?.decision || (order.requires_approval ? 'pending' : 'approved');
    const decisionLabel = decision === 'approved' ? 'Autorizado' : decision === 'rejected' ? 'Recusado' : 'Pendente';
    return `<tr><td><strong>${esc(item.description || item.name || 'Item')}</strong><br><small>${esc(item.stock_item_code || item.catalog_service_id || '')}</small></td><td>${esc(item.item_type === 'product' ? 'Peça' : item.item_type === 'labor' ? 'Mão de obra' : 'Serviço')}</td><td class="print-align-right">${Number(item.quantity || 0)} ${esc(item.unit || 'un.')}</td><td class="print-align-right">${money(item.unit_price || 0)}</td><td>${decisionLabel}</td><td class="print-align-right">${money(item.total || 0)}</td></tr>`;
  }).join('');
  const diagnosis = inspection.diagnostics?.[0];
  const checklist = (inspection.checklists || []).filter((item) => item.checklist_type === 'intake' || item.checklist_type === 'delivery');
  const checklistRows = checklist.map((item) => `<tr><td>${esc(item.item_label)}</td><td>${esc(item.checklist_type === 'intake' ? 'Entrada' : 'Saída')}</td><td>${esc(item.result)}</td><td>${esc(item.notes || '')}</td></tr>`).join('');
  const conditionRows = `<tr><td>Entrada</td><td>${esc(order.odometer_in ?? '—')}</td><td>${esc(order.fuel_level_in || '—')}</td><td>${esc(order.initial_observation || '—')}</td></tr><tr><td>Saída</td><td>${esc(order.odometer_out ?? '—')}</td><td>${esc(order.fuel_level_out || '—')}</td><td>${esc(order.final_observation || '—')}</td></tr>`;
  const printRoot = document.getElementById('print-root');
  printRoot.innerHTML = `<div class="print-document"><header class="print-header"><div><div class="print-brand">Auto<span>Car</span></div><div class="print-brand-subtitle">SISTEMA INTEGRADO</div></div><div class="print-company"><strong>${esc(company.tradeName || 'Empresa prestadora')}</strong><span>${esc(company.legalName || '')}</span><span>${esc(company.document || '')} • ${esc(company.phone || '')}</span><span>${esc(company.address || '')}</span></div></header><div class="print-title-row"><div><span class="print-eyebrow">Documento operacional</span><h1>Ordem de Serviço</h1></div><strong class="print-number">${esc(order.id)}</strong></div><section class="print-meta-grid"><div><span>Cliente</span><strong>${esc(order.customer_name || order.customer || 'Não informado')}</strong></div><div><span>Veículo</span><strong>${esc(order.vehicle || 'Não informado')}</strong></div><div><span>Placa</span><strong>${esc(order.plate || 'Não informada')}</strong></div><div><span>Mecânico responsável</span><strong>${esc(order.technician || order.mechanic_name || 'Não definido')}</strong></div><div><span>Status</span><strong>${esc(orderStatusLabels[order.status] || order.statusLabel || order.status || '—')}</strong></div><div><span>Previsão de entrega</span><strong>${esc(order.delivery || order.expected_delivery_at || 'A definir')}</strong></div></section><section class="print-services"><div class="print-section-heading"><h2>Itens autorizados e executados</h2><span>Itens reais persistidos na OS</span></div><table><thead><tr><th>Descrição</th><th>Tipo</th><th class="print-align-right">Qtd.</th><th class="print-align-right">Unitário</th><th>Autorização</th><th class="print-align-right">Total</th></tr></thead><tbody>${itemRows}</tbody></table><div class="print-total"><span>Subtotal ${money(order.subtotal || order.total || 0)} • Descontos -${money(order.discount_total || 0)}</span><strong>${money(order.total || 0)}</strong></div></section><section class="print-services"><div class="print-section-heading"><h2>Inspeção do veículo</h2><span>Condição registrada na entrada e na entrega</span></div><table><thead><tr><th>Fase</th><th>Quilometragem</th><th>Combustível</th><th>Avarias / observações</th></tr></thead><tbody>${conditionRows}</tbody></table></section>${checklistRows ? `<section class="print-services"><div class="print-section-heading"><h2>Checklists</h2><span>Conferência auditada</span></div><table><thead><tr><th>Item</th><th>Fase</th><th>Resultado</th><th>Observações</th></tr></thead><tbody>${checklistRows}</tbody></table></section>` : ''}${diagnosis ? `<section class="print-notes"><h2>Diagnóstico técnico</h2><p><strong>Reclamação:</strong> ${esc(diagnosis.complaint || '—')}</p><p><strong>Constatações:</strong> ${esc(diagnosis.findings || '—')}</p><p><strong>Causa:</strong> ${esc(diagnosis.cause || '—')}</p><p><strong>Solução:</strong> ${esc(diagnosis.solution || '—')}</p><p><strong>Recomendações:</strong> ${esc(diagnosis.recommendations || '—')}</p></section>` : ''}<section class="print-notes"><h2>Autorização e aceite</h2><p>O cliente declara ter recebido as informações desta Ordem de Serviço e autoriza somente os itens identificados como autorizados. Itens pendentes ou recusados não devem ser executados.</p><div class="print-lines"><div>Assinatura do cliente</div><div>Data da autorização</div><div>Responsável pela oficina</div></div></section><footer class="print-footer"><span>${esc(company.tradeName || 'Empresa prestadora')} • ${esc(company.document || '')}</span><span>Emitido em ${new Date().toLocaleString('pt-BR')}</span></footer></div>`;
  beginDocumentPrint(printRoot);
}
function beginDocumentPrint(printRoot) {
  document.body.classList.add('is-printing');
  printRoot.setAttribute('aria-hidden', 'false');
  const cleanup = () => { document.body.classList.remove('is-printing'); printRoot.setAttribute('aria-hidden', 'true'); printRoot.innerHTML = ''; window.removeEventListener('afterprint', cleanup); };
  window.addEventListener('afterprint', cleanup);
  window.print();
}

function printPhysicalCount(session) {
  const company = state.company;
  const rows = session.items.map((item) => `<tr><td><strong>${esc(item.item_name || item.name)}</strong><br><small>${esc(item.item_code || item.code)}</small></td><td class="print-align-right">${Number(item.previous_stock ?? item.previous)} ${esc(item.unit || '')}</td><td class="print-align-right">${Number(item.counted)} ${esc(item.unit || '')}</td><td class="print-align-right">${Number(item.variance) > 0 ? '+' : ''}${Number(item.variance)} ${esc(item.unit || '')}</td><td class="print-align-right">${money(item.value_variance ?? item.valueVariance ?? 0)}</td></tr>`).join('');
  const printRoot = document.getElementById('print-root');
  printRoot.innerHTML = `<div class="print-document"><header class="print-header"><div><div class="print-brand">Auto<span>Car</span></div><div class="print-brand-subtitle">SISTEMA INTEGRADO</div></div><div class="print-company"><strong>${esc(company.tradeName || 'Empresa prestadora')}</strong><span>${esc(company.legalName || '')}</span><span>${esc(company.document || '')} • ${esc(company.phone || '')}</span><span>${esc(company.address || '')}</span></div></header><div class="print-title-row"><div><span class="print-eyebrow">Controle de estoque</span><h1>Conferência de Inventário Físico</h1></div><strong class="print-number">${esc(session.sessionId)}</strong></div><section class="print-meta-grid"><div><span>Data e hora</span><strong>${esc(new Date(session.createdAt).toLocaleString('pt-BR'))}</strong></div><div><span>Responsável</span><strong>${esc(session.actorName || state.currentUser?.name || 'Não informado')}</strong></div><div><span>Motivo</span><strong>${esc(session.reason || 'Inventário físico')}</strong></div><div><span>Itens conferidos</span><strong>${Number(session.checked)}</strong></div><div><span>Diferenças positivas</span><strong>+${Number(session.positiveVariance || 0)} un. • ${money(session.positiveValue || 0)}</strong></div><div><span>Diferenças negativas</span><strong>-${Number(session.negativeVariance || 0)} un. • ${money(session.negativeValue || 0)}</strong></div></section><section class="print-services"><div class="print-section-heading"><h2>Resultado por item</h2><span>Estoque antes, contagem e diferença</span></div><table><thead><tr><th>Produto / código</th><th class="print-align-right">Saldo registrado</th><th class="print-align-right">Contagem</th><th class="print-align-right">Divergência</th><th class="print-align-right">Valor da diferença</th></tr></thead><tbody>${rows || '<tr><td colspan="5">Nenhum item informado.</td></tr>'}</tbody></table><div class="print-total"><span>Impacto líquido em valor</span><strong>${money(session.totalValueVariance || 0)}</strong></div></section><section class="print-notes"><div class="print-lines"><div>Assinatura do responsável</div><div>Conferência aprovada por</div></div></section><footer class="print-footer"><span>${esc(company.tradeName || 'Empresa prestadora')} • ${esc(company.document || '')}</span><span>Emitido em ${esc(new Date().toLocaleString('pt-BR'))}</span></footer></div>`;
  beginDocumentPrint(printRoot);
}

function printSaleReceipt(receipt) {
  const sale = receipt.sale || {};
  const customer = receipt.customer || {};
  const company = state.company;
  const itemRows = (receipt.items || []).map((item) => `<tr><td>${esc(item.description)}<br><small>${esc(item.item_code || '')}</small></td><td class="print-align-right">${Number(item.quantity)} ${esc(item.unit || '')}</td><td class="print-align-right">${money(item.unit_price)}</td><td class="print-align-right">${money(item.total)}</td></tr>`).join('');
  const installmentRows = (receipt.installments || []).map((item) => `<tr><td>${Number(item.installment_number)}/${Number(item.total_installments)}</td><td>${esc(item.due_date || '')}</td><td>${esc(item.payment_method || sale.payment_method || '')}</td><td>${esc(item.status || 'pending')}</td><td class="print-align-right">${money(item.amount)}</td></tr>`).join('');
  const printRoot = document.getElementById('print-root');
  printRoot.innerHTML = `<div class="print-document"><header class="print-header"><div><div class="print-brand">Auto<span>Car</span></div><div class="print-brand-subtitle">SISTEMA INTEGRADO</div></div><div class="print-company"><strong>${esc(company.tradeName || 'Empresa prestadora')}</strong><span>${esc(company.legalName || '')}</span><span>${esc(company.document || '')} • ${esc(company.phone || '')}</span><span>${esc(company.address || '')}</span></div></header><div class="print-title-row"><div><span class="print-eyebrow">Comprovante pós-venda</span><h1>Comprovante de Venda</h1></div><strong class="print-number">${esc(sale.id || '')}</strong></div><section class="print-meta-grid"><div><span>Cliente</span><strong>${esc(sale.customer_name || customer.name || 'Consumidor')}</strong></div><div><span>Documento / contato</span><strong>${esc(customer.cpf || '—')} • ${esc(customer.phone || '—')}</strong></div><div><span>Vendedor</span><strong>${esc(sale.seller_name || 'Não informado')}</strong></div><div><span>Data e horário</span><strong>${esc(sale.created_at ? new Date(sale.created_at).toLocaleString('pt-BR') : '')}</strong></div><div><span>Status</span><strong>${esc(sale.status || '')}</strong></div><div><span>Forma de pagamento</span><strong>${esc(sale.payment_method || 'Não informada')}</strong></div></section><section class="print-services"><div class="print-section-heading"><h2>Produtos e serviços</h2><span>Venda ${esc(sale.id || '')}</span></div><table><thead><tr><th>Item</th><th class="print-align-right">Qtd.</th><th class="print-align-right">Preço unitário</th><th class="print-align-right">Total</th></tr></thead><tbody>${itemRows || '<tr><td colspan="4">Nenhum item registrado.</td></tr>'}</tbody></table><div class="print-total"><span>Subtotal ${money(receipt.subtotal)} • Descontos -${money(receipt.discount)}</span><strong>${money(receipt.total)}</strong></div></section>${installmentRows ? `<section class="print-services"><div class="print-section-heading"><h2>Parcelas a receber</h2><span>Vencimentos e situação</span></div><table><thead><tr><th>Parcela</th><th>Vencimento</th><th>Forma</th><th>Status</th><th class="print-align-right">Valor</th></tr></thead><tbody>${installmentRows}</tbody></table></section>` : ''}<section class="print-meta-grid"><div><span>Valor recebido</span><strong>${money(receipt.received)}</strong></div><div><span>Troco</span><strong>${money(receipt.change)}</strong></div><div><span>Saldo pendente</span><strong>${money(receipt.balance)}</strong></div></section><footer class="print-footer"><span>${esc(company.tradeName || 'Empresa prestadora')} • ${esc(company.document || '')}</span><span>Documento vinculado ao registro ${esc(sale.id || '')}</span></footer></div>`;
  beginDocumentPrint(printRoot);
}

function showToast(message, type = 'success') { const toast = document.createElement('div'); toast.className = `toast ${type}`; toast.innerHTML = `${icon(type === 'success' ? 'check' : 'alert')}<span>${esc(message)}</span>`; document.getElementById('toast-region').appendChild(toast); setTimeout(() => toast.remove(), 3400); }
function mechanicOptions(selected = '') { const mechanics = state.users.filter((user) => user.isMechanic); return `<option value="">Não definido</option>${mechanics.map((user) => `<option value="${user.id}" ${String(user.id) === String(selected) ? 'selected' : ''}>${esc(user.name)}</option>`).join('')}`; }
function openModal() { const clientSelect = document.getElementById('order-client'); const vehicleSelect = document.getElementById('order-vehicle'); clientSelect.innerHTML = state.clients.map((client) => `<option value="${client.id}">${esc(client.name)}</option>`).join(''); const selectedClient = state.clients.find((client) => client.id === Number(state.saleClientId)) || state.clients[0]; if (!selectedClient) { showToast('Cadastre um cliente e veículo antes de abrir uma OS.', 'error'); return; } clientSelect.value = selectedClient.id; vehicleSelect.innerHTML = selectedClient.vehicles.map((vehicle) => `<option value="${vehicle.id}">${esc(vehicle.plate)} • ${esc(vehicle.brand)} ${esc(vehicle.model)}</option>`).join(''); document.getElementById('order-mechanic').innerHTML = mechanicOptions(); const modal = document.getElementById('modal-backdrop'); modal.classList.add('is-open'); modal.setAttribute('aria-hidden', 'false'); }
function closeModal() { const modal = document.getElementById('modal-backdrop'); modal.classList.remove('is-open'); modal.setAttribute('aria-hidden', 'true'); }
function completeOrder(id) { const order = state.orders.find((item) => item.id === id); if (!order) return; order.status = 'done'; order.statusLabel = 'Pronto para entrega'; renderView(); showToast(`${id} marcada como pronta para entrega.`); }
function openUserModal() {
  const grid = document.getElementById('permission-grid');
  grid.innerHTML = moduleCatalog.map((module) => `<label class="permission-option"><input type="checkbox" name="permission" value="${module.id}" /><span>${icon(module.icon)}${module.label}</span></label>`).join('');
  const modal = document.getElementById('user-modal-backdrop');
  modal.classList.add('is-open');
  modal.setAttribute('aria-hidden', 'false');
  document.getElementById('select-all-permissions').checked = false;
  setTimeout(() => modal.querySelector('input[name="name"]')?.focus(), 50);
  renderIcons();
}
function openEditUserModal(userId) {
  const user = state.users.find((item) => String(item.id) === String(userId));
  if (!user) return;
  openUserModal();
  state.editingUserId = user.id;
  const form = document.getElementById('new-user-form');
  form.elements.name.value = user.name || '';
  form.elements.login.value = user.login || '';
  form.elements.password.value = '';
  form.elements.password.placeholder = 'Deixe vazio para manter a senha atual';
  const roleMap = { 'Recepção': 'reception', 'Técnico': 'technician', 'Financeiro': 'finance', 'Gestor': 'manager', 'Administrador': 'admin' };
  document.getElementById('user-role').value = user.admin ? 'admin' : (roleMap[user.role] || 'reception');
  document.querySelectorAll('#permission-grid input[name="permission"]').forEach((input) => { input.checked = user.admin || (user.permissions || []).includes(input.value); });
  syncPermissionSelection();
  document.getElementById('user-modal-title').textContent = 'Editar usuário';
  document.getElementById('user-submit-button').innerHTML = '<span data-icon="check"></span> Salvar alterações';
  renderIcons();
}
function closeUserModal() { state.editingUserId = null; const modal = document.getElementById('user-modal-backdrop'); modal.classList.remove('is-open'); modal.setAttribute('aria-hidden', 'true'); }
function openPasswordModal(required = false) {
  const modal = document.getElementById('password-modal-backdrop');
  const form = document.getElementById('password-form'); form.reset();
  modal.dataset.required = required ? 'true' : 'false';
  document.getElementById('password-modal-eyebrow').textContent = required ? 'Ação necessária' : 'Acesso seguro';
  document.getElementById('password-modal-title').textContent = required ? 'Atualize sua senha' : 'Trocar senha';
  document.getElementById('password-modal-description').textContent = required ? 'Por segurança, você precisa definir uma nova senha antes de continuar usando o sistema.' : 'Informe sua senha atual e escolha uma nova senha.';
  document.getElementById('current-password-field').style.display = required ? 'none' : '';
  document.querySelector('#current-password-field input').required = !required;
  document.getElementById('password-cancel-button').style.display = required ? 'none' : '';
  document.getElementById('password-modal-close').style.display = required ? 'none' : '';
  document.getElementById('password-logout-button').style.display = required ? '' : 'none';
  document.getElementById('password-form-error').textContent = '';
  modal.classList.add('is-open'); modal.setAttribute('aria-hidden', 'false');
  setTimeout(() => modal.querySelector('input:not([type="hidden"])')?.focus(), 50);
}
function closePasswordModal() { const modal = document.getElementById('password-modal-backdrop'); if (modal.dataset.required === 'true') return; modal.classList.remove('is-open'); modal.setAttribute('aria-hidden', 'true'); }
function openResetPasswordModal(userId) {
  if (!state.currentUser?.admin) { showToast('Apenas administradores podem redefinir senhas.', 'error'); return; }
  const user = state.users.find((item) => String(item.id) === String(userId)); if (!user) return;
  state.passwordResetUserId = Number(userId); document.getElementById('reset-password-form').reset();
  document.getElementById('reset-password-description').textContent = `Defina uma senha temporária para ${user.name}. O usuário deverá trocá-la no próximo login.`;
  document.getElementById('reset-password-form-error').textContent = '';
  const modal = document.getElementById('reset-password-modal-backdrop'); modal.classList.add('is-open'); modal.setAttribute('aria-hidden', 'false');
  setTimeout(() => modal.querySelector('input')?.focus(), 50);
}
function closeResetPasswordModal() { const modal = document.getElementById('reset-password-modal-backdrop'); modal.classList.remove('is-open'); modal.setAttribute('aria-hidden', 'true'); state.passwordResetUserId = null; }
function openStockModal() {
  document.getElementById('stock-unit-select').innerHTML = state.units.map((unit) => `<option value="${esc(unit)}">${esc(unit)}</option>`).join('');
  const modal = document.getElementById('stock-modal-backdrop');
  modal.classList.add('is-open');
  modal.setAttribute('aria-hidden', 'false');
  setTimeout(() => modal.querySelector('input[name="name"]')?.focus(), 50);
}
function closeStockModal() { const modal = document.getElementById('stock-modal-backdrop'); modal.classList.remove('is-open'); modal.setAttribute('aria-hidden', 'true'); }
function openCustomerModal() { const modal = document.getElementById('customer-modal-backdrop'); modal.classList.add('is-open'); modal.setAttribute('aria-hidden', 'false'); setTimeout(() => modal.querySelector('input[name="name"]')?.focus(), 50); }
function closeCustomerModal() { const modal = document.getElementById('customer-modal-backdrop'); modal.classList.remove('is-open'); modal.setAttribute('aria-hidden', 'true'); }
function openVehicleModal() { const client = state.clients.find((item) => item.id === Number(state.saleClientId)) || state.clients[0]; if (!client) { showToast('Cadastre um cliente antes de vincular um veículo.', 'error'); return; } state.saleClientId = client.id; document.getElementById('vehicle-client-name').textContent = client.name; const modal = document.getElementById('vehicle-modal-backdrop'); modal.classList.add('is-open'); modal.setAttribute('aria-hidden', 'false'); setTimeout(() => modal.querySelector('input[name="plate"]')?.focus(), 50); }
function closeVehicleModal() { const modal = document.getElementById('vehicle-modal-backdrop'); modal.classList.remove('is-open'); modal.setAttribute('aria-hidden', 'true'); }
function catalogItemById(id) { const service = serviceCatalog.find((item) => item.id === id); if (service) return service; const product = state.inventory.find((item) => `prod-${item.code}` === id); return product ? { id, kind: 'product', name: product.name, code: product.code, category: 'Produto', price: product.price, unit: product.unit } : null; }
function addSaleItem(id) { const item = catalogItemById(id); if (!item) return; const existing = state.saleCart.find((entry) => entry.id === id); if (existing) existing.quantity += 1; else state.saleCart.push({ ...item, quantity: 1, discount: 0 }); renderView(); showToast(`${item.name} adicionado à venda.`); }
async function finalizeDirectSale() {
  if (!state.saleCart.length) return;
  if (!backendOnline) { showToast('O backend SQLite precisa estar ativo para gravar a venda.', 'error'); return; }
  const total = state.saleCart.reduce((sum, item) => sum + Math.max(0, item.price - (item.discount || 0)) * item.quantity, 0);
  const seller = state.users.find((user) => user.id === Number(state.saleSellerId)) || state.currentUser;
  try {
    const result = await financeRequest('/finance/sales', { method: 'POST', body: { saleType: 'direct', clientId: state.saleClientId, customer: state.clients.find((client) => client.id === Number(state.saleClientId))?.name, total, received: Number(state.saleReceived || 0), sellerId: seller?.id, mechanicId: state.saleMechanicId, commissionRate: seller?.commissionRate || 3, description: `Venda direta para ${state.clients.find((client) => client.id === Number(state.saleClientId))?.name || 'cliente'}`, dueDate: new Date().toISOString().slice(0, 10), paymentMethod: state.salePaymentMethod, installments: state.saleInstallments, items: state.saleCart.map((item) => ({ kind: item.kind, code: item.code, name: item.name, quantity: item.quantity, price: item.price, discount: item.discount || 0, unit: item.unit || '' })) } });
    state.lastSaleId = result.item.id;
    localStorage.setItem('autocar-last-sale-id', state.lastSaleId);
    state.saleCart = []; state.saleReceived = 0; renderView();
    showToast(`Venda ${result.item.id} gravada; comprovante pronto para impressão.`);
    printSaleReceipt(result.receipt);
  } catch (error) { showToast(error.message, 'error'); }
}

async function reprintLastSale() {
  if (!state.lastSaleId) return;
  try { const result = await financeRequest(`/finance/sales/${encodeURIComponent(state.lastSaleId)}`); printSaleReceipt(result.receipt); }
  catch (error) { showToast(error.message, 'error'); }
}

function removeSaleItem(id) { state.saleCart = state.saleCart.filter((item) => item.id !== id); renderView(); }
async function generateOrderFromSale() { const client = state.clients.find((item) => item.id === Number(state.saleClientId)); const vehicle = client?.vehicles.find((item) => item.id === Number(state.saleVehicleId)); if (!client || !vehicle || !state.saleCart.length) { showToast('Selecione cliente, veículo e pelo menos um item.', 'error'); return; } if (!backendOnline) { showToast('O backend local precisa estar conectado para criar a OS.', 'error'); return; } try { const result = await apiRequest('/work-orders', { method: 'POST', body: { client_id: client.id, vehicle_id: vehicle.id, mechanic_id: state.saleMechanicId || null, status: 'waiting_approval', expected_delivery_at: null, customer_complaint: '', initial_observation: 'OS criada a partir da venda', items: state.saleCart.map((item) => ({ item_type: item.kind === 'product' ? 'product' : 'service', catalog_service_id: item.kind === 'service' ? item.id : null, stock_item_code: item.kind === 'product' ? item.code : null, description: item.name, quantity: item.quantity, unit: item.unit || 'un.', unit_price: item.price, unit_cost: item.cost || 0, discount: item.discount || 0 })) } }); state.saleCart = []; state.saleSearch = ''; state.selectedOrderId = result.item.id; state.selectedOrder = result.item; state.selectedInspection = { checklists: [], diagnostics: [], attachments: [] }; state.view = 'orders'; renderView(); showToast(`OS ${result.item.id} criada e persistida para ${client.name}.`); } catch (error) { showToast(error.message, 'error'); } }
function registerUnit() { const unit = window.prompt('Informe a nova unidade. Ex.: lata, tubo ou frasco'); if (!unit) return; const normalized = unit.trim().toLowerCase(); if (!normalized || state.units.includes(normalized)) { showToast('Essa unidade já está cadastrada ou é inválida.', 'error'); return; } state.units.push(normalized); renderView(); showToast(`Unidade ${normalized} adicionada ao catálogo.`); }
async function adjustInventory() { const code = window.prompt('Digite o código do item para ajustar o saldo'); if (!code) return; const item = state.inventory.find((entry) => entry.code.toLowerCase() === code.trim().toLowerCase()); if (!item) { showToast('Item não encontrado no inventário.', 'error'); return; } const quantity = window.prompt(`Novo saldo para ${item.name} (${item.unit})`, String(item.stock)); if (quantity === null || Number.isNaN(Number(quantity)) || Number(quantity) < 0) { showToast('Saldo inválido para o ajuste.', 'error'); return; } const reason = window.prompt('Motivo do ajuste', 'Inventário físico'); try { if (backendOnline) { await apiRequest('/inventory/adjust', { method: 'POST', body: { code: item.code, newStock: Number(quantity), reason: reason || 'Inventário físico' } }); item.stock = Number(quantity); await loadInventoryMovements(); } else { item.stock = Number(quantity); renderView(); } showToast(`Inventário ajustado: ${item.name}.`); } catch (error) { showToast(error.message, 'error'); } }
async function editStockFrontend(code) { const item = state.inventory.find((entry) => entry.code.toUpperCase() === String(code).toUpperCase()); if (!item) return; const name = window.prompt('Nome do produto:', item.name); if (name === null) return; const category = window.prompt('Categoria:', item.category || ''); if (category === null) return; const price = window.prompt('Preço de venda:', String(item.price || 0)); if (price === null) return; const cost = window.prompt('Custo unitário:', String(item.cost || 0)); if (cost === null) return; const minimum = window.prompt('Estoque mínimo:', String(item.min || 0)); if (minimum === null) return; const maximum = window.prompt('Estoque máximo:', String(item.max || 0)); if (maximum === null) return; try { const result = await apiRequest(`/inventory/items/${encodeURIComponent(item.code)}`, { method: 'PUT', body: { name: name.trim(), category, brand: item.brand, price: Number(price), cost: Number(cost), min: Number(minimum), max: Number(maximum), unit: item.unit, location: item.location, supplier: item.supplier, photo: item.photo } }); const index = state.inventory.findIndex((entry) => entry.code === item.code); state.inventory[index] = { ...item, ...result.item, min: result.item.min_stock, max: result.item.max_stock }; renderView(); showToast('Produto atualizado no SQLite.'); } catch (error) { showToast(error.message, 'error'); } }
async function registerSupplier() { const name = window.prompt('Nome do fornecedor'); if (!name) return; const document = window.prompt('CNPJ do fornecedor', '00.000.000/0001-00') || 'Não informado'; const phone = window.prompt('Telefone', '(00) 0000-0000') || 'Não informado'; const category = window.prompt('Categoria principal', 'Peças') || 'Geral'; try { if (!backendOnline) throw new Error('O backend local precisa estar conectado para cadastrar fornecedores.'); const result = await apiRequest('/suppliers', { method: 'POST', body: { name: name.trim(), document, phone, category } }); state.suppliers.push(result.item); renderView(); showToast(`Fornecedor ${name.trim()} cadastrado.`); } catch (error) { showToast(error.message, 'error'); } }
async function editSupplierFrontend(supplierId) { const supplier = state.suppliers.find((item) => Number(item.id) === supplierId); if (!supplier) return; const name = window.prompt('Nome do fornecedor:', supplier.name); if (name === null) return; const document = window.prompt('CNPJ do fornecedor:', supplier.document || ''); if (document === null) return; const phone = window.prompt('Telefone:', supplier.phone || ''); if (phone === null) return; const category = window.prompt('Categoria:', supplier.category || 'Geral'); if (category === null) return; try { const result = await apiRequest(`/suppliers/${supplierId}`, { method: 'PUT', body: { name: name.trim(), document, phone, category } }); const index = state.suppliers.findIndex((item) => Number(item.id) === supplierId); state.suppliers[index] = result.item; renderView(); showToast('Fornecedor atualizado no SQLite.'); } catch (error) { showToast(error.message, 'error'); } }
function snapshotData() { return { company: state.company, users: state.users, clients: state.clients, orders: state.orders, inventory: state.inventory, services: serviceCatalog, units: state.units, suppliers: state.suppliers, sales: state.sales || [], financeEntries: state.financeEntries || [] }; }
function downloadData(filename, content, type) { const blob = new Blob([content], { type }); const url = URL.createObjectURL(blob); const link = document.createElement('a'); link.href = url; link.download = filename; link.click(); URL.revokeObjectURL(url); }
function exportJson() { if (backendOnline) { apiRequest('/backup/json').then((data) => data instanceof Blob ? downloadData('autocar-backup.json', data, 'application/json') : null).catch(() => downloadData('autocar-backup.json', JSON.stringify(snapshotData(), null, 2), 'application/json')); } else downloadData('autocar-backup.json', JSON.stringify(snapshotData(), null, 2), 'application/json'); showToast('Backup JSON exportado.'); }
function exportCsv() { const rows = [['tipo', 'id', 'nome', 'codigo', 'categoria', 'quantidade', 'unidade', 'valor']]; state.inventory.forEach((item) => rows.push(['produto', '', item.name, item.code, item.category, item.stock, item.unit, item.price])); serviceCatalog.forEach((item) => rows.push(['servico', item.id, item.name, item.code, item.category, '', '', item.price])); const csv = rows.map((row) => row.map((cell) => `"${String(cell ?? '').replace(/"/g, '""')}"`).join(';')).join('\n'); downloadData('autocar-catalogo.csv', csv, 'text/csv;charset=utf-8'); showToast('Tabelas CSV exportadas.'); }
function exportSqlite() { if (!backendOnline) { showToast('Faça login com o backend local disponível para exportar o SQLite.', 'error'); return; } apiRequest('/backup/sqlite').then((blob) => { downloadData('autocar-backup.db', blob, 'application/vnd.sqlite3'); showToast('Banco SQLite exportado.'); }).catch((error) => showToast(error.message, 'error')); }
function importDataFile(file) { if (!file) return; const extension = file.name.split('.').pop().toLowerCase(); if ((extension === 'sqlite' || extension === 'db') && backendOnline) { file.arrayBuffer().then((buffer) => apiRequest('/backup/import', { method: 'POST', headers: { 'Content-Type': 'application/vnd.sqlite3' }, body: new Blob([buffer], { type: 'application/vnd.sqlite3' }) })).then((result) => { hydrateState(result.state); renderView(); showToast('Banco SQLite restaurado com sucesso.'); }).catch((error) => showToast(error.message, 'error')); return; } const reader = new FileReader(); reader.onload = () => { if (extension === 'json') { try { const data = JSON.parse(reader.result); if (backendOnline) apiRequest('/backup/import', { method: 'POST', body: data }).then((result) => { hydrateState(result.state); renderView(); showToast('Backup JSON restaurado.'); }).catch((error) => showToast(error.message, 'error')); else { hydrateState(data); renderView(); showToast('Backup JSON importado localmente.'); } } catch { showToast('JSON inválido ou incompatível.', 'error'); } } else { const rows = String(reader.result).trim().split(/\r?\n/).slice(1).map((line) => line.split(';').map((cell) => cell.replace(/^\"|\"$/g, '').replace(/\"\"/g, '\"'))); let imported = 0; rows.forEach((row) => { if (row[0] === 'produto' && row[2] && row[3]) { const existing = state.inventory.find((item) => item.code === row[3]); const item = { name: row[2], code: row[3], category: row[4] || 'Importados', stock: Number(row[5]) || 0, min: 0, max: Number(row[5]) || 0, unit: row[6] || 'un.', price: Number(row[7]) || 0, cost: 0, location: 'Importado', supplier: 'Importado' }; if (existing) Object.assign(existing, item); else state.inventory.push(item); imported += 1; } }); renderView(); showToast(`${imported} registros CSV importados.`); } }; reader.readAsText(file); }
function clearAllData() { if (!window.confirm('Esta ação apagará clientes, veículos, OS, estoque, serviços e usuários não administradores. Deseja continuar?')) return; if (backendOnline) { apiRequest('/admin/clear', { method: 'POST' }).then((result) => { hydrateState(result.state); state.currentUser = result.user || state.users.find((user) => user.admin); renderView(); showToast('Dados limpos no banco SQLite.'); }).catch((error) => showToast(error.message, 'error')); return; } const admin = state.users.find((user) => user.admin) || { id: 1, name: 'Administrador', login: 'admin@autocar.local', role: 'Administrador', admin: true, isMechanic: false, permissions: ['all'] }; state.users = [admin]; state.currentUser = admin; state.clients = []; state.orders = []; state.inventory = []; state.suppliers = []; state.units = ['un.', 'pc', 'jogo', 'par', 'kit', 'cx', 'm', 'cm', 'mm', 'ml', 'l', 'g', 'kg', 'rolo']; serviceCatalog.splice(0, serviceCatalog.length); state.company = { legalName: '', tradeName: '', document: '', phone: '', email: '', address: '', city: '', state: '', zip: '', taxRegime: 'Simples Nacional' }; state.settingsTab = 'company'; renderView(); showToast('Dados limpos. O sistema está pronto para um novo cadastro.'); }

async function settleFinanceAccount(id, kind) {
  const item = (state.financeData?.[kind === 'receivable' ? 'receivables' : 'payables'] || []).find((entry) => entry.id === id);
  if (!item) return;
  const amount = window.prompt(`Valor da baixa (saldo ${money(item.amount - (item.paid_amount || 0))}):`, String(item.amount - (item.paid_amount || 0)));
  if (amount === null) return;
  try { await financeRequest(`/finance/${kind === 'receivable' ? 'receivables' : 'payables'}/${encodeURIComponent(id)}`, { method: 'PUT', body: { paidAmount: Number(amount) } }); showToast('Conta baixada com sucesso.'); } catch (error) { showToast(error.message, 'error'); }
}

async function deactivateUser(userId) {
  const user = state.users.find((item) => String(item.id) === String(userId));
  if (!user || !window.confirm(`Desativar o acesso de ${user.name}? O histórico será preservado e o login deixará de funcionar.`)) return;
  try {
    if (!backendOnline) throw new Error('A desativação segura exige o backend conectado.');
    const result = await apiRequest(`/users/${encodeURIComponent(userId)}`, { method: 'DELETE' });
    const index = state.users.findIndex((item) => String(item.id) === String(userId));
    if (index >= 0) state.users[index] = result.item;
    renderView();
    showToast(`Acesso de ${user.name} desativado.`);
  } catch (error) { showToast(error.message, 'error'); }
}
async function reactivateUser(userId) {
  const user = state.users.find((item) => String(item.id) === String(userId));
  if (!user || !window.confirm(`Reativar o acesso de ${user.name}? O usuário poderá entrar com a senha cadastrada.`)) return;
  try {
    if (!backendOnline) throw new Error('A reativação segura exige o backend conectado.');
    const result = await apiRequest(`/users/${encodeURIComponent(userId)}/reactivate`, { method: 'POST' });
    const index = state.users.findIndex((item) => String(item.id) === String(userId));
    if (index >= 0) state.users[index] = result.item;
    renderView(); showToast(`Acesso de ${user.name} reativado.`);
  } catch (error) { showToast(error.message, 'error'); }
}

async function closeFinanceCash() {
  const summary = state.financeSummary?.register;
  if (!summary) return;
  const amount = window.prompt(`Saldo esperado ${money(summary.current_balance)}. Informe o saldo contado:`, String(summary.current_balance));
  if (amount === null) return;
  try { await financeRequest('/finance/cash/close', { method: 'POST', body: { closingBalance: Number(amount) } }); showToast('Caixa fechado e auditado.'); } catch (error) { showToast(error.message, 'error'); }
}

async function cancelSaleFrontend(saleId) {
  const reason = window.prompt('Informe o motivo do cancelamento da venda:', 'Cancelamento solicitado pelo cliente');
  if (!reason) return;
  try { const result = await financeRequest(`/finance/sales/${encodeURIComponent(saleId)}/cancel`, { method: 'POST', body: { reason, paymentMethod: 'Estorno' } }); showToast(`Venda cancelada. Estorno: ${money(result.refund || 0)}.`); } catch (error) { showToast(error.message, 'error'); }
}

function exportFinanceReport(format) {
  if (!state.financeReport) { showToast('Gere um relatório antes de exportar.', 'error'); return; }
  if (format === 'print') { printFinanceReport(); return; }
  if (format === 'json') downloadData('autocar-relatorio-financeiro.json', JSON.stringify(state.financeReport, null, 2), 'application/json');
  else {
    const rows = [['seção', 'data', 'tipo', 'categoria', 'entradas', 'saídas', 'resultado', 'receitas', 'despesas', 'valor']];
    state.financeReport.daily.forEach((item) => rows.push(['fluxo_diario', item.date, '', '', item.entries, item.exits, item.result, item.revenue, item.expense, '']));
    state.financeReport.categories.forEach((item) => rows.push(['categoria', '', item.kind, item.category, '', '', '', '', '', item.amount]));
    const csv = rows.map((row) => row.map((cell) => `"${String(cell ?? '').replace(/"/g, '""')}"`).join(';')).join('\n');
    downloadData('autocar-relatorio-financeiro.csv', csv, 'text/csv;charset=utf-8');
  }
  showToast(`Relatório financeiro exportado em ${format.toUpperCase()}.`);
}

function printFinanceReport() {
  const report = state.financeReport; const company = state.company; const printRoot = document.getElementById('print-root');
  const categoryRows = report.categories.map((item) => `<tr><td>${item.kind === 'income' ? 'Receita' : 'Despesa'}</td><td>${esc(item.category)}</td><td class="print-align-right">${money(item.amount)}</td></tr>`).join('');
  const dailyRows = report.daily.map((item) => `<tr><td>${financeDate(item.date)}</td><td class="print-align-right">${money(item.entries)}</td><td class="print-align-right">${money(item.exits)}</td><td class="print-align-right">${money(item.result)}</td><td class="print-align-right">${money(item.revenue)}</td><td class="print-align-right">${money(item.expense)}</td></tr>`).join('');
  printRoot.innerHTML = `<div class="print-document"><header class="print-header"><div><div class="print-brand">Auto<span>Car</span></div><div class="print-brand-subtitle">SISTEMA INTEGRADO</div></div><div class="print-company"><strong>${esc(company.tradeName || 'Empresa prestadora')}</strong><span>${esc(company.legalName || '')}</span><span>${esc(company.document || '')} • ${esc(company.phone || '')}</span><span>${esc(company.address || '')}</span></div></header><div class="print-title-row"><div><span class="print-eyebrow">Relatório gerencial</span><h1>Relatório Financeiro</h1></div><strong class="print-number">${financeDate(report.period.start)}<br>${financeDate(report.period.end)}</strong></div><section class="print-meta-grid"><div><span>Entradas no caixa</span><strong>${money(report.cash.entries)}</strong></div><div><span>Saídas no caixa</span><strong>${money(report.cash.exits)}</strong></div><div><span>Resultado de caixa</span><strong>${money(report.cash.result)}</strong></div><div><span>Receitas</span><strong>${money(report.accrual.revenue)}</strong></div><div><span>Despesas</span><strong>${money(report.accrual.expense)}</strong></div><div><span>Resultado financeiro</span><strong>${money(report.accrual.result)}</strong></div></section><section class="print-services"><div class="print-section-heading"><h2>Receitas e despesas por categoria</h2><span>Valores não cancelados</span></div><table><thead><tr><th>Tipo</th><th>Categoria</th><th class="print-align-right">Valor</th></tr></thead><tbody>${categoryRows || '<tr><td colspan="3">Nenhum lançamento no período.</td></tr>'}</tbody></table></section><section class="print-services"><div class="print-section-heading"><h2>Fluxo de caixa diário</h2><span>Entradas, saídas e resultados</span></div><table><thead><tr><th>Data</th><th class="print-align-right">Entradas</th><th class="print-align-right">Saídas</th><th class="print-align-right">Resultado</th><th class="print-align-right">Receitas</th><th class="print-align-right">Despesas</th></tr></thead><tbody>${dailyRows || '<tr><td colspan="6">Nenhuma movimentação no período.</td></tr>'}</tbody></table></section><section class="print-notes"><h2>Contas pendentes no período</h2><p>A receber: ${money(report.pending.receivable.total)} em ${report.pending.receivable.count} conta(s). A pagar: ${money(report.pending.payable.total)} em ${report.pending.payable.count} conta(s).</p></section><footer class="print-footer"><span>${esc(company.tradeName || 'Empresa prestadora')} • ${esc(company.document || '')}</span><span>Emitido em ${new Date().toLocaleDateString('pt-BR')}</span></footer></div>`;
  document.body.classList.add('is-printing'); printRoot.setAttribute('aria-hidden', 'false');
  const cleanup = () => { document.body.classList.remove('is-printing'); printRoot.setAttribute('aria-hidden', 'true'); printRoot.innerHTML = ''; window.removeEventListener('afterprint', cleanup); };
  window.addEventListener('afterprint', cleanup); window.print();
}

function syncPermissionSelection() {
  const role = document.getElementById('user-role').value;
  const isAdmin = role === 'admin';
  document.querySelectorAll('#permission-grid input[name="permission"]').forEach((input) => { input.checked = isAdmin || input.checked; input.disabled = isAdmin; input.closest('.permission-option').classList.toggle('is-locked', isAdmin); });
  document.getElementById('select-all-permissions').checked = isAdmin || [...document.querySelectorAll('#permission-grid input[name="permission"]')].every((input) => input.checked);
  document.getElementById('select-all-permissions').disabled = isAdmin;
}

async function registerStockPurchase(data, localItem) {
  if (!backendOnline) return;
  const result = await apiRequest('/inventory/purchase', { method: 'POST', body: data });
  if (localItem) state.inventory.push(localItem);
  await apiRequest('/state', { method: 'PUT', body: state });
  await loadInventoryMovements();
  return result;
}

async function importXmlPurchase(file) {
  const reader = new FileReader();
  reader.onload = async () => {
    const doc = new DOMParser().parseFromString(String(reader.result), 'application/xml');
    const text = (node, tag) => node?.getElementsByTagName(tag)[0]?.textContent?.trim() || '';
    const details = [...doc.getElementsByTagName('det')];
    const supplier = text(doc, 'xNome') || 'NF-e importada';
    const documentNumber = text(doc, 'nNF');
    const invoiceTotal = Number(text(doc, 'vNF')) || 0;
    const items = details.map((detail) => ({ code: text(detail, 'cProd'), name: text(detail, 'xProd'), quantity: Number(text(detail, 'qCom')) || 0, unitCost: Number(text(detail, 'vUnCom')) || 0, unit: text(detail, 'uCom') || 'un.', category: 'Importado XML', brand: 'Não informada', price: Number(text(detail, 'vUnCom')) || 0, location: 'Entrada XML', supplier })).filter((item) => item.code && item.name && item.quantity > 0);
    if (!items.length) { showToast('A NF-e não contém itens reconhecíveis.', 'error'); return; }
    try {
      if (backendOnline) await apiRequest('/inventory/purchase', { method: 'POST', body: { supplier, documentNumber, dueDate: new Date().toISOString().slice(0, 10), paymentMethod: 'Boleto', invoiceTotal, items } });
      items.forEach((incoming) => { const item = state.inventory.find((entry) => entry.code === incoming.code); if (item) { item.stock += incoming.quantity; item.cost = incoming.unitCost; item.supplier = supplier; } else state.inventory.push({ ...incoming, stock: incoming.quantity, min: 0, max: incoming.quantity }); });
      if (backendOnline) { await apiRequest('/state', { method: 'PUT', body: state }); await loadInventoryMovements(); }
      renderView(); showToast(`XML processado: ${items.length} itens lançados e conta a pagar criada.`);
    } catch (error) { showToast(error.message, 'error'); }
  };
  reader.readAsText(file);
}

function bindEvents() {
  document.addEventListener('click', (event) => {
    const nav = event.target.closest('[data-view]');
    if (nav) { if (!canAccess(nav.dataset.view)) { showToast('Seu login não possui acesso a este módulo.', 'error'); return; } state.view = nav.dataset.view; state.status = 'all'; renderView(); return; }
    const openOrder = event.target.closest('[data-open-order]');
    if (openOrder && !event.target.closest('[data-print-order]')) { openOrderDetail(openOrder.dataset.openOrder); return; }
    if (event.target.closest('[data-action="back-orders"]')) { state.selectedOrderId = ''; state.selectedOrder = null; state.selectedInspection = { checklists: [], diagnostics: [], attachments: [] }; state.ordersTab = 'orders'; renderView(); return; }
    const transitionButton = event.target.closest('[data-transition-order]');
    if (transitionButton) { transitionOrder(transitionButton.dataset.transitionOrder, transitionButton.dataset.transitionStatus); return; }
    const reverseButton = event.target.closest('[data-reverse-order]');
    if (reverseButton) { reverseWorkOrder(reverseButton.dataset.reverseOrder, reverseButton.dataset.reversalType); return; }
    const ordersTab = event.target.closest('[data-orders-tab]');
    if (ordersTab) { state.ordersTab = ordersTab.dataset.ordersTab; renderView(); return; }
    if (event.target.closest('[data-action="new-order"]')) { openModal(); return; }
    if (event.target.closest('[data-action="new-service"]')) { state.servicesTab = 'new'; renderView(); return; }
    const serviceTab = event.target.closest('[data-service-tab]');
    if (serviceTab) { state.servicesTab = serviceTab.dataset.serviceTab; renderView(); return; }
    const settingsTab = event.target.closest('[data-settings-tab]');
    if (settingsTab) { state.settingsTab = settingsTab.dataset.settingsTab; state.securityLoadedTab = ''; renderView(); if (['sessions', 'audit'].includes(state.settingsTab)) loadSecurityAdministration(); return; }
    const revokeSessionButton = event.target.closest('[data-revoke-session]');
    if (revokeSessionButton) { revokeSession(revokeSessionButton.dataset.revokeSession); return; }
    const financeTab = event.target.closest('[data-finance-tab]');
    if (financeTab) { state.financeTab = financeTab.dataset.financeTab; renderView(); if (state.financeTab === 'report' && backendOnline && !state.financeReport) loadFinanceReport(); return; }
    const financeExport = event.target.closest('[data-finance-export]');
    if (financeExport) { exportFinanceReport(financeExport.dataset.financeExport); return; }
    if (event.target.closest('[data-action="finance-close-cash"]')) { closeFinanceCash(); return; }
    const cancelSaleButton = event.target.closest('[data-cancel-sale]');
    if (cancelSaleButton) { cancelSaleFrontend(cancelSaleButton.dataset.cancelSale); return; }
    const settleButton = event.target.closest('[data-finance-settle]');
    if (settleButton) { settleFinanceAccount(settleButton.dataset.financeSettle, settleButton.dataset.financeKind); return; }
    if (event.target.closest('[data-action="new-user"]')) { if (!state.currentUser?.admin) { showToast('Apenas o administrador pode criar novos logins.', 'error'); return; } openUserModal(); return; }
    const editUserButton = event.target.closest('[data-edit-user]');
    if (editUserButton) { if (!state.currentUser?.admin) { showToast('Apenas o administrador pode editar usuários.', 'error'); return; } openEditUserModal(editUserButton.dataset.editUser); return; }
    if (event.target.closest('[data-action="user-menu"]')) { openPasswordModal(false); return; }
    const resetPasswordButton = event.target.closest('[data-reset-password-user]');
    if (resetPasswordButton) { openResetPasswordModal(resetPasswordButton.dataset.resetPasswordUser); return; }
    const deactivateButton = event.target.closest('[data-deactivate-user]');
    if (deactivateButton) { deactivateUser(deactivateButton.dataset.deactivateUser); return; }
    const reactivateButton = event.target.closest('[data-reactivate-user]');
    if (reactivateButton) { reactivateUser(reactivateButton.dataset.reactivateUser); return; }
    if (event.target.closest('[data-action="new-stock"]')) { openStockModal(); return; }
    if (event.target.closest('[data-action="inventory-report"]')) { state.inventoryReportOpen = true; renderView(); return; }
    if (event.target.closest('[data-action="physical-inventory"]')) { state.physicalInventoryOpen = true; state.inventoryReportOpen = false; renderView(); return; }
    if (event.target.closest('[data-action="submit-physical-count"]')) { submitPhysicalInventory(); return; }
    if (event.target.closest('[data-action="approve-physical-count"]')) { approvePhysicalInventory(true); return; }
    if (event.target.closest('[data-action="reject-physical-count"]')) { approvePhysicalInventory(false); return; }
    if (event.target.closest('[data-action="inventory-lot"]')) { createLotFrontend(); return; }
    if (event.target.closest('[data-action="inventory-transfer"]')) { transferStockFrontend(); return; }
    if (event.target.closest('[data-action="material-request"]')) { requestMaterialFrontend(); return; }
    if (event.target.closest('[data-action="close-physical-inventory"]')) { state.physicalInventoryOpen = false; renderView(); return; }
    if (event.target.closest('[data-action="print-physical-count"]')) { if (state.lastPhysicalCount) printPhysicalCount(state.lastPhysicalCount); return; }
    if (event.target.closest('[data-action="print-last-physical-count"]')) { apiRequest(`/inventory/physical-count/${encodeURIComponent(state.lastPhysicalCountId)}`).then((result) => { state.lastPhysicalCount = result.session; printPhysicalCount(result.session); }).catch((error) => showToast(error.message, 'error')); return; }
    if (event.target.closest('[data-action="reprint-last-sale"]')) { reprintLastSale(); return; }
    if (event.target.closest('[data-action="close-inventory-report"]')) { state.inventoryReportOpen = false; renderView(); return; }
    const inventoryExport = event.target.closest('[data-inventory-export]');
    if (inventoryExport) { exportInventoryReport(inventoryExport.dataset.inventoryExport); return; }
    if (event.target.closest('[data-action="import-xml"]')) { document.getElementById('xml-import-file')?.click(); return; }
    if (event.target.closest('[data-action="inventory-adjust"]')) { adjustInventory(); return; }
    const editStockButton = event.target.closest('[data-edit-stock]');
    if (editStockButton) { editStockFrontend(editStockButton.dataset.editStock); return; }
    const editSupplierButton = event.target.closest('[data-edit-supplier]');
    if (editSupplierButton) { editSupplierFrontend(Number(editSupplierButton.dataset.editSupplier)); return; }
    if (event.target.closest('[data-action="new-unit"]')) { registerUnit(); return; }
    if (event.target.closest('[data-action="new-supplier"]')) { registerSupplier(); return; }
    if (event.target.closest('[data-action="export-json"]')) { exportJson(); return; }
    if (event.target.closest('[data-action="export-csv"]')) { exportCsv(); return; }
    if (event.target.closest('[data-action="export-sqlite"]')) { exportSqlite(); return; }
    if (event.target.closest('[data-action="import-data"]')) { document.getElementById('import-data-file')?.click(); return; }
    if (event.target.closest('[data-action="clear-data"]')) { clearAllData(); return; }
    if (event.target.closest('[data-action="logout"]')) { logout(); return; }
    if (event.target.closest('[data-action="new-client"]')) { openCustomerModal(); return; }
    if (event.target.closest('[data-action="new-vehicle"]')) { openVehicleModal(); return; }
    const editClientButton = event.target.closest('[data-edit-client]');
    if (editClientButton) { editClientFrontend(Number(editClientButton.dataset.editClient)); return; }
    const deleteClientButton = event.target.closest('[data-delete-client]');
    if (deleteClientButton) { deleteClientFrontend(Number(deleteClientButton.dataset.deleteClient)); return; }
    const selectedClient = event.target.closest('[data-select-client]');
    if (selectedClient) { state.saleClientId = Number(selectedClient.dataset.selectClient); const client = state.clients.find((item) => item.id === state.saleClientId); state.saleVehicleId = client?.vehicles[0]?.id || null; renderView(); return; }
    const addSale = event.target.closest('[data-add-sale]');
    if (addSale) { addSaleItem(addSale.dataset.addSale); return; }
    const removeSale = event.target.closest('[data-remove-sale]');
    if (removeSale) { removeSaleItem(removeSale.dataset.removeSale); return; }
    if (event.target.closest('[data-action="finalize-sale"]')) { finalizeDirectSale(); return; }
    if (event.target.closest('[data-action="generate-os"]')) { generateOrderFromSale(); return; }
    if (event.target.closest('[data-action="backup"]')) { exportJson(); return; }
    if (event.target.closest('[data-action="show-toast"]')) { showToast('A restauração deste backup ainda não está disponível nesta tela.', 'error'); return; }
    const printAction = event.target.closest('[data-print-order]');
    if (printAction) { printOrder(printAction.dataset.printOrder); return; }
    const orderAction = event.target.closest('[data-order-id]');
    if (orderAction) { completeOrder(orderAction.dataset.orderId); return; }
    if (event.target.closest('[data-close-modal]') || event.target.id === 'modal-backdrop') closeModal();
    if (event.target.closest('[data-close-user-modal]') || event.target.id === 'user-modal-backdrop') closeUserModal();
    if (event.target.closest('[data-close-password-modal]') || event.target.id === 'password-modal-backdrop') closePasswordModal();
    if (event.target.closest('[data-close-reset-password-modal]') || event.target.id === 'reset-password-modal-backdrop') closeResetPasswordModal();
    if (event.target.closest('[data-close-stock-modal]') || event.target.id === 'stock-modal-backdrop') closeStockModal();
    if (event.target.closest('[data-close-customer-modal]') || event.target.id === 'customer-modal-backdrop') closeCustomerModal();
    if (event.target.closest('[data-close-vehicle-modal]') || event.target.id === 'vehicle-modal-backdrop') closeVehicleModal();
  });
  document.getElementById('login-form').addEventListener('submit', async (event) => {
    event.preventDefault();
    const data = new FormData(event.target);
    const loginValue = String(data.get('login')).trim();
    const password = String(data.get('password'));
    try {
      await loginWithBackend(loginValue, password);
    } catch (backendError) {
      const backendUnavailable = backendError.message === 'Failed to fetch' || backendError.name === 'TypeError';
      if (!backendUnavailable) { document.getElementById('login-error').textContent = backendError.message || 'Login ou senha inválidos.'; return; }
      backendOnline = false;
      document.getElementById('login-error').textContent = 'Backend local indisponível. Inicie o serviço para autenticar com segurança.';
    }
  });
  document.getElementById('global-search').addEventListener('input', (event) => { state.search = event.target.value; renderView(); });
  document.getElementById('password-logout-button').addEventListener('click', logout);
  document.getElementById('password-form').addEventListener('submit', async (event) => {
    event.preventDefault();
    const data = new FormData(event.target); const newPassword = String(data.get('newPassword') || ''); const error = document.getElementById('password-form-error');
    error.textContent = '';
    if (newPassword !== String(data.get('confirmPassword') || '')) { error.textContent = 'A confirmação não coincide com a nova senha.'; return; }
    if (newPassword.length < 8) { error.textContent = 'A nova senha deve possuir pelo menos 8 caracteres.'; return; }
    try {
      if (!backendOnline) throw new Error('O backend local precisa estar conectado para trocar a senha.');
      const result = await apiRequest('/auth/change-password', { method: 'POST', body: { currentPassword: String(data.get('currentPassword') || ''), newPassword } });
      state.currentUser = result.user; const index = state.users.findIndex((item) => item.id === result.user.id); if (index >= 0) state.users[index] = result.user;
      const required = document.getElementById('password-modal-backdrop').dataset.required === 'true'; document.getElementById('password-modal-backdrop').dataset.required = 'false'; closePasswordModal(); updateSessionUI(); renderView(); showToast(required ? 'Senha atualizada. Acesso liberado.' : 'Senha atualizada com sucesso.');
    } catch (errorValue) { error.textContent = errorValue.message; }
  });
  document.getElementById('reset-password-form').addEventListener('submit', async (event) => {
    event.preventDefault();
    const data = new FormData(event.target); const newPassword = String(data.get('newPassword') || ''); const error = document.getElementById('reset-password-form-error'); error.textContent = '';
    if (newPassword !== String(data.get('confirmPassword') || '')) { error.textContent = 'A confirmação não coincide com a senha temporária.'; return; }
    if (newPassword.length < 8) { error.textContent = 'A senha deve possuir pelo menos 8 caracteres.'; return; }
    try {
      if (!backendOnline) throw new Error('O backend local precisa estar conectado para redefinir a senha.');
      const result = await apiRequest(`/users/${state.passwordResetUserId}/password-reset`, { method: 'POST', body: { newPassword } });
      const index = state.users.findIndex((item) => item.id === result.item.id); if (index >= 0) state.users[index] = result.item; closeResetPasswordModal(); renderView(); showToast('Senha redefinida. O usuário deverá trocá-la no próximo login.');
    } catch (errorValue) { error.textContent = errorValue.message; }
  });
  document.addEventListener('input', (event) => { if (event.target.id === 'sale-search') { state.saleSearch = event.target.value; renderView(); const search = document.getElementById('sale-search'); search?.focus(); search?.setSelectionRange(state.saleSearch.length, state.saleSearch.length); } if (event.target.id === 'sale-received') { state.saleReceived = Number(event.target.value) || 0; renderView(); const received = document.getElementById('sale-received'); received?.focus(); received?.setSelectionRange(String(state.saleReceived).length, String(state.saleReceived).length); } });
  document.addEventListener('change', (event) => { if (event.target.id === 'status-filter') { state.status = event.target.value; renderView(); } });
  document.addEventListener('change', (event) => {
    if (event.target.id === 'inventory-category') { state.inventoryCategory = event.target.value; renderView(); }
    if (event.target.id === 'inventory-status') { state.inventoryStatus = event.target.value; renderView(); }
  });
  document.addEventListener('input', (event) => {
    if (!event.target.matches('.physical-count-input')) return;
    const current = Number(event.target.value || 0); const system = Number(event.target.dataset.systemStock || 0); const unit = event.target.dataset.unit || 'un.'; const variance = current - system; const target = document.querySelector(`[data-variance-for="${CSS.escape(event.target.dataset.code)}"]`); if (target) { target.textContent = `${variance > 0 ? '+' : ''}${variance} ${unit}`; target.style.color = variance === 0 ? 'var(--slate-400)' : variance > 0 ? 'var(--green)' : 'var(--red)'; }
  });
  document.addEventListener('change', (event) => {
    if (event.target.id === 'order-client') { const client = state.clients.find((item) => item.id === Number(event.target.value)); const vehicleSelect = document.getElementById('order-vehicle'); if (vehicleSelect) vehicleSelect.innerHTML = (client?.vehicles || []).map((vehicle) => `<option value="${vehicle.id}">${esc(vehicle.plate)} • ${esc(vehicle.brand)} ${esc(vehicle.model)}</option>`).join(''); }
    if (event.target.id === 'user-role') syncPermissionSelection();
    if (event.target.id === 'select-all-permissions') document.querySelectorAll('#permission-grid input[name="permission"]').forEach((input) => { input.checked = event.target.checked; });
    if (event.target.id === 'sale-client') { state.saleClientId = Number(event.target.value); const client = state.clients.find((item) => item.id === state.saleClientId); state.saleVehicleId = client?.vehicles[0]?.id || null; state.saleCart = []; renderView(); }
    if (event.target.id === 'sale-vehicle') { state.saleVehicleId = Number(event.target.value); renderView(); }
    if (event.target.id === 'sale-mechanic') { state.saleMechanicId = Number(event.target.value) || null; renderView(); }
    if (event.target.id === 'sale-seller') { state.saleSellerId = Number(event.target.value) || null; renderView(); }
    if (event.target.id === 'sale-payment-method') { state.salePaymentMethod = event.target.value; }
    if (event.target.id === 'sale-installments') { state.saleInstallments = Math.max(1, Number(event.target.value) || 1); }
    if (event.target.dataset.saleDiscount) { const item = state.saleCart.find((entry) => entry.id === event.target.dataset.saleDiscount); if (item) { item.discount = Math.max(0, Number(event.target.value) || 0); renderView(); } }
    if (event.target.dataset.toggleMechanic) { const user = state.users.find((item) => item.id === Number(event.target.dataset.toggleMechanic)); if (user && !user.admin && state.currentUser?.admin) { user.isMechanic = event.target.checked; renderView(); showToast(`${user.name} ${user.isMechanic ? 'foi habilitado' : 'foi retirado'} da equipe mecânica.`); } }
  });
  document.getElementById('new-user-form').addEventListener('submit', async (event) => {
    event.preventDefault();
    if (!state.currentUser?.admin) { closeUserModal(); showToast('Apenas o administrador pode administrar logins.', 'error'); return; }
    const data = new FormData(event.target); const loginValue = String(data.get('login')).trim().toLowerCase();
    const editing = state.editingUserId !== null;
    if (!editing && state.users.some((user) => user.login.toLowerCase() === loginValue)) { showToast('Este login já está em uso.', 'error'); return; }
    const role = data.get('role'); const roleNames = { reception: 'Recepção', technician: 'Técnico', finance: 'Financeiro', manager: 'Gestor', admin: 'Administrador' };
    const admin = role === 'admin'; const permissions = admin ? ['all'] : [...document.querySelectorAll('#permission-grid input[name="permission"]:checked')].map((input) => input.value);
    try {
      if (!backendOnline) throw new Error('O backend local precisa estar conectado para administrar usuários com segurança.');
      const body = { name: data.get('name'), login: loginValue, role: roleNames[role], admin, isMechanic: state.users.find((user) => user.id === state.editingUserId)?.isMechanic || false, permissions };
      if (String(data.get('password') || '').trim()) body.password = String(data.get('password'));
      const result = await apiRequest(editing ? `/users/${encodeURIComponent(state.editingUserId)}` : '/users', { method: editing ? 'PUT' : 'POST', body });
      if (editing) { const index = state.users.findIndex((user) => user.id === result.item.id); if (index >= 0) state.users[index] = result.item; }
      else state.users.push(result.item);
      event.target.reset(); closeUserModal(); renderView(); showToast(editing ? 'Usuário atualizado com sucesso.' : `Login de ${String(data.get('name')).split(' ')[0]} criado com sucesso.`);
    } catch (error) { showToast(error.message, 'error'); }
  });
  document.addEventListener('submit', (event) => {
    if (event.target.id !== 'new-service-form') return;
    event.preventDefault();
    const data = new FormData(event.target);
    const code = String(data.get('code')).trim().toUpperCase();
    if (serviceCatalog.some((service) => service.code.toUpperCase() === code)) { showToast('Este código de serviço já está cadastrado.', 'error'); return; }
    serviceCatalog.push({ id: `svc-${Date.now()}`, kind: 'service', name: data.get('name'), code, category: data.get('category'), price: Number(data.get('price')), duration: data.get('duration'), description: data.get('description') });
    event.target.reset(); state.servicesTab = 'catalog'; renderView(); showToast('Novo serviço cadastrado e liberado para vendas.');
  });
  document.addEventListener('submit', (event) => {
    if (event.target.id !== 'company-form') return;
    event.preventDefault();
    const data = new FormData(event.target);
    Object.keys(state.company).forEach((key) => { if (data.has(key)) state.company[key] = data.get(key); });
    renderView(); showToast('Dados da empresa salvos. Eles serão usados nos documentos do sistema.');
  });
  document.addEventListener('submit', async (event) => {
    const form = event.target;
    if (form.id === 'intake-checklist-form' || form.id === 'delivery-checklist-form') { event.preventDefault(); try { await saveInspectionChecklist(form); } catch (error) { showToast(error.message, 'error'); } return; }
    if (form.id === 'order-diagnosis-form') { event.preventDefault(); try { await saveInspectionDiagnosis(form); } catch (error) { showToast(error.message, 'error'); } return; }
    if (form.id === 'order-attachment-form') { event.preventDefault(); try { await uploadOrderAttachment(form); } catch (error) { showToast(error.message, 'error'); } return; }
    if (form.id === 'finance-report-form') { event.preventDefault(); const data = Object.fromEntries(new FormData(form).entries()); await loadFinanceReport(data.startDate, data.endDate); return; }
    if (form.id === 'inventory-report-form') { event.preventDefault(); const data = Object.fromEntries(new FormData(form).entries()); await loadInventoryReport(data.startDate, data.endDate); return; }
    if (form.id === 'physical-inventory-form') { event.preventDefault(); const data = new FormData(form); const codes = data.getAll('code'); const counts = data.getAll('count'); try { if (!backendOnline) throw new Error('O backend local precisa estar ativo para aplicar o inventário físico.'); const result = await apiRequest('/inventory/physical-count/draft', { method: 'POST', body: { reason: data.get('reason'), items: codes.map((code, index) => ({ code, count: Number(counts[index]) })) } }); state.lastPhysicalCount = result.result; state.lastPhysicalCountId = result.result.sessionId; localStorage.setItem('autocar-last-inventory-session-id', state.lastPhysicalCountId); state.physicalInventoryOpen = true; await loadInventoryMovements(); renderView(); showToast(`Conferência ${result.result.sessionId} salva como rascunho. Envie-a para aprovação antes de aplicar ajustes.`); printPhysicalCount(result.result); } catch (error) { showToast(error.message, 'error'); } return; }
    if (!['finance-transaction-form', 'finance-account-form', 'cash-open-form', 'cash-movement-form'].includes(form.id)) return;
    event.preventDefault();
    const data = Object.fromEntries(new FormData(form).entries());
    try {
      let path = '/finance/transactions';
      if (form.id === 'finance-account-form') { const type = form.dataset.accountType; path = `/finance/${type === 'receivable' ? 'receivables' : 'payables'}`; if (type === 'receivable') data.origin = 'Manual'; }
      if (form.id === 'cash-open-form') path = '/finance/cash/open';
      if (form.id === 'cash-movement-form') path = '/finance/cash/movement';
      data.amount = Number(data.amount || 0); data.openingBalance = Number(data.openingBalance || 0);
      await financeRequest(path, { method: 'POST', body: data });
      form.reset();
      showToast('Registro financeiro salvo no SQLite.');
    } catch (error) { showToast(error.message, 'error'); }
  });
  document.addEventListener('change', (event) => { if (event.target.id === 'import-data-file') { importDataFile(event.target.files?.[0]); event.target.value = ''; } });
  document.addEventListener('change', (event) => { if (event.target.id === 'xml-import-file') { const file = event.target.files?.[0]; if (file) { importXmlPurchase(file); event.target.value = ''; } } });
  document.getElementById('new-stock-form').addEventListener('submit', async (event) => {
    event.preventDefault();
    const data = new FormData(event.target);
    const code = String(data.get('code')).trim().toUpperCase();
    if (state.inventory.some((item) => item.code.toUpperCase() === code)) { showToast('Este código de item já está cadastrado.', 'error'); return; }
    const saveItem = async (photo = '') => { const localItem = { name: data.get('name'), code, category: data.get('category'), brand: data.get('brand') || 'Não informada', photo, stock: Number(data.get('stock')), min: Number(data.get('min')), max: Number(data.get('max')), unit: data.get('unit'), price: Number(data.get('price')), cost: Number(data.get('cost')), location: data.get('location'), supplier: data.get('supplier') || 'Não informado' }; try { if (!backendOnline) throw new Error('O backend local precisa estar conectado para cadastrar estoque.'); await registerStockPurchase({ supplier: localItem.supplier, documentNumber: data.get('documentNumber'), dueDate: data.get('dueDate'), paymentMethod: data.get('paymentMethod'), items: [{ ...localItem, quantity: localItem.stock, unitCost: localItem.cost }] }, localItem); event.target.reset(); closeStockModal(); state.view = 'inventory'; renderView(); showToast('Item lançado no estoque e conta a pagar criada.'); } catch (error) { showToast(error.message, 'error'); } };
    const photo = data.get('photo');
    if (photo?.size) { const reader = new FileReader(); reader.onload = () => saveItem(String(reader.result)); reader.readAsDataURL(photo); } else saveItem();
  });
  document.getElementById('new-customer-form').addEventListener('submit', async (event) => {
    event.preventDefault();
    if (!backendOnline) { showToast('O backend local precisa estar conectado para cadastrar clientes.', 'error'); return; }
    const data = new FormData(event.target);
    const plate = String(data.get('plate')).trim().toUpperCase();
    if (state.clients.some((client) => client.vehicles.some((vehicle) => vehicle.plate === plate))) { showToast('Esta placa já está vinculada a outro cadastro.', 'error'); return; }
    try {
      const result = await apiRequest('/clients', { method: 'POST', body: { type: data.get('type') || 'PF', name: data.get('name'), cpf: data.get('cpf'), email: data.get('email'), phone: data.get('phone'), birth: data.get('birth'), address: data.get('address'), vehicle: { plate, brand: data.get('brand'), model: data.get('model'), year: data.get('year'), color: data.get('color'), vin: data.get('vin'), mileage: Number(data.get('mileage')) || 0 } } });
      const client = result.item; state.clients.push(client); state.saleClientId = client.id; state.saleVehicleId = client.vehicles[0]?.id || null; event.target.reset(); closeCustomerModal(); state.view = 'customers'; renderView(); showToast(`Cliente ${String(client.name).split(' ')[0]} cadastrado com veículo vinculado.`);
    } catch (error) { showToast(error.message, 'error'); }
  });
  document.getElementById('new-vehicle-form').addEventListener('submit', async (event) => {
    event.preventDefault();
    if (!backendOnline) { showToast('O backend local precisa estar conectado para cadastrar veículos.', 'error'); return; }
    const client = state.clients.find((item) => item.id === Number(state.saleClientId));
    const data = new FormData(event.target);
    const plate = String(data.get('plate')).trim().toUpperCase();
    if (!client) { closeVehicleModal(); showToast('Cliente não encontrado.', 'error'); return; }
    if (state.clients.some((item) => item.vehicles.some((vehicle) => vehicle.plate === plate))) { showToast('Esta placa já está vinculada a outro cadastro.', 'error'); return; }
    try { const result = await apiRequest(`/clients/${client.id}/vehicles`, { method: 'POST', body: { plate, brand: data.get('brand'), model: data.get('model'), year: data.get('year'), color: data.get('color'), vin: data.get('vin'), mileage: Number(data.get('mileage')) || 0 } }); const index = state.clients.findIndex((item) => item.id === client.id); state.clients[index] = result.item; state.saleVehicleId = result.item.vehicles.at(-1)?.id || null; event.target.reset(); closeVehicleModal(); renderView(); showToast(`Veículo ${plate} vinculado a ${client.name}.`); } catch (error) { showToast(error.message, 'error'); }
  });
  document.getElementById('new-order-form').addEventListener('submit', async (event) => {
    event.preventDefault();
    if (!backendOnline) { showToast('O backend local precisa estar conectado para criar a OS.', 'error'); return; }
    const data = new FormData(event.target);
    const client = state.clients.find((item) => item.id === Number(data.get('clientId'))); const vehicle = client?.vehicles.find((item) => item.id === Number(data.get('vehicleId'))); const service = serviceCatalog.find((item) => item.name === data.get('service'));
    try { const result = await apiRequest('/work-orders', { method: 'POST', body: { client_id: client?.id, vehicle_id: vehicle?.id, mechanic_id: data.get('mechanicId') || null, status: 'waiting_approval', expected_delivery_at: data.get('delivery'), customer_complaint: data.get('notes'), initial_observation: data.get('notes'), items: [{ item_type: 'service', catalog_service_id: service?.id || null, description: data.get('service'), quantity: 1, unit: 'serviço', unit_price: Number(service?.price || 0), unit_cost: 0 }] } }); event.target.reset(); closeModal(); state.selectedOrderId = result.item.id; state.selectedOrder = result.item; state.selectedInspection = { checklists: [], diagnostics: [], attachments: [] }; state.view = 'orders'; state.status = 'all'; renderView(); showToast(`OS ${result.item.id} criada e persistida.`); } catch (error) { showToast(error.message, 'error'); }
  });
  document.addEventListener('keydown', (event) => { if (event.key === 'Escape') { closeModal(); closeUserModal(); closePasswordModal(); closeResetPasswordModal(); closeStockModal(); closeCustomerModal(); closeVehicleModal(); } });
}

bindEvents();
renderIcons();
renderView();
