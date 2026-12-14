window.addEventListener("DOMContentLoaded", () => {
    const cards = document.querySelectorAll(".open-card");
    const screen = document.getElementById("openScreen");
    const title = document.getElementById("openTitle");
    const content = document.getElementById("openContent");
    const mainBlocks = document.querySelector(".block_inform");

    const STORAGE_KEY = "demoManagerPortfolio_v1";
    const accountTypes = ["TikTok", "Instagram", "Telegram", "Gmail", "Apple ID", "WhatsApp", "Viber", "Signal"];

    const starterData = {
        employees: [
            { id: 1, name: "Тестовий співробітник 01", department: "СММ", position: "SMM-менеджер", sim: "+1-202-555-0101" },
            { id: 2, name: "Тестовий співробітник 02", department: "Навчання", position: "Тренер", sim: "+1-202-555-0102" },
            { id: 3, name: "Тестовий співробітник 03", department: "Адміністрація", position: "Адміністратор", sim: "+1-202-555-0103" }
        ],
        accounts: [
            { id: 1, type: "TikTok", login: "@demo_tiktok_01", password: "DEMO_ONLY_01", phone: "+1-202-555-0101", email: "tiktok@example.invalid", birthday: "01.01.2000", ownerId: 1, notes: "Тестовий акаунт" },
            { id: 2, type: "Instagram", login: "@demo_instagram_01", password: "DEMO_ONLY_02", phone: "+1-202-555-0101", email: "instagram@example.invalid", birthday: "", ownerId: 1, notes: "" },
            { id: 3, type: "Telegram", login: "+1-202-555-0102", password: "DEMO_ONLY_03", phone: "+1-202-555-0102", email: "", birthday: "", ownerId: 2, notes: "Демонстраційний Telegram" },
            { id: 4, type: "TikTok", login: "@demo_free_01", password: "DEMO_ONLY_04", phone: "+1-202-555-0103", email: "free@example.invalid", birthday: "01.01.2002", ownerId: null, notes: "Вільний акаунт" }
        ],
        sims: [
            { id: 1, number: "+1-202-555-0101", operator: "Vodafone", ownerId: 1, status: "Активна", notes: "Тестова SIM-карта" },
            { id: 2, number: "+1-202-555-0102", operator: "Київстар", ownerId: 2, status: "Активна", notes: "" },
            { id: 3, number: "+1-202-555-0103", operator: "lifecell", ownerId: 3, status: "Активна", notes: "" }
        ]
    };

    let db = loadData();
    db.accounts = (db.accounts || []).map(account => ({ ...account, history: Array.isArray(account.history) ? account.history : [] }));
    db.employees = (db.employees || []).map(employee => ({ ...employee, history: Array.isArray(employee.history) ? employee.history : [] }));
    if (!Array.isArray(db.sims)) {
        db.sims = (db.employees || []).filter(employee => employee.sim).map((employee, index) => ({
            id: index + 1,
            number: employee.sim,
            operator: "Не вказано",
            ownerId: employee.id,
            status: "Активна",
            notes: ""
        }));
    }
    db.sims = (db.sims || []).map(sim => ({ ...sim, history: Array.isArray(sim.history) ? sim.history : [] }));
    saveData();

    function loadData() {
        try {
            const saved = localStorage.getItem(STORAGE_KEY);
            return saved ? JSON.parse(saved) : structuredClone(starterData);
        } catch (error) {
            console.warn("Не вдалося прочитати localStorage", error);
            return structuredClone(starterData);
        }
    }

    function saveData() {
        localStorage.setItem(STORAGE_KEY, JSON.stringify(db));
    }

    function esc(value = "") {
        return String(value).replace(/[&<>'"]/g, char => ({
            "&": "&amp;", "<": "&lt;", ">": "&gt;", "'": "&#39;", '"': "&quot;"
        })[char]);
    }

    function getEmployee(id) {
        return db.employees.find(employee => employee.id === Number(id));
    }

    function nextId(items) {
        return items.length ? Math.max(...items.map(item => item.id)) + 1 : 1;
    }

    function setView(newTitle, html) {
        title.textContent = newTitle;
        content.innerHTML = html;
    }

    function employeeOptions(includeFree = false) {
        const free = includeFree ? '<option value="">Залишити вільним</option>' : '';
        return free + db.employees.map(employee =>
            `<option value="${employee.id}">${esc(employee.name)} — ${esc(employee.department)}</option>`
        ).join("");
    }

    function accountFields(prefix = "account") {
        return `
            <div class="form-grid">
                <input id="${prefix}Login" type="text" placeholder="Логін / номер">
                <input id="${prefix}Password" type="text" placeholder="Пароль">
                <input id="${prefix}Phone" type="text" placeholder="Телефон">
                <input id="${prefix}Email" type="email" placeholder="Email">
                <input id="${prefix}Birthday" type="text" placeholder="Дата народження">
                <input id="${prefix}Notes" type="text" placeholder="Нотатки">
            </div>
        `;
    }

    function renderAddEmployee() {
        setView("Додати Співробітника", `
            <div class="form-section">
                <h3>Основна інформація</h3>
                <div class="form-grid">
                    <input id="employeeName" type="text" placeholder="Імʼя та прізвище">
                    <select id="employeeDepartment">
                        <option disabled selected value="">Відділ</option>
                        <option>Навчання</option><option>СММ</option><option>Адміністрація</option><option>Інше</option>
                    </select>
                    <input id="employeePosition" type="text" placeholder="Посада">
                    <input id="employeeSim" type="text" placeholder="Номер сімкарти">
                </div>
            </div>
            <button onclick="addEmployee()">Додати співробітника</button>
        `);
    }

    window.addEmployee = function () {
        const name = document.getElementById("employeeName").value.trim();
        const department = document.getElementById("employeeDepartment").value;
        const position = document.getElementById("employeePosition").value.trim();
        const sim = document.getElementById("employeeSim").value.trim();
        if (!name || !department) return alert("Вкажіть імʼя та відділ співробітника.");
        db.employees.push({ id: nextId(db.employees), name, department, position, sim, history: [] });
        saveData();
        alert("Співробітника додано.");
        renderAddEmployee();
    };

    function renderCreateAccount(freeOnly = false) {
        setView(freeOnly ? "Додати вільний акаунт" : "Створити акаунт", `
            <button class="secondary-btn back-inline" onclick="${freeOnly ? 'renderFreeAccounts()' : 'renderAccounts()'}">← Назад</button>
            <div class="form-section">
                <h3>Основна інформація</h3>
                <div class="form-grid">
                    <select id="newAccountType">
                        <option disabled selected value="">Тип акаунту</option>
                        ${accountTypes.map(type => `<option>${type}</option>`).join("")}
                    </select>
                    ${freeOnly ? '<input value="Вільний акаунт" disabled>' : `<select id="newAccountOwner"><option value="">Залишити вільним</option>${employeeOptions()}</select>`}
                </div>
            </div>
            <div class="form-section">
                <h3>Дані акаунту</h3>
                ${accountFields("newAccount")}
            </div>
            <button onclick="createAccount(${freeOnly})">Зберегти акаунт</button>
        `);
    }

    window.createAccount = function (freeOnly) {
        const type = document.getElementById("newAccountType").value;
        const login = document.getElementById("newAccountLogin").value.trim();
        if (!type || !login) return alert("Оберіть тип та введіть логін або номер акаунту.");
        const ownerElement = document.getElementById("newAccountOwner");
        db.accounts.push({
            id: nextId(db.accounts), type, login,
            password: document.getElementById("newAccountPassword").value.trim(),
            phone: document.getElementById("newAccountPhone").value.trim(),
            email: document.getElementById("newAccountEmail").value.trim(),
            birthday: document.getElementById("newAccountBirthday").value.trim(),
            notes: document.getElementById("newAccountNotes").value.trim(),
            ownerId: freeOnly || !ownerElement?.value ? null : Number(ownerElement.value),
            history: []
        });
        saveData();
        alert("Акаунт збережено.");
        freeOnly ? renderFreeAccounts() : renderAccounts();
    };

    let lastAccountSearch = "";

    function accountSearchText(account) {
        const owner = getEmployee(account.ownerId);
        return [account.type, account.login, account.phone, account.email, account.notes, owner?.name || "", owner?.department || ""]
            .join(" ").toLowerCase();
    }

    function accountDirectCard(account, showAssign = false) {
        return `<div class="account-search-result" data-search="${esc(accountSearchText(account))}">${accountCard(account, showAssign)}</div>`;
    }

    function renderAccounts(filter = "") {
        lastAccountSearch = filter;
        const groups = accountTypes.map(type => {
            const items = db.accounts.filter(account => account.type === type);
            return `<div class="category-card clickable-card account-category-search" data-account-type="${esc(type)}" onclick="renderAccountCategory('${type.replace(/'/g, "\\'")}')"><div class="card-title-row"><h3>${type}</h3><span class="badge">${items.length}</span></div><p>Переглянути всі акаунти та дані</p></div>`;
        }).join("");
        const direct = db.accounts.map(account => accountDirectCard(account)).join("");
        setView("Акаунти", `
            <div class="management-toolbar"><input id="accountSearch" type="search" placeholder="Пошук за типом, логіном, телефоном, email, власником або відділом" value="${esc(filter)}"><button onclick="renderCreateAccount(false)">＋ Створити акаунт</button></div>
            <div class="category-list" id="accountCategoryList">${groups}</div>
            <div class="account-list" id="accountDirectResults" hidden>${direct}</div>
            <div class="empty-state" id="accountSearchEmpty" hidden>Нічого не знайдено.</div>
        `);
        const input = document.getElementById("accountSearch");
        input?.addEventListener("input", event => filterAccountCategories(event.target.value));
        if (filter) filterAccountCategories(filter);
    }
    window.renderAccounts = renderAccounts;
    window.backToAccounts = () => renderAccounts(lastAccountSearch);

    function filterAccountCategories(value = "") {
        lastAccountSearch = value;
        const query = value.trim().toLowerCase();
        const categoryList = document.getElementById("accountCategoryList");
        const directList = document.getElementById("accountDirectResults");
        const empty = document.getElementById("accountSearchEmpty");

        if (!query) {
            if (categoryList) categoryList.hidden = false;
            if (directList) directList.hidden = true;
            document.querySelectorAll(".account-category-search").forEach(card => {
                card.hidden = false;
                const type = card.dataset.accountType;
                const badge = card.querySelector(".badge");
                if (badge) badge.textContent = db.accounts.filter(account => account.type === type).length;
            });
            if (empty) empty.hidden = true;
            return;
        }

        const typeMatches = accountTypes.filter(type => type.toLowerCase().includes(query));
        const directMatches = db.accounts.filter(account => accountSearchText(account).includes(query));
        const queryLooksLikeType = typeMatches.length > 0 && directMatches.every(account => account.type.toLowerCase().includes(query));

        if (queryLooksLikeType) {
            if (categoryList) categoryList.hidden = false;
            if (directList) directList.hidden = true;
            let visible = 0;
            document.querySelectorAll(".account-category-search").forEach(card => {
                const type = card.dataset.accountType;
                const matches = db.accounts.filter(account => account.type === type && accountSearchText(account).includes(query));
                card.hidden = matches.length === 0;
                const badge = card.querySelector(".badge");
                if (badge) badge.textContent = matches.length;
                if (!card.hidden) visible += 1;
            });
            if (empty) empty.hidden = visible > 0;
        } else {
            if (categoryList) categoryList.hidden = true;
            if (directList) directList.hidden = false;
            let visible = 0;
            document.querySelectorAll("#accountDirectResults .account-search-result").forEach(item => {
                const matches = item.dataset.search.includes(query);
                item.hidden = !matches;
                if (matches) visible += 1;
            });
            if (empty) empty.hidden = visible > 0;
        }
    }

    window.filterCurrentAccountCategory = function (value = "") {
        lastAccountSearch = value;
        const query = value.trim().toLowerCase();
        let visible = 0;
        document.querySelectorAll("#currentAccountList .account-search-result").forEach(item => {
            const matches = !query || item.dataset.search.includes(query);
            item.hidden = !matches;
            if (matches) visible += 1;
        });
        const empty = document.getElementById("currentAccountEmpty");
        if (empty) empty.hidden = visible > 0;
    };

    window.renderAccountCategory = function (type) {
        const items = db.accounts.filter(account => account.type === type);
        setView(type, `
            <button class="secondary-btn back-inline" onclick="backToAccounts()">← До категорій</button>
            <div class="management-toolbar"><input id="currentAccountSearch" type="search" placeholder="Пошук у ${esc(type)}" value="${esc(lastAccountSearch)}"></div>
            <div class="account-list" id="currentAccountList">${items.map(account => accountDirectCard(account)).join("")}</div>
            <div class="empty-state" id="currentAccountEmpty" hidden>За цим пошуком акаунтів не знайдено.</div>
        `);
        const input = document.getElementById("currentAccountSearch");
        input?.addEventListener("input", event => filterCurrentAccountCategory(event.target.value));
        filterCurrentAccountCategory(lastAccountSearch);
    };

    function accountCard(account, showAssign = false) {
        const owner = getEmployee(account.ownerId);
        return `<div class="account-card clickable-card" onclick="renderAccountDetails(${account.id}, ${showAssign})"><div class="card-title-row"><h3>${esc(account.login)}</h3><span class="badge">${owner ? esc(owner.name) : 'Вільний'}</span></div><p>${esc(account.phone || account.email || 'Додаткових контактів немає')}</p></div>`;
    }

    const accountFieldLabels = {
        type: "Тип",
        login: "Логін / номер",
        password: "Пароль",
        phone: "Телефон",
        email: "Email",
        birthday: "Дата народження",
        ownerId: "Власник",
        notes: "Нотатки"
    };

    function accountSnapshot(account) {
        return {
            type: account.type || "",
            login: account.login || "",
            password: account.password || "",
            phone: account.phone || "",
            email: account.email || "",
            birthday: account.birthday || "",
            ownerId: account.ownerId == null ? null : Number(account.ownerId),
            notes: account.notes || ""
        };
    }

    function accountDisplayValue(key, value) {
        if (key === "ownerId") return getEmployee(value)?.name || "Вільний акаунт";
        return value || "—";
    }

    window.renderAccountDetails = function (accountId, fromFree = false) {
        const account = db.accounts.find(item => item.id === Number(accountId));
        if (!account) return;
        const owner = getEmployee(account.ownerId);
        setView(account.type, `
            <button class="secondary-btn back-inline" onclick="${fromFree ? 'renderFreeAccounts()' : `renderAccountCategory('${account.type.replace(/'/g, "\\'")}')`}">← Назад</button>
            <div class="account-card">
                <h3>${esc(account.login)}</h3>
                <p class="inline-edit-notice">Натисніть на будь-яке поле, щоб змінити його.</p>
                <div class="data-grid">
                    ${editableAccountItem(account.id, "type", account.type, fromFree)}
                    ${editableAccountItem(account.id, "login", account.login, fromFree)}
                    ${editableAccountItem(account.id, "password", account.password, fromFree, true)}
                    ${editableAccountItem(account.id, "phone", account.phone, fromFree)}
                    ${editableAccountItem(account.id, "email", account.email, fromFree)}
                    ${editableAccountItem(account.id, "birthday", account.birthday, fromFree)}
                    ${editableAccountItem(account.id, "ownerId", account.ownerId, fromFree)}
                    ${dataItem("Відділ", owner ? owner.department : "—")}
                    ${editableAccountItem(account.id, "notes", account.notes, fromFree)}
                </div>
                <div class="action-row">
                    <button class="secondary-btn" onclick="renderAccountHistory(${account.id}, ${fromFree})">Історія змін</button>
                    <button class="danger-btn" onclick="deleteAccount(${account.id}, ${fromFree})">Видалити акаунт</button>
                </div>
            </div>
        `);
    };

    function editableAccountItem(accountId, key, value, fromFree = false, password = false) {
        const shown = esc(accountDisplayValue(key, value));
        if (password) {
            return `<div class="data-item editable-data-item" data-account-id="${accountId}" data-field="${key}" onclick="startAccountFieldEdit(this, ${fromFree})"><small>${accountFieldLabels[key]}</small><div class="password-line"><b class="password-value" data-password="${esc(value || '')}">••••••••</b><button class="mini-btn" onclick="event.stopPropagation(); togglePassword(this)">Показати</button></div><span class="edit-field-hint">Натисніть для редагування</span></div>`;
        }
        return `<div class="data-item editable-data-item" data-account-id="${accountId}" data-field="${key}" onclick="startAccountFieldEdit(this, ${fromFree})"><small>${accountFieldLabels[key]}</small><b>${shown}</b><span class="edit-field-hint">Натисніть для редагування</span></div>`;
    }

    window.startAccountFieldEdit = function (item, fromFree = false) {
        if (item.classList.contains("is-editing")) return;
        const accountId = Number(item.dataset.accountId);
        const key = item.dataset.field;
        const account = db.accounts.find(entry => entry.id === accountId);
        if (!account) return;
        item.classList.add("is-editing");

        let control;
        if (key === "type") {
            control = document.createElement("select");
            control.innerHTML = accountTypes.map(type => `<option ${type === account.type ? "selected" : ""}>${esc(type)}</option>`).join("");
        } else if (key === "ownerId") {
            control = document.createElement("select");
            control.innerHTML = `<option value="">Вільний акаунт</option>${db.employees.map(employee => `<option value="${employee.id}" ${employee.id === account.ownerId ? "selected" : ""}>${esc(employee.name)} — ${esc(employee.department)}</option>`).join("")}`;
        } else {
            control = document.createElement(key === "notes" ? "textarea" : "input");
            if (control.tagName === "INPUT") control.type = key === "email" ? "email" : "text";
            control.value = account[key] || "";
        }
        control.className = "inline-edit-control";
        control.addEventListener("click", event => event.stopPropagation());

        const oldContent = item.innerHTML;
        item.innerHTML = `<small>${accountFieldLabels[key]}</small>`;
        item.appendChild(control);
        const buttons = document.createElement("div");
        buttons.className = "inline-edit-actions";
        buttons.innerHTML = `<button type="button" class="mini-btn save-inline">Зберегти</button><button type="button" class="mini-btn secondary-btn cancel-inline">Скасувати</button>`;
        item.appendChild(buttons);

        const cancel = () => { item.classList.remove("is-editing"); item.innerHTML = oldContent; };
        const save = () => saveInlineAccountField(accountId, key, control.value, fromFree);
        buttons.querySelector(".save-inline").addEventListener("click", event => { event.stopPropagation(); save(); });
        buttons.querySelector(".cancel-inline").addEventListener("click", event => { event.stopPropagation(); cancel(); });
        control.addEventListener("keydown", event => {
            if (event.key === "Enter" && key !== "notes") { event.preventDefault(); save(); }
            if (event.key === "Escape") { event.preventDefault(); cancel(); }
        });
        control.focus();
        if (control.select) control.select();
    };

    window.saveInlineAccountField = function (accountId, key, rawValue, fromFree = false) {
        const account = db.accounts.find(item => item.id === Number(accountId));
        if (!account) return;
        let newValue = key === "ownerId" ? (rawValue ? Number(rawValue) : null) : String(rawValue).trim();
        if ((key === "type" || key === "login") && !newValue) return alert("Це поле не може бути порожнім.");
        const oldValue = account[key] == null ? (key === "ownerId" ? null : "") : account[key];
        if (String(oldValue ?? "") === String(newValue ?? "")) return renderAccountDetails(accountId, fromFree);

        const before = accountSnapshot(account);
        account[key] = newValue;
        const after = accountSnapshot(account);
        account.history = Array.isArray(account.history) ? account.history : [];
        account.history.unshift({
            date: new Date().toLocaleString("uk-UA"),
            before,
            after,
            changes: [{
                key,
                field: accountFieldLabels[key],
                oldValue: accountDisplayValue(key, oldValue),
                newValue: accountDisplayValue(key, newValue)
            }]
        });
        saveData();
        renderAccountDetails(accountId, fromFree);
    };

    window.renderAccountHistory = function (accountId, fromFree = false) {
        const account = db.accounts.find(item => item.id === Number(accountId));
        if (!account) return;
        const history = Array.isArray(account.history) ? account.history : [];
        setView("Історія змін", `
            <button class="secondary-btn back-inline" onclick="renderAccountDetails(${accountId}, ${fromFree})">← Назад</button>
            <div class="history-list">
                ${history.length ? history.map((item, index) => `<div class="history-card"><div class="history-card-top"><div class="history-date">${esc(item.date)}</div><button class="mini-btn restore-btn" onclick="restoreAccountHistory(${accountId}, ${index}, ${fromFree})">Відновити ці дані</button></div>${(item.changes || []).map(change => `<div class="history-change"><b>${esc(change.field)}</b><span class="history-old">${esc(change.oldValue)}</span><span class="history-arrow">→</span><span class="history-new">${esc(change.newValue)}</span></div>`).join("")}</div>`).join("") : '<div class="empty-state">Історія змін поки що порожня.</div>'}
            </div>
        `);
    };

    window.restoreAccountHistory = function (accountId, historyIndex, fromFree = false) {
        const account = db.accounts.find(item => item.id === Number(accountId));
        const historyItem = account?.history?.[Number(historyIndex)];
        if (!account || !historyItem) return;
        if (!confirm("Відновити дані акаунту до стану перед цією зміною? Поточний стан також буде записано в історію.")) return;

        const current = accountSnapshot(account);
        let restored;
        if (historyItem.before) {
            restored = { ...historyItem.before };
        } else {
            restored = { ...current };
            const labelToKey = Object.fromEntries(Object.entries(accountFieldLabels).map(([key, label]) => [label, key]));
            (historyItem.changes || []).forEach(change => {
                const key = change.key || labelToKey[change.field];
                if (!key) return;
                if (key === "ownerId") {
                    restored.ownerId = change.oldValue === "Вільний акаунт" ? null : (db.employees.find(employee => employee.name === change.oldValue)?.id ?? null);
                } else {
                    restored[key] = change.oldValue === "—" ? "" : change.oldValue;
                }
            });
        }
        const changes = Object.keys(accountFieldLabels).filter(key => String(current[key] ?? "") !== String(restored[key] ?? "")).map(key => ({
            key,
            field: accountFieldLabels[key],
            oldValue: accountDisplayValue(key, current[key]),
            newValue: accountDisplayValue(key, restored[key])
        }));
        if (!changes.length) return alert("Ці дані вже встановлені.");

        Object.assign(account, restored);
        const after = accountSnapshot(account);
        account.history.unshift({
            date: `${new Date().toLocaleString("uk-UA")} — відновлення`,
            before: current,
            after,
            changes
        });
        saveData();
        renderAccountDetails(accountId, fromFree);
    };

    function dataItem(label, value, password = false) {
        const safe = esc(value || "—");
        if (!password) return `<div class="data-item"><small>${label}</small><b>${safe}</b></div>`;
        return `<div class="data-item"><small>${label}</small><div class="password-line"><b class="password-value" data-password="${safe}">••••••••</b><button class="mini-btn" onclick="event.stopPropagation(); togglePassword(this)">Показати</button></div></div>`;
    }

    window.togglePassword = function (button) {
        const value = button.previousElementSibling;
        const hidden = value.textContent === "••••••••";
        value.textContent = hidden ? value.dataset.password : "••••••••";
        button.textContent = hidden ? "Сховати" : "Показати";
    };

    window.showAssignAccount = function (accountId) {
        const account = db.accounts.find(item => item.id === Number(accountId));
        setView("Призначити акаунт", `
            <button class="secondary-btn back-inline" onclick="renderAccountDetails(${accountId}, ${account.ownerId === null})">← Назад</button>
            <div class="form-section"><h3>${esc(account.type)} — ${esc(account.login)}</h3><select id="assignEmployee"><option disabled selected value="">Оберіть співробітника</option>${employeeOptions()}</select></div>
            <button onclick="assignAccount(${accountId})">Призначити</button>
        `);
    };

    window.assignAccount = function (accountId) {
        const employeeId = Number(document.getElementById("assignEmployee").value);
        if (!employeeId) return alert("Оберіть співробітника.");
        const account = db.accounts.find(item => item.id === Number(accountId));
        account.ownerId = employeeId;
        saveData();
        alert("Акаунт призначено.");
        renderEmployeeDetails(employeeId);
    };

    window.deleteAccount = function (accountId, fromFree) {
        if (!confirm("Ви справді хочете видалити цей акаунт?")) return;
        db.accounts = db.accounts.filter(account => account.id !== Number(accountId));
        saveData();
        fromFree ? renderFreeAccounts() : renderAccounts();
    };

    let lastDepartmentSearch = "";

    function employeeSearchText(employee) {
        return [employee.department, employee.name, employee.position, employee.sim].join(" ").toLowerCase();
    }

    function employeeResultCard(employee) {
        return `<div class="employee-search-result" data-search="${esc(employeeSearchText(employee))}"><div class="employee-card clickable-card" onclick="renderEmployeeDetails(${employee.id})"><div class="card-title-row"><h3>${esc(employee.name)}</h3><span class="badge">${esc(employee.position || 'Без посади')}</span></div><p>${esc(employee.department)} · Закріплених акаунтів: ${db.accounts.filter(account => account.ownerId === employee.id).length}</p></div></div>`;
    }

    function renderDepartments(filter = "") {
        lastDepartmentSearch = filter;
        const departments = [...new Set(db.employees.map(employee => employee.department))];
        const direct = db.employees.map(employee => employeeResultCard(employee)).join("");
        setView("Відділи", `
            <div class="management-toolbar"><input id="departmentSearch" type="search" placeholder="Пошук за відділом, імʼям, посадою або сімкою" value="${esc(filter)}"></div>
            <div class="category-list" id="departmentList">${departments.length ? departments.map(department => {
                const count = db.employees.filter(employee => employee.department === department).length;
                return `<div class="category-card clickable-card department-search-card" data-department="${esc(department)}" onclick="renderDepartmentEmployees('${department.replace(/'/g, "\\'")}')"><div class="card-title-row"><h3>${esc(department)}</h3><span class="badge">${count}</span></div><p>Відкрити список співробітників</p></div>`;
            }).join("") : '<div class="empty-state">Відділів ще немає.</div>'}</div>
            <div class="employee-list" id="departmentDirectResults" hidden>${direct}</div>
            <div class="empty-state" id="departmentSearchEmpty" hidden>Нічого не знайдено.</div>
        `);
        const input = document.getElementById("departmentSearch");
        input?.addEventListener("input", event => filterDepartmentCards(event.target.value));
        if (filter) filterDepartmentCards(filter);
    }
    window.renderDepartments = renderDepartments;
    window.backToDepartments = () => renderDepartments(lastDepartmentSearch);

    function filterDepartmentCards(value = "") {
        lastDepartmentSearch = value;
        const query = value.trim().toLowerCase();
        const categoryList = document.getElementById("departmentList");
        const directList = document.getElementById("departmentDirectResults");
        const empty = document.getElementById("departmentSearchEmpty");

        if (!query) {
            if (categoryList) categoryList.hidden = false;
            if (directList) directList.hidden = true;
            document.querySelectorAll(".department-search-card").forEach(card => {
                card.hidden = false;
                const department = card.dataset.department;
                const badge = card.querySelector(".badge");
                if (badge) badge.textContent = db.employees.filter(employee => employee.department === department).length;
            });
            if (empty) empty.hidden = true;
            return;
        }

        const departmentMatches = [...new Set(db.employees.map(employee => employee.department))].filter(department => department.toLowerCase().includes(query));
        const directMatches = db.employees.filter(employee => employeeSearchText(employee).includes(query));
        const queryLooksLikeDepartment = departmentMatches.length > 0 && directMatches.every(employee => employee.department.toLowerCase().includes(query));

        if (queryLooksLikeDepartment) {
            if (categoryList) categoryList.hidden = false;
            if (directList) directList.hidden = true;
            let visible = 0;
            document.querySelectorAll(".department-search-card").forEach(card => {
                const department = card.dataset.department;
                const matches = db.employees.filter(employee => employee.department === department && employeeSearchText(employee).includes(query));
                card.hidden = matches.length === 0;
                const badge = card.querySelector(".badge");
                if (badge) badge.textContent = matches.length;
                if (!card.hidden) visible += 1;
            });
            if (empty) empty.hidden = visible > 0;
        } else {
            if (categoryList) categoryList.hidden = true;
            if (directList) directList.hidden = false;
            let visible = 0;
            document.querySelectorAll("#departmentDirectResults .employee-search-result").forEach(item => {
                const matches = item.dataset.search.includes(query);
                item.hidden = !matches;
                if (matches) visible += 1;
            });
            if (empty) empty.hidden = visible > 0;
        }
    }

    window.filterCurrentDepartment = function (value = "") {
        lastDepartmentSearch = value;
        const query = value.trim().toLowerCase();
        let visible = 0;
        document.querySelectorAll("#currentDepartmentList .employee-search-result").forEach(item => {
            const matches = !query || item.dataset.search.includes(query);
            item.hidden = !matches;
            if (matches) visible += 1;
        });
        const empty = document.getElementById("currentDepartmentEmpty");
        if (empty) empty.hidden = visible > 0;
    };

    window.renderDepartmentEmployees = function (department) {
        const employees = db.employees.filter(employee => employee.department === department);
        setView(department, `
            <button class="secondary-btn back-inline" onclick="backToDepartments()">← До відділів</button>
            <div class="management-toolbar"><input id="currentDepartmentSearch" type="search" placeholder="Пошук у відділі ${esc(department)}" value="${esc(lastDepartmentSearch)}"></div>
            <div class="employee-list" id="currentDepartmentList">${employees.map(employee => employeeResultCard(employee)).join("")}</div>
            <div class="empty-state" id="currentDepartmentEmpty" hidden>За цим пошуком співробітників не знайдено.</div>
        `);
        const input = document.getElementById("currentDepartmentSearch");
        input?.addEventListener("input", event => filterCurrentDepartment(event.target.value));
        filterCurrentDepartment(lastDepartmentSearch);
    };

    const employeeFieldLabels = { name: "Імʼя", department: "Відділ", position: "Посада", sim: "Сімка" };

    function employeeSnapshot(employee) {
        return { name: employee.name || "", department: employee.department || "", position: employee.position || "", sim: employee.sim || "" };
    }

    function editableEmployeeItem(employeeId, key, value) {
        return `<div class="data-item editable-data-item" data-employee-id="${employeeId}" data-field="${key}" onclick="startEmployeeFieldEdit(this)"><small>${employeeFieldLabels[key]}</small><b>${esc(value || "—")}</b><span class="edit-field-hint">Натисніть для редагування</span></div>`;
    }

    window.renderEmployeeDetails = function (employeeId) {
        const employee = getEmployee(employeeId);
        if (!employee) return;
        const accounts = db.accounts.filter(account => account.ownerId === employee.id);
        setView(employee.name, `
            <button class="secondary-btn back-inline" onclick="renderDepartmentEmployees('${employee.department.replace(/'/g, "\'")}')">← До співробітників</button>
            <div class="employee-card">
                <p class="inline-edit-notice">Натисніть на будь-яке поле, щоб змінити його.</p>
                <div class="data-grid">${editableEmployeeItem(employee.id,"name",employee.name)}${editableEmployeeItem(employee.id,"department",employee.department)}${editableEmployeeItem(employee.id,"position",employee.position)}${editableEmployeeItem(employee.id,"sim",employee.sim)}</div>
                <div class="action-row"><button class="secondary-btn" onclick="renderEmployeeHistory(${employee.id})">Історія змін</button></div>
            </div>
            <h3>Закріплені соцмережі та акаунти</h3>
            <div class="account-list">${accounts.length ? accounts.map(account => accountCard(account)).join("") : '<div class="empty-state">За співробітником ще не закріплено акаунтів.</div>'}</div>
        `);
    };

    window.startEmployeeFieldEdit = function (item) {
        if (item.classList.contains("is-editing")) return;
        const employeeId = Number(item.dataset.employeeId);
        const key = item.dataset.field;
        const employee = getEmployee(employeeId);
        if (!employee) return;
        item.classList.add("is-editing");
        const control = document.createElement("input");
        control.type = "text";
        control.value = employee[key] || "";
        control.className = "inline-edit-control";
        control.addEventListener("click", event => event.stopPropagation());
        const oldContent = item.innerHTML;
        item.innerHTML = `<small>${employeeFieldLabels[key]}</small>`;
        item.appendChild(control);
        const buttons = document.createElement("div");
        buttons.className = "inline-edit-actions";
        buttons.innerHTML = `<button type="button" class="mini-btn save-inline">Зберегти</button><button type="button" class="mini-btn secondary-btn cancel-inline">Скасувати</button>`;
        item.appendChild(buttons);
        const cancel = () => { item.classList.remove("is-editing"); item.innerHTML = oldContent; };
        const save = () => saveInlineEmployeeField(employeeId, key, control.value);
        buttons.querySelector(".save-inline").addEventListener("click", event => { event.stopPropagation(); save(); });
        buttons.querySelector(".cancel-inline").addEventListener("click", event => { event.stopPropagation(); cancel(); });
        control.addEventListener("keydown", event => {
            if (event.key === "Enter") { event.preventDefault(); save(); }
            if (event.key === "Escape") { event.preventDefault(); cancel(); }
        });
        control.focus(); control.select();
    };

    window.saveInlineEmployeeField = function (employeeId, key, rawValue) {
        const employee = getEmployee(employeeId);
        if (!employee) return;
        const newValue = String(rawValue).trim();
        if ((key === "name" || key === "department") && !newValue) return alert("Це поле не може бути порожнім.");
        const oldValue = employee[key] || "";
        if (oldValue === newValue) return renderEmployeeDetails(employeeId);
        const before = employeeSnapshot(employee);
        employee[key] = newValue;
        const after = employeeSnapshot(employee);
        employee.history = Array.isArray(employee.history) ? employee.history : [];
        employee.history.unshift({ date: new Date().toLocaleString("uk-UA"), before, after, changes: [{ key, field: employeeFieldLabels[key], oldValue: oldValue || "—", newValue: newValue || "—" }] });
        saveData();
        renderEmployeeDetails(employeeId);
    };

    window.renderEmployeeHistory = function (employeeId) {
        const employee = getEmployee(employeeId);
        if (!employee) return;
        const history = employee.history || [];
        setView("Історія змін", `<button class="secondary-btn back-inline" onclick="renderEmployeeDetails(${employeeId})">← Назад</button><div class="history-list">${history.length ? history.map((item, index) => `<div class="history-card"><div class="history-card-top"><div class="history-date">${esc(item.date)}</div><button class="mini-btn restore-btn" onclick="restoreEmployeeHistory(${employeeId}, ${index})">Відновити ці дані</button></div>${(item.changes || []).map(change => `<div class="history-change"><b>${esc(change.field)}</b><span class="history-old">${esc(change.oldValue)}</span><span class="history-arrow">→</span><span class="history-new">${esc(change.newValue)}</span></div>`).join("")}</div>`).join("") : '<div class="empty-state">Історія змін поки що порожня.</div>'}</div>`);
    };

    window.restoreEmployeeHistory = function (employeeId, historyIndex) {
        const employee = getEmployee(employeeId);
        const historyItem = employee?.history?.[Number(historyIndex)];
        if (!employee || !historyItem) return;
        if (!confirm("Відновити дані співробітника до стану перед цією зміною?")) return;
        const current = employeeSnapshot(employee);
        const restored = { ...(historyItem.before || current) };
        const changes = Object.keys(employeeFieldLabels).filter(key => String(current[key] || "") !== String(restored[key] || "")).map(key => ({ key, field: employeeFieldLabels[key], oldValue: current[key] || "—", newValue: restored[key] || "—" }));
        if (!changes.length) return alert("Ці дані вже встановлені.");
        Object.assign(employee, restored);
        employee.history.unshift({ date: `${new Date().toLocaleString("uk-UA")} — відновлення`, before: current, after: employeeSnapshot(employee), changes });
        saveData();
        renderEmployeeDetails(employeeId);
    };

    function renderFireEmployees() {
        setView("Звільнити Співробітника", `<div class="employee-list">${db.employees.map(employee => `<div class="employee-card clickable-card" onclick="confirmFireEmployee(${employee.id})"><div class="card-title-row"><h3>${esc(employee.name)}</h3><span class="badge">${esc(employee.department)}</span></div><p>${esc(employee.position || 'Без посади')}</p></div>`).join("") || '<div class="empty-state">Співробітників немає.</div>'}</div>`);
    }

    window.confirmFireEmployee = function (employeeId) {
        const employee = getEmployee(employeeId);
        setView("Підтвердження", `<div class="confirm-box"><h3>Ви справді хочете звільнити співробітника?</h3><p><b>${esc(employee.name)}</b></p><p>Усі закріплені за ним акаунти стануть вільними.</p><div class="action-row"><button class="danger-btn" onclick="fireEmployee(${employee.id})">Так, звільнити</button><button class="secondary-btn" onclick="renderFireEmployees()">Скасувати</button></div></div>`);
    };

    window.fireEmployee = function (employeeId) {
        db.accounts.forEach(account => { if (account.ownerId === Number(employeeId)) account.ownerId = null; });
        db.sims.forEach(sim => { if (sim.ownerId === Number(employeeId)) sim.ownerId = null; });
        db.employees = db.employees.filter(employee => employee.id !== Number(employeeId));
        saveData();
        alert("Співробітника видалено, його акаунти перенесено у вільні.");
        renderFireEmployees();
    };
    window.renderFireEmployees = renderFireEmployees;

    let lastFreeAccountSearch = "";

    function renderFreeAccounts(filter = "") {
        lastFreeAccountSearch = filter;
        const freeAccounts = db.accounts.filter(account => account.ownerId === null);
        const groups = accountTypes.map(type => {
            const count = freeAccounts.filter(account => account.type === type).length;
            return `
                <div class="category-card clickable-card free-account-search-card" data-account-type="${esc(type)}" onclick="renderFreeAccountCategory('${type.replace(/'/g, "\\'")}')">
                    <div class="card-title-row">
                        <h3>${type}</h3>
                        <span class="badge">${count}</span>
                    </div>
                    <p>${count ? 'Переглянути вільні акаунти' : 'Вільних акаунтів немає'}</p>
                </div>
            `;
        }).join("");
        const direct = freeAccounts.map(account => accountDirectCard(account, true)).join("");

        setView("Вільні акаунти", `
            <div class="management-toolbar">
                <input id="freeAccountSearch" type="search" placeholder="Пошук за типом, логіном, телефоном, email або нотатками" value="${esc(filter)}">
                <button onclick="renderCreateAccount(true)">＋ Додати вільний акаунт</button>
            </div>
            <div class="category-list" id="freeAccountCategoryList">${groups}</div>
            <div class="account-list" id="freeAccountDirectResults" hidden>${direct}</div>
            <div class="empty-state" id="freeAccountSearchEmpty" hidden>Нічого не знайдено.</div>
        `);
        const input = document.getElementById("freeAccountSearch");
        input?.addEventListener("input", event => filterFreeAccountCategories(event.target.value));
        if (filter) filterFreeAccountCategories(filter);
    }

    function filterFreeAccountCategories(value = "") {
        lastFreeAccountSearch = value;
        const query = value.trim().toLowerCase();
        const categoryList = document.getElementById("freeAccountCategoryList");
        const directList = document.getElementById("freeAccountDirectResults");
        const empty = document.getElementById("freeAccountSearchEmpty");

        if (!query) {
            if (categoryList) categoryList.hidden = false;
            if (directList) directList.hidden = true;
            document.querySelectorAll(".free-account-search-card").forEach(card => {
                card.hidden = false;
                const type = card.dataset.accountType;
                const count = db.accounts.filter(account => account.ownerId === null && account.type === type).length;
                const badge = card.querySelector(".badge");
                if (badge) badge.textContent = count;
                const text = card.querySelector("p");
                if (text) text.textContent = count ? 'Переглянути вільні акаунти' : 'Вільних акаунтів немає';
            });
            if (empty) empty.hidden = true;
            return;
        }

        const typeMatches = accountTypes.filter(type => type.toLowerCase().includes(query));
        const directMatches = db.accounts.filter(account => account.ownerId === null && accountSearchText(account).includes(query));
        const queryLooksLikeType = typeMatches.length > 0 && directMatches.every(account => account.type.toLowerCase().includes(query));

        if (queryLooksLikeType) {
            if (categoryList) categoryList.hidden = false;
            if (directList) directList.hidden = true;
            let visible = 0;
            document.querySelectorAll(".free-account-search-card").forEach(card => {
                const type = card.dataset.accountType;
                const matches = db.accounts.filter(account => account.ownerId === null && account.type === type && accountSearchText(account).includes(query));
                card.hidden = matches.length === 0;
                const badge = card.querySelector(".badge");
                if (badge) badge.textContent = matches.length;
                const text = card.querySelector("p");
                if (text) text.textContent = matches.length ? 'Переглянути вільні акаунти' : 'Вільних акаунтів немає';
                if (!card.hidden) visible += 1;
            });
            if (empty) empty.hidden = visible > 0;
        } else {
            if (categoryList) categoryList.hidden = true;
            if (directList) directList.hidden = false;
            let visible = 0;
            document.querySelectorAll("#freeAccountDirectResults .account-search-result").forEach(item => {
                const matches = item.dataset.search.includes(query);
                item.hidden = !matches;
                if (matches) visible += 1;
            });
            if (empty) empty.hidden = visible > 0;
        }
    }

    window.filterCurrentFreeCategory = function (value = "") {
        lastFreeAccountSearch = value;
        const query = value.trim().toLowerCase();
        let visible = 0;
        document.querySelectorAll("#currentFreeAccountList .account-search-result").forEach(item => {
            const matches = !query || item.dataset.search.includes(query);
            item.hidden = !matches;
            if (matches) visible += 1;
        });
        const empty = document.getElementById("currentFreeAccountEmpty");
        if (empty) empty.hidden = visible > 0;
    };

    window.renderFreeAccountCategory = function (type) {
        const accounts = db.accounts.filter(account => account.ownerId === null && account.type === type);
        setView(`Вільні ${type}`, `
            <button class="secondary-btn back-inline" onclick="backToFreeAccounts()">← До категорій</button>
            <div class="management-toolbar"><input id="currentFreeAccountSearch" type="search" placeholder="Пошук у вільних ${esc(type)}" value="${esc(lastFreeAccountSearch)}"></div>
            <div class="account-list" id="currentFreeAccountList">${accounts.map(account => accountDirectCard(account, true)).join("")}</div>
            <div class="empty-state" id="currentFreeAccountEmpty" hidden>За цим пошуком вільних акаунтів не знайдено.</div>
        `);
        const input = document.getElementById("currentFreeAccountSearch");
        input?.addEventListener("input", event => filterCurrentFreeCategory(event.target.value));
        filterCurrentFreeCategory(lastFreeAccountSearch);
    };

    window.renderFreeAccounts = renderFreeAccounts;
    window.backToFreeAccounts = () => renderFreeAccounts(lastFreeAccountSearch);
    window.renderCreateAccount = renderCreateAccount;

    const simOperators = ["Київстар", "Vodafone", "lifecell", "3Mob", "Інший"];

    function renderSims(filter = "") {
        setView("Сімки", `
            <div class="management-toolbar">
                <input id="simSearch" type="search" placeholder="Пошук за номером, оператором, власником, статусом або нотатками" value="${esc(filter)}">
                <button onclick="renderAddSim()">＋ Додати сімку</button>
            </div>
            <div class="sim-list" id="simList">
                ${db.sims.length ? db.sims.map(sim => simCard(sim)).join("") : '<div class="empty-state">Сімок ще немає.</div>'}
            </div>
            <div class="empty-state" id="simSearchEmpty" hidden>Сімок не знайдено.</div>
        `);

        const searchInput = document.getElementById("simSearch");
        searchInput?.addEventListener("input", event => filterSimCards(event.target.value));
        if (filter) filterSimCards(filter);
    }
    window.renderSims = renderSims;

    function filterSimCards(value = "") {
        const query = value.trim().toLowerCase();
        const cards = [...document.querySelectorAll("#simList .sim-card")];
        let visibleCount = 0;

        cards.forEach(card => {
            const matches = !query || card.dataset.search.includes(query);
            card.hidden = !matches;
            if (matches) visibleCount += 1;
        });

        const empty = document.getElementById("simSearchEmpty");
        if (empty) empty.hidden = visibleCount !== 0 || cards.length === 0;
    }

    function simCard(sim) {
        const owner = getEmployee(sim.ownerId);
        const ownerName = owner ? owner.name : "Вільна сімка";
        const searchText = [sim.number, sim.operator, sim.status, sim.notes, ownerName].join(" ").toLowerCase();
        return `
            <div class="sim-card clickable-card" data-search="${esc(searchText)}" onclick="renderSimDetails(${sim.id})">
                <div class="card-title-row">
                    <h3>${esc(sim.number)}</h3>
                    <span class="badge">${esc(sim.operator || "Не вказано")}</span>
                </div>
                <div class="sim-meta">
                    <span><b>Власник:</b> ${esc(ownerName)}</span>
                    <span><b>Статус:</b> ${esc(sim.status || "—")}</span>
                    ${sim.notes ? `<span><b>Нотатки:</b> ${esc(sim.notes)}</span>` : ""}
                </div>
                <div class="card-open-hint">Натисніть, щоб відкрити</div>
            </div>
        `;
    }

    const simFieldLabels = { number: "Номер", operator: "Оператор", ownerId: "Власник", status: "Статус", notes: "Нотатки" };

    function simSnapshot(sim) {
        return { number: sim.number || "", operator: sim.operator || "", ownerId: sim.ownerId == null ? null : Number(sim.ownerId), status: sim.status || "", notes: sim.notes || "" };
    }

    function simDisplayValue(key, value) {
        if (key === "ownerId") return getEmployee(value)?.name || "Вільна сімка";
        return value || "—";
    }

    function editableSimItem(simId, key, value) {
        return `<div class="data-item editable-data-item" data-sim-id="${simId}" data-field="${key}" onclick="startSimFieldEdit(this)"><small>${simFieldLabels[key]}</small><b>${esc(simDisplayValue(key, value))}</b><span class="edit-field-hint">Натисніть для редагування</span></div>`;
    }

    window.renderSimDetails = function (simId) {
        const sim = db.sims.find(item => item.id === Number(simId));
        if (!sim) return;
        setView("Дані сімкарти", `
            <button class="secondary-btn back-inline" onclick="renderSims()">← Назад</button>
            <div class="sim-card sim-details-card">
                <div class="card-title-row"><h3>${esc(sim.number)}</h3><span class="badge">${esc(sim.operator || "Не вказано")}</span></div>
                <p class="inline-edit-notice">Натисніть на будь-яке поле, щоб змінити його.</p>
                <div class="data-grid">${editableSimItem(sim.id, "number", sim.number)}${editableSimItem(sim.id, "operator", sim.operator)}${editableSimItem(sim.id, "ownerId", sim.ownerId)}${editableSimItem(sim.id, "status", sim.status)}${editableSimItem(sim.id, "notes", sim.notes)}</div>
                <div class="action-row"><button class="secondary-btn" onclick="renderSimHistory(${sim.id})">Історія змін</button><button class="danger-btn" onclick="deleteSim(${sim.id})">Видалити сімку</button></div>
            </div>
        `);
    };

    window.startSimFieldEdit = function (item) {
        if (item.classList.contains("is-editing")) return;
        const simId = Number(item.dataset.simId);
        const key = item.dataset.field;
        const sim = db.sims.find(entry => entry.id === simId);
        if (!sim) return;
        item.classList.add("is-editing");
        let control;
        if (key === "operator") {
            control = document.createElement("select");
            control.innerHTML = simOperators.map(value => `<option ${value === sim.operator ? "selected" : ""}>${esc(value)}</option>`).join("");
        } else if (key === "ownerId") {
            control = document.createElement("select");
            control.innerHTML = `<option value="">Вільна сімка</option>${db.employees.map(employee => `<option value="${employee.id}" ${employee.id === sim.ownerId ? "selected" : ""}>${esc(employee.name)} — ${esc(employee.department)}</option>`).join("")}`;
        } else if (key === "status") {
            control = document.createElement("select");
            control.innerHTML = ["Активна", "Неактивна", "Заблокована", "Втрачена"].map(value => `<option ${value === sim.status ? "selected" : ""}>${value}</option>`).join("");
        } else {
            control = document.createElement(key === "notes" ? "textarea" : "input");
            if (control.tagName === "INPUT") control.type = "text";
            control.value = sim[key] || "";
        }
        control.className = "inline-edit-control";
        control.addEventListener("click", event => event.stopPropagation());
        const oldContent = item.innerHTML;
        item.innerHTML = `<small>${simFieldLabels[key]}</small>`;
        item.appendChild(control);
        const buttons = document.createElement("div");
        buttons.className = "inline-edit-actions";
        buttons.innerHTML = `<button type="button" class="mini-btn save-inline">Зберегти</button><button type="button" class="mini-btn secondary-btn cancel-inline">Скасувати</button>`;
        item.appendChild(buttons);
        const cancel = () => { item.classList.remove("is-editing"); item.innerHTML = oldContent; };
        const save = () => saveInlineSimField(simId, key, control.value);
        buttons.querySelector(".save-inline").addEventListener("click", event => { event.stopPropagation(); save(); });
        buttons.querySelector(".cancel-inline").addEventListener("click", event => { event.stopPropagation(); cancel(); });
        control.addEventListener("keydown", event => {
            if (event.key === "Enter" && key !== "notes") { event.preventDefault(); save(); }
            if (event.key === "Escape") { event.preventDefault(); cancel(); }
        });
        control.focus(); if (control.select) control.select();
    };

    window.saveInlineSimField = function (simId, key, rawValue) {
        const sim = db.sims.find(item => item.id === Number(simId));
        if (!sim) return;
        const newValue = key === "ownerId" ? (rawValue ? Number(rawValue) : null) : String(rawValue).trim();
        if ((key === "number" || key === "operator") && !newValue) return alert("Це поле не може бути порожнім.");
        if (key === "number" && db.sims.some(item => item.id !== sim.id && item.number === newValue)) return alert("Сімка з таким номером уже існує.");
        const oldValue = sim[key] == null ? (key === "ownerId" ? null : "") : sim[key];
        if (String(oldValue ?? "") === String(newValue ?? "")) return renderSimDetails(simId);
        const before = simSnapshot(sim);
        sim[key] = newValue;
        const after = simSnapshot(sim);
        sim.history = Array.isArray(sim.history) ? sim.history : [];
        sim.history.unshift({ date: new Date().toLocaleString("uk-UA"), before, after, changes: [{ key, field: simFieldLabels[key], oldValue: simDisplayValue(key, oldValue), newValue: simDisplayValue(key, newValue) }] });
        saveData();
        renderSimDetails(simId);
    };

    window.renderSimHistory = function (simId) {
        const sim = db.sims.find(item => item.id === Number(simId));
        if (!sim) return;
        const history = sim.history || [];
        setView("Історія змін", `<button class="secondary-btn back-inline" onclick="renderSimDetails(${simId})">← Назад</button><div class="history-list">${history.length ? history.map((item, index) => `<div class="history-card"><div class="history-card-top"><div class="history-date">${esc(item.date)}</div><button class="mini-btn restore-btn" onclick="restoreSimHistory(${simId}, ${index})">Відновити ці дані</button></div>${(item.changes || []).map(change => `<div class="history-change"><b>${esc(change.field)}</b><span class="history-old">${esc(change.oldValue)}</span><span class="history-arrow">→</span><span class="history-new">${esc(change.newValue)}</span></div>`).join("")}</div>`).join("") : '<div class="empty-state">Історія змін поки що порожня.</div>'}</div>`);
    };

    window.restoreSimHistory = function (simId, historyIndex) {
        const sim = db.sims.find(item => item.id === Number(simId));
        const historyItem = sim?.history?.[Number(historyIndex)];
        if (!sim || !historyItem) return;
        if (!confirm("Відновити дані сімкарти до стану перед цією зміною?")) return;
        const current = simSnapshot(sim);
        const restored = { ...(historyItem.before || current) };
        const changes = Object.keys(simFieldLabels).filter(key => String(current[key] ?? "") !== String(restored[key] ?? "")).map(key => ({ key, field: simFieldLabels[key], oldValue: simDisplayValue(key, current[key]), newValue: simDisplayValue(key, restored[key]) }));
        if (!changes.length) return alert("Ці дані вже встановлені.");
        Object.assign(sim, restored);
        sim.history.unshift({ date: `${new Date().toLocaleString("uk-UA")} — відновлення`, before: current, after: simSnapshot(sim), changes });
        saveData();
        renderSimDetails(simId);
    };

    window.renderAddSim = function () {
        setView("Додати сімку", `
            <button class="secondary-btn back-inline" onclick="renderSims()">← Назад</button>
            <div class="form-section">
                <h3>Дані сімкарти</h3>
                <div class="form-grid">
                    <input id="simNumber" type="text" placeholder="Номер телефону">
                    <select id="simOperator"><option disabled selected value="">Оператор</option>${simOperators.map(operator => `<option>${operator}</option>`).join("")}</select>
                    <select id="simOwner"><option value="">Вільна сімка</option>${employeeOptions()}</select>
                    <select id="simStatus"><option>Активна</option><option>Неактивна</option><option>Заблокована</option><option>Втрачена</option></select>
                    <input id="simNotes" type="text" placeholder="Нотатки">
                </div>
            </div>
            <button onclick="addSim()">Зберегти сімку</button>
        `);
    };

    window.addSim = function () {
        const number = document.getElementById("simNumber").value.trim();
        const operator = document.getElementById("simOperator").value;
        if (!number || !operator) return alert("Вкажіть номер та оператора сімкарти.");
        if (db.sims.some(sim => sim.number === number)) return alert("Сімка з таким номером уже існує.");
        db.sims.push({
            id: nextId(db.sims),
            number,
            operator,
            ownerId: document.getElementById("simOwner").value ? Number(document.getElementById("simOwner").value) : null,
            status: document.getElementById("simStatus").value,
            notes: document.getElementById("simNotes").value.trim(),
            history: []
        });
        saveData();
        renderSims();
    };

    window.renderEditSim = function (simId) {
        const sim = db.sims.find(item => item.id === Number(simId));
        if (!sim) return;
        setView("Редагувати сімку", `
            <button class="secondary-btn back-inline" onclick="renderSimDetails(${sim.id})">← Назад</button>
            <div class="form-section">
                <h3>Дані сімкарти</h3>
                <div class="form-grid">
                    <input id="editSimNumber" type="text" value="${esc(sim.number)}" placeholder="Номер телефону">
                    <select id="editSimOperator">${simOperators.map(operator => `<option ${operator === sim.operator ? "selected" : ""}>${operator}</option>`).join("")}</select>
                    <select id="editSimOwner"><option value="">Вільна сімка</option>${db.employees.map(employee => `<option value="${employee.id}" ${employee.id === sim.ownerId ? "selected" : ""}>${esc(employee.name)} — ${esc(employee.department)}</option>`).join("")}</select>
                    <select id="editSimStatus">${["Активна", "Неактивна", "Заблокована", "Втрачена"].map(status => `<option ${status === sim.status ? "selected" : ""}>${status}</option>`).join("")}</select>
                    <input id="editSimNotes" type="text" value="${esc(sim.notes || "")}" placeholder="Нотатки">
                </div>
            </div>
            <button onclick="saveSimChanges(${sim.id})">Зберегти зміни</button>
        `);
    };

    window.saveSimChanges = function (simId) {
        const sim = db.sims.find(item => item.id === Number(simId));
        if (!sim) return;
        const number = document.getElementById("editSimNumber").value.trim();
        if (!number) return alert("Вкажіть номер сімкарти.");
        if (db.sims.some(item => item.id !== sim.id && item.number === number)) return alert("Сімка з таким номером уже існує.");
        sim.number = number;
        sim.operator = document.getElementById("editSimOperator").value;
        sim.ownerId = document.getElementById("editSimOwner").value ? Number(document.getElementById("editSimOwner").value) : null;
        sim.status = document.getElementById("editSimStatus").value;
        sim.notes = document.getElementById("editSimNotes").value.trim();
        saveData();
        renderSimDetails(sim.id);
    };

    window.deleteSim = function (simId) {
        const sim = db.sims.find(item => item.id === Number(simId));
        if (!sim || !confirm(`Видалити сімку ${sim.number}?`)) return;
        db.sims = db.sims.filter(item => item.id !== Number(simId));
        saveData();
        renderSims();
    };

    const renderers = {
        "Додати Співробітника": renderAddEmployee,
        "Звільнити Співробітника": renderFireEmployees,
        "Створити акаунт": () => renderCreateAccount(false),
        "Сімки": renderSims,
        "Акаунти": renderAccounts,
        "Відділи": renderDepartments,
        "Вільні акаунти": renderFreeAccounts
    };

    cards.forEach(card => {
        card.addEventListener("click", () => {
            const rect = card.getBoundingClientRect();
            const cardTitle = card.dataset.title;
            screen.style.setProperty("--x", `${rect.left + rect.width / 2}px`);
            screen.style.setProperty("--y", `${rect.top + rect.height / 2}px`);
            screen.style.background = getComputedStyle(card).backgroundColor;
            screen.style.visibility = "visible";
            (renderers[cardTitle] || (() => setView(cardTitle, "")))();
            requestAnimationFrame(() => {
                screen.classList.add("active");
                mainBlocks.classList.add("hidden");
            });
        });
    });

    window.closeScreen = function () {
        screen.classList.remove("active");
        setTimeout(() => {
            mainBlocks.classList.remove("hidden");
            screen.style.visibility = "hidden";
        }, 900);
    };
});
