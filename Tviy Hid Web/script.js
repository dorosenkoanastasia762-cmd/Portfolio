const DEPARTMENTS = ['Тварини', 'Діти', 'Військові', 'ВПО'];

const roleKeys = {
  'Адміністратор': { type: 'admin', roleKey: 'admin' },
  'Менеджер керування процесами': { type: 'admin', roleKey: 'process' },
  'Менеджер реагування': { type: 'response', roleKey: 'response' },
  'Менеджер реалізації': { type: 'realization', roleKey: 'realization' }
};

let currentUser = null;
let currentRole = null;

const defaultEmployees = [
  { name: 'Анастасія', role: 'Адміністратор', departments: [...DEPARTMENTS], login: 'sjsjsjhnn', password: 'LjhjQaz12)', active: true },
  { name: 'Катерина', role: 'Менеджер реагування', departments: ['ВПО'], login: 'kateryna', password: '123456', active: true },
  { name: 'Ірина', role: 'Менеджер реагування', departments: ['Військові'], login: 'iryna', password: '123456', active: true },
  { name: 'Олександр', role: 'Менеджер реалізації', departments: ['Тварини'], login: 'oleksandr', password: '123456', active: true },
  { name: 'Марина', role: 'Менеджер керування процесами', departments: [...DEPARTMENTS], login: 'process', password: 'process123', active: true }
];

let employees = JSON.parse(localStorage.getItem('fundEmployees')) || defaultEmployees;

employees = employees.map((e, index) => normalizeEmployee(e, index));
ensureDefaultUsers();

let applications = JSON.parse(localStorage.getItem('fundApplications')) || [
  { id: 101, department: 'Тварини', applicant: 'Марія Іваненко', phone: '+380671112233', city: 'Київ', category: 'Лікування', description: 'Потрібна допомога з оплатою лікування собаки після операції.', status: 'new', responsible: 'Не призначено', responseComment: '', realizationComment: '', history: ['Створена заявка з бота Тварини'] },
  { id: 102, department: 'Діти', applicant: 'Олена Коваль', phone: '+380501234567', city: 'Львів', category: 'Матеріальне забезпечення', description: 'Потрібен ноутбук для навчання дитини.', status: 'new', responsible: 'Не призначено', responseComment: '', realizationComment: '', history: ['Створена заявка з бота Діти'] },
  { id: 103, department: 'Військові', applicant: 'Андрій Петренко', phone: '+380931234567', city: 'Харків', category: 'Медичне забезпечення', description: 'Потрібні медикаменти та аптечки для підрозділу.', status: 'transferred', responsible: 'Ірина', responseComment: 'Документи перевірено, можна брати в реалізацію.', realizationComment: '', history: ['Створена заявка', 'Передана на реалізацію'] },
  { id: 104, department: 'ВПО', applicant: 'Світлана Мороз', phone: '+380991234567', city: 'Дніпро', category: 'Гуманітарна допомога', description: 'Потрібен одяг та продукти для родини.', status: 'clarification', responsible: 'Катерина', responseComment: 'Потрібно уточнити кількість членів родини.', realizationComment: '', history: ['Створена заявка', 'Очікує уточнення'] },
  { id: 105, department: 'Тварини', applicant: 'Притулок Добрі Лапи', phone: '+380631234567', city: 'Одеса', category: 'Їжа та ліки', description: 'Потрібен корм для 40 тварин.', status: 'in_work', responsible: 'Олександр', responseComment: 'Притулок підтверджений.', realizationComment: 'Шукаємо постачальника корму.', history: ['Створена заявка', 'Передана на реалізацію', 'Взята в роботу'] }
];

let events = JSON.parse(localStorage.getItem('fundEvents')) || [
  { title: 'Освітня програма для дітей', text: 'Англійська, малювання, програмування. Місто: Київ.', createdBy: 'Адміністратор' },
  { title: 'Збір корму для притулку', text: 'Потрібна підтримка для притулків напряму Тварини.', createdBy: 'Адміністратор' }
];

function normalizeEmployee(employee, index = 0){
  const role = employee.role || 'Менеджер реагування';
  let departments = Array.isArray(employee.departments) ? employee.departments : [];

  if(!departments.length && employee.department){
    departments = employee.department === 'Всі відділи' ? [...DEPARTMENTS] : [employee.department];
  }

  if(['Адміністратор', 'Менеджер керування процесами'].includes(role)){
    departments = [...DEPARTMENTS];
  }

  departments = departments.filter(dep => DEPARTMENTS.includes(dep));
  if(!departments.length) departments = ['ВПО'];

  return {
    name: employee.name || `Співробітник ${index + 1}`,
    role,
    departments,
    department: departments.length === DEPARTMENTS.length ? 'Всі відділи' : departments.join(', '),
    login: employee.login || (index === 0 ? 'sjsjsjhnn' : `manager${index}`),
    password: employee.password || (index === 0 ? 'LjhjQaz12)' : '123456'),
    active: employee.active !== false
  };
}

function ensureDefaultUsers(){
  const admin = employees.find(e => e.role === 'Адміністратор');
  if(admin){
    admin.name = admin.name || 'Анастасія';
    admin.login = 'sjsjsjhnn';
    admin.password = 'LjhjQaz12)';
    admin.departments = [...DEPARTMENTS];
    admin.department = 'Всі відділи';
    admin.active = true;
  } else {
    employees.unshift(defaultEmployees[0]);
  }

  defaultEmployees.forEach(defaultUser => {
    if(!employees.some(e => e.login === defaultUser.login)){
      employees.push({ ...defaultUser, departments: [...defaultUser.departments] });
    }
  });

  employees = employees.map((e, index) => normalizeEmployee(e, index));
}

function roleInfo(employee){
  return roleKeys[employee.role] || { type: 'response', roleKey: 'response' };
}

function canManage(){
  return currentRole?.type === 'admin';
}

function hasAllDepartments(employee = currentUser){
  return DEPARTMENTS.every(dep => employee?.departments?.includes(dep));
}

function employeeDepartmentsText(employee){
  if(hasAllDepartments(employee)) return 'Всі відділи';
  return employee.departments.join(', ');
}

function saveData(){
  employees = employees.map((e, index) => normalizeEmployee(e, index));
  localStorage.setItem('fundApplications', JSON.stringify(applications));
  localStorage.setItem('fundEmployees', JSON.stringify(employees));
  localStorage.setItem('fundEvents', JSON.stringify(events));
}

function renderAccountSelect(){
  const select = document.getElementById('accountSelect');
  const loginInput = document.getElementById('loginInput') || document.querySelector('input[type="text"]');
  const passwordInput = document.getElementById('passwordInput') || document.querySelector('input[type="password"]');

  if(!select){
    if(loginInput) loginInput.value = 'sjsjsjhnn';
    if(passwordInput) passwordInput.value = 'LjhjQaz12)';
    return;
  }

  const activeEmployees = employees.filter(e => e.active !== false);
  select.innerHTML = activeEmployees.map((e, index) => `<option value="${employees.indexOf(e)}">${escapeHtml(e.name)} — ${escapeHtml(e.role)} / ${escapeHtml(employeeDepartmentsText(e))}</option>`).join('');
  select.onchange = () => {
    const employee = employees[Number(select.value)];
    if(loginInput) loginInput.value = employee?.login || '';
    if(passwordInput) passwordInput.value = employee?.password || '';
  };
  select.onchange();
}

function login(){
  const loginInput = document.getElementById('loginInput') || document.querySelector('input[type="text"]');
  const passwordInput = document.getElementById('passwordInput') || document.querySelector('input[type="password"]');
  const loginValue = loginInput?.value.trim() || '';
  const passwordValue = passwordInput?.value || '';
  let user = employees.find(e => e.login === loginValue && e.password === passwordValue && e.active !== false);

  const roleSelect = document.getElementById('roleSelect');
  if(!user && roleSelect && loginValue === 'manager' && passwordValue === '123456'){
    const selectedRole = roleSelect.value;
    user = defaultEmployees.find(e => roleInfo(e).roleKey === selectedRole) || defaultEmployees[0];
  }

  if(!user){
    alert('Невірний логін або пароль');
    return;
  }

  currentUser = user;
  currentRole = { title: user.role, departments: user.departments, department: employeeDepartmentsText(user), ...roleInfo(user) };
  document.getElementById('loginScreen').classList.add('hidden');
  document.getElementById('app').classList.remove('hidden');
  document.getElementById('roleText').textContent = `${currentUser.name} · ${currentRole.title} — ${employeeDepartmentsText(currentUser)}`;
  document.getElementById('avatar').textContent = currentUser.name.slice(0,1).toUpperCase();
  document.querySelectorAll('[data-admin]').forEach(el => el.style.display = canManage() ? 'block' : 'none');
  showPage('dashboard', document.querySelector('.nav-item'));
}

function logout(){ location.reload(); }

function allowedApplications(){
  const departments = currentUser?.departments || [];
  let list = applications.filter(a => departments.includes(a.department));
  if(currentRole?.type === 'response') return list.filter(a => ['new','clarification','declined','transferred'].includes(a.status));
  if(currentRole?.type === 'realization') return list.filter(a => ['transferred','in_work','completed'].includes(a.status));
  return list;
}

function statusText(status){
  return { new:'Нова', clarification:'Уточнення', transferred:'Передана на реалізацію', in_work:'В роботі', declined:'Відмовлено', completed:'Завершено' }[status] || status;
}

function renderAll(){ renderDashboard(); renderApplications(); renderEmployees(); renderAnalytics(); renderEvents(); }

function showPage(page, btn){
  if(['employees','analytics','events'].includes(page) && !canManage()){
    alert('Цей розділ доступний тільки адміну або менеджеру керування процесами');
    return;
  }
  document.querySelectorAll('.page').forEach(p => p.classList.add('hidden'));
  document.getElementById(page + 'Page').classList.remove('hidden');
  document.getElementById('pageTitle').textContent = {dashboard:'Dashboard',applications:'Заявки',employees:'Співробітники',analytics:'Статистика',events:'Події / програми',settings:'Налаштування'}[page];
  if(btn){document.querySelectorAll('.nav-item').forEach(b => b.classList.remove('active')); btn.classList.add('active');}
  renderAll();
}

function renderDashboard(){
  const list = allowedApplications();
  document.getElementById('newCount').textContent = list.filter(a => a.status === 'new').length;
  document.getElementById('workCount').textContent = list.filter(a => a.status === 'in_work').length;
  document.getElementById('clarifyCount').textContent = list.filter(a => a.status === 'clarification').length;
  document.getElementById('doneCount').textContent = list.filter(a => a.status === 'completed').length;
  document.getElementById('recentApplications').innerHTML = list.slice(0,4).map(appCard).join('') || '<p class="meta">Немає заявок для цієї ролі.</p>';
  document.getElementById('activityTimeline').innerHTML = events.slice(0,5).map(e => `<div class="timeline-item"><b>${escapeHtml(e.title)}</b><br><span class="meta">${escapeHtml(e.text)}</span></div>`).join('') || '<p class="meta">Подій поки немає.</p>';
}

function appCard(a){
  return `<div class="application-card"><strong>№${a.id} · ${escapeHtml(a.applicant)}</strong><span class="meta">${escapeHtml(a.department)} · ${escapeHtml(a.category)} · ${escapeHtml(a.city)}</span><span class="status ${a.status}">${statusText(a.status)}</span><button class="btn btn-soft" onclick="openApplication(${a.id})">Відкрити</button></div>`;
}

function renderApplications(){
  const search = document.getElementById('searchInput')?.value?.toLowerCase() || '';
  const status = document.getElementById('statusFilter')?.value || 'all';
  const department = document.getElementById('departmentFilter')?.value || 'all';
  let list = allowedApplications().filter(a => {
    const text = `${a.id} ${a.department} ${a.applicant} ${a.phone} ${a.city} ${a.category}`.toLowerCase();
    return text.includes(search) && (status === 'all' || a.status === status) && (department === 'all' || a.department === department);
  });
  document.getElementById('applicationsTable').innerHTML = list.map(a => `<tr><td>#${a.id}</td><td>${escapeHtml(a.department)}</td><td>${escapeHtml(a.applicant)}<br><span class="meta">${escapeHtml(a.phone)}</span></td><td>${escapeHtml(a.category)}</td><td><span class="status ${a.status}">${statusText(a.status)}</span></td><td>${escapeHtml(a.responsible)}</td><td><button class="btn btn-table" onclick="openApplication(${a.id})">Переглянути</button></td></tr>`).join('') || '<tr><td colspan="7">Заявок не знайдено</td></tr>';
}

function openApplication(id){
  const a = applications.find(x => x.id === id);
  if(!a) return;
  const responseActions = currentRole.type === 'response' || currentRole.type === 'admin';
  const realizationActions = currentRole.type === 'realization' || currentRole.type === 'admin';
  document.getElementById('applicationDetails').innerHTML = `
    <h2>Заявка №${a.id}</h2>
    <span class="status ${a.status}">${statusText(a.status)}</span>
    <div class="details-grid">
      <div class="detail-box"><h4>Заявник</h4><p><b>${escapeHtml(a.applicant)}</b></p><p>${escapeHtml(a.phone)}</p><p>${escapeHtml(a.city)}</p></div>
      <div class="detail-box"><h4>Напрям</h4><p>${escapeHtml(a.department)}</p><p>${escapeHtml(a.category)}</p><p>Відповідальний: ${escapeHtml(a.responsible)}</p></div>
      <div class="detail-box"><h4>Опис заявки</h4><p>${escapeHtml(a.description)}</p></div>
      <div class="detail-box"><h4>Документи</h4><p>Фото / паспорт / довідки з Telegram-бота</p><button class="btn btn-soft" onclick="alert('У реальній версії тут відкриватимуться файли з папки uploads або з сервера.')">Переглянути файли</button></div>
    </div>
    <textarea class="comment-box" id="modalComment" placeholder="Коментар менеджера, причина відмови або уточнення..."></textarea>
    <div class="actions">
      ${responseActions ? `<button class="btn btn-purple" onclick="changeStatus(${a.id}, 'transferred')">Передати на реалізацію</button><button class="btn btn-yellow" onclick="changeStatus(${a.id}, 'clarification')">Потрібно уточнення</button><button class="btn btn-red" onclick="changeStatus(${a.id}, 'declined')">Відмовити</button>` : ''}
      ${realizationActions ? `<button class="btn btn-green" onclick="changeStatus(${a.id}, 'in_work')">Взяти в роботу</button><button class="btn btn-green" onclick="changeStatus(${a.id}, 'completed')">Завершити</button>` : ''}
    </div>
    <div class="detail-box history-box"><h4>Історія заявки</h4>${a.history.map(h => `<p>• ${escapeHtml(h)}</p>`).join('')}</div>
  `;
  document.getElementById('applicationModal').classList.remove('hidden');
}

function changeStatus(id, status){
  const a = applications.find(x => x.id === id);
  if(!a) return;
  const comment = document.getElementById('modalComment').value.trim();
  a.status = status;
  a.responsible = currentUser.name;
  if(['transferred','clarification','declined'].includes(status)) a.responseComment = comment;
  if(['in_work','completed'].includes(status)) a.realizationComment = comment;
  a.history.push(`${new Date().toLocaleString('uk-UA')}: ${currentUser.name} змінив/ла статус на «${statusText(status)}»${comment ? ' — ' + comment : ''}`);
  saveData();
  closeModal('applicationModal');
  renderAll();
}

function escapeHtml(value){
  return String(value ?? '')
    .replaceAll('&', '&amp;')
    .replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;')
    .replaceAll('"', '&quot;')
    .replaceAll("'", '&#039;');
}

function toggleEmployeePassword(index){
  const pass = document.getElementById(`employeePassword${index}`);
  const eye = document.getElementById(`employeeEye${index}`);
  const employee = employees[index];
  if(!pass || !eye || !employee) return;

  const isHidden = pass.dataset.visible !== 'true';
  pass.dataset.visible = isHidden ? 'true' : 'false';
  pass.textContent = isHidden ? employee.password : '******';
  eye.textContent = isHidden ? '🙈' : '👁️';
}

function renderEmployees(){
  const target = document.getElementById('employeesList');
  if(!target) return;
  target.innerHTML = employees.map((e,i) => `
    <div class="employee-card ${e.active === false ? 'employee-disabled' : ''}">
      <div class="employee-card-head">
        <div>
          <h4>${escapeHtml(e.name)}</h4>
          <p class="meta">${escapeHtml(e.role)}</p>
        </div>
        <span class="employee-status">${e.active === false ? 'Вимкнений' : 'Активний'}</span>
      </div>
      <p><b>Відділи:</b> ${escapeHtml(employeeDepartmentsText(e))}</p>
      <div class="employee-login">Логін: <b>${escapeHtml(e.login)}</b></div>
      <div class="employee-password-row">
        <span>Пароль: <b id="employeePassword${i}" data-visible="false">******</b></span>
        <button class="password-eye" id="employeeEye${i}" type="button" onclick="toggleEmployeePassword(${i})" title="Показати / сховати пароль">👁️</button>
      </div>
      ${canManage() ? `<div class="employee-actions"><button class="btn btn-soft" onclick="openEmployeeModal(${i})">Редагувати</button>${e !== currentUser ? `<button class="btn btn-danger-soft" onclick="removeEmployee(${i})">Видалити</button>` : ''}</div>` : ''}
    </div>`).join('');
}

function openEmployeeModal(index = null){
  if(!canManage()) return alert('Додавати та редагувати співробітників може тільки адмін або менеджер керування процесами');

  const isEdit = index !== null && index !== undefined;
  const employee = isEdit ? employees[index] : null;

  document.getElementById('employeeModalTitle').textContent = isEdit ? 'Редагувати співробітника' : 'Додати співробітника';
  document.getElementById('employeeSaveButton').textContent = isEdit ? 'Зберегти зміни' : 'Створити акаунт';
  document.getElementById('editingEmployeeIndex').value = isEdit ? index : '';
  document.getElementById('empName').value = employee?.name || '';
  document.getElementById('empLogin').value = employee?.login || '';
  document.getElementById('empPassword').value = employee?.password || '';
  document.getElementById('empRole').value = employee?.role || 'Менеджер реагування';
  document.getElementById('adminPasswordForEmployee').value = '';

  setDepartmentChecks(employee?.departments || ['ВПО']);
  syncEmployeeDepartmentAccess();
  document.getElementById('employeeModal').classList.remove('hidden');
}

function setDepartmentChecks(departments){
  document.querySelectorAll('input[name="empDepartment"]').forEach(input => {
    input.checked = departments.includes(input.value);
  });
}

function getCheckedDepartments(){
  return [...document.querySelectorAll('input[name="empDepartment"]:checked')].map(input => input.value);
}

function syncEmployeeDepartmentAccess(){
  const role = document.getElementById('empRole')?.value;
  const isFullAccessRole = ['Адміністратор', 'Менеджер керування процесами'].includes(role);
  const hint = document.getElementById('departmentsHint');

  document.querySelectorAll('input[name="empDepartment"]').forEach(input => {
    if(isFullAccessRole) input.checked = true;
    input.disabled = isFullAccessRole;
  });

  if(hint){
    hint.textContent = isFullAccessRole
      ? 'Ця роль має такі самі права як адміністратор і автоматично бачить усі відділи.'
      : 'Для менеджера можна обрати один або кілька відділів.';
  }
}

function openEventModal(){
  if(!canManage()) return alert('Додавати події може тільки адмін або менеджер керування процесами');
  document.getElementById('eventModal').classList.remove('hidden');
}

function closeModal(id){ document.getElementById(id).classList.add('hidden'); }

function confirmManagerPassword(inputId){
  const password = document.getElementById(inputId).value;
  if(password !== currentUser.password){
    alert('Невірний пароль для підтвердження');
    return false;
  }
  return true;
}

function saveEmployeeFromModal(){
  if(!canManage()) return alert('Дія заборонена');
  if(!confirmManagerPassword('adminPasswordForEmployee')) return;

  const editingIndexRaw = document.getElementById('editingEmployeeIndex').value;
  const isEdit = editingIndexRaw !== '';
  const editingIndex = isEdit ? Number(editingIndexRaw) : null;
  const oldEmployee = isEdit ? employees[editingIndex] : null;

  const name = document.getElementById('empName').value.trim();
  const login = document.getElementById('empLogin').value.trim();
  const password = document.getElementById('empPassword').value.trim();
  const role = document.getElementById('empRole').value;
  let departments = getCheckedDepartments();

  if(!name || !login || !password) return alert('Заповніть імʼя, логін і пароль співробітника');
  if(password.length < 4) return alert('Пароль має бути мінімум 4 символи');
  if(employees.some((e, i) => e.login === login && i !== editingIndex)) return alert('Такий логін вже існує');

  const isFullAccessRole = ['Адміністратор', 'Менеджер керування процесами'].includes(role);
  if(isFullAccessRole) departments = [...DEPARTMENTS];
  if(!departments.length) return alert('Оберіть хоча б один відділ для співробітника');

  if(role === 'Адміністратор' && currentUser.role !== 'Адміністратор'){
    return alert('Створювати або призначати адміністратора може тільки адміністратор');
  }

  if(oldEmployee?.role === 'Адміністратор' && currentUser.role !== 'Адміністратор'){
    return alert('Змінювати адміністратора може тільки адміністратор');
  }

  const updatedEmployee = normalizeEmployee({
    name,
    role,
    departments,
    login,
    password,
    active: oldEmployee?.active !== false
  }, employees.length);

  if(isEdit){
    employees[editingIndex] = updatedEmployee;
    if(oldEmployee === currentUser){
      currentUser = employees[editingIndex];
      currentRole = { title: currentUser.role, departments: currentUser.departments, department: employeeDepartmentsText(currentUser), ...roleInfo(currentUser) };
      document.getElementById('roleText').textContent = `${currentUser.name} · ${currentRole.title} — ${employeeDepartmentsText(currentUser)}`;
      document.getElementById('avatar').textContent = currentUser.name.slice(0,1).toUpperCase();
    }
  } else {
    employees.push(updatedEmployee);
  }

  ['empName','empLogin','empPassword','adminPasswordForEmployee','editingEmployeeIndex'].forEach(id => document.getElementById(id).value = '');
  saveData();
  closeModal('employeeModal');
  renderAccountSelect();
  renderAll();
}

function removeEmployee(i){
  if(!canManage()) return alert('Дія заборонена');
  if(employees[i] === currentUser) return alert('Не можна видалити власний акаунт');
  if(employees[i].role === 'Адміністратор' && currentUser.role !== 'Адміністратор') return alert('Видаляти адміністратора може тільки адміністратор');
  const adminPassword = prompt('Введіть ваш пароль для підтвердження видалення співробітника');
  if(adminPassword !== currentUser.password) return alert('Невірний пароль');
  employees.splice(i,1);
  saveData();
  renderAccountSelect();
  renderEmployees();
  renderAnalytics();
}

function renderAnalytics(){
  document.getElementById('allCount').textContent = applications.length;
  document.getElementById('animalsCount').textContent = applications.filter(a=>a.department==='Тварини').length;
  document.getElementById('childrenCount').textContent = applications.filter(a=>a.department==='Діти').length;
  document.getElementById('militaryCount').textContent = applications.filter(a=>a.department==='Військові').length;
  document.getElementById('vpoCount').textContent = applications.filter(a=>a.department==='ВПО').length;
  document.getElementById('declinedCount').textContent = applications.filter(a=>a.status==='declined').length;
  document.getElementById('managerBars').innerHTML = employees.map(e => {
    const count = applications.filter(a => a.responsible === e.name || e.departments.includes(a.department)).length;
    return `<div class="bar-row"><span><b>${escapeHtml(e.name)}</b><em>${count} заявок</em></span><div class="bar"><i style="width:${Math.min(count*20,100)}%"></i></div></div>`;
  }).join('');
}

function renderEvents(){
  document.getElementById('eventsList').innerHTML = events.map(e => `<div class="event-card"><strong>${escapeHtml(e.title)}</strong><p class="meta">${escapeHtml(e.text)}</p><p class="event-author">Створив/ла: ${escapeHtml(e.createdBy)}</p></div>`).join('') || '<p class="meta">Подій поки немає.</p>';
}

function addEvent(){
  if(!canManage()) return alert('Додавати події може тільки адмін або менеджер керування процесами');
  if(!confirmManagerPassword('adminPasswordForEvent')) return;

  const title = document.getElementById('eventTitle').value.trim();
  const text = document.getElementById('eventText').value.trim();
  if(!title || !text) return alert('Заповніть назву та опис події');

  events.unshift({ title, text, createdBy: currentUser.name });
  ['eventTitle','eventText','adminPasswordForEvent'].forEach(id => document.getElementById(id).value = '');
  saveData();
  closeModal('eventModal');
  renderEvents();
  renderDashboard();
}

document.addEventListener('DOMContentLoaded', () => {
  renderAccountSelect();
  saveData();
});
