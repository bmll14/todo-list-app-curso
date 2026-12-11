/* Lógica do front-end da POC de Triagem de Chamados */

const PRIORITY_BADGES = {
  "Crítica": "bg-rose-100 text-rose-800 border-rose-200",
  "Alta": "bg-orange-100 text-orange-800 border-orange-200",
  "Média": "bg-amber-100 text-amber-800 border-amber-200",
  "Baixa": "bg-slate-100 text-slate-700 border-slate-200",
};

const STATUS_BADGES = {
  "Aberto": "bg-blue-100 text-blue-800",
  "Em Atendimento": "bg-amber-100 text-amber-800",
  "Resolvido": "bg-emerald-100 text-emerald-800",
};

let cachedTickets = [];

function escapeHtml(value) {
  const div = document.createElement("div");
  div.textContent = value ?? "";
  return div.innerHTML;
}

function badge(label, classes) {
  return `<span class="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium border ${classes}">${escapeHtml(label)}</span>`;
}

function showToast(message, isError = false) {
  const toast = document.getElementById("toast");
  toast.textContent = message;
  toast.className = `fixed bottom-5 right-5 z-50 px-4 py-3 rounded-lg shadow-lg text-sm font-medium text-white ${
    isError ? "bg-rose-600" : "bg-emerald-600"
  }`;
  toast.classList.remove("hidden");
  setTimeout(() => toast.classList.add("hidden"), 3000);
}

async function api(url, options = {}) {
  const response = await fetch(url, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!response.ok) {
    const err = await response.json().catch(() => ({}));
    throw new Error(err.detail || "Erro na requisição");
  }
  if (response.status === 204) return null;
  return response.json();
}

/* Navegação por Abas */
function switchTab(tabName) {
  document.querySelectorAll(".tab-panel").forEach((el) => el.classList.add("hidden"));
  document.getElementById(`panel-${tabName}`).classList.remove("hidden");

  document.querySelectorAll(".tab-btn").forEach((btn) => {
    const active = btn.dataset.tab === tabName;
    btn.className = `tab-btn px-4 py-2.5 text-sm font-semibold rounded-lg transition ${
      active
        ? "bg-blue-950 text-white shadow-sm"
        : "text-blue-950 hover:bg-blue-950/10"
    }`;
  });

  if (tabName === "queue") {
    loadQueue();
  } else if (tabName === "rules") {
    loadRules();
  }
}

/* Aba 1: Abrir Chamado */
document.getElementById("ticket-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const payload = {
    requester_name: document.getElementById("requester_name").value,
    department: document.getElementById("department").value,
    title: document.getElementById("title").value,
    description: document.getElementById("description").value,
    reported_impact: document.getElementById("reported_impact").value,
  };

  try {
    const created = await api("/api/tickets", {
      method: "POST",
      body: JSON.stringify(payload),
    });
    document.getElementById("triage-result-card").classList.remove("hidden");
    document.getElementById("res-id").textContent = `#${created.id}`;
    document.getElementById("res-category").textContent = created.category;
    document.getElementById("res-priority").innerHTML = badge(
      created.priority,
      PRIORITY_BADGES[created.priority] || PRIORITY_BADGES["Média"]
    );
    document.getElementById("res-queue").textContent = created.queue;
    e.target.reset();
    showToast(`Chamado #${created.id} criado e triado!`);
  } catch (err) {
    showToast(err.message, true);
  }
});

/* Aba 2: Fila de Triagem */
async function loadQueue() {
  const params = new URLSearchParams();
  const q = document.getElementById("filter-q").value.trim();
  const status = document.getElementById("filter-status").value;
  const priority = document.getElementById("filter-priority").value;
  const category = document.getElementById("filter-category").value;

  if (q) params.set("q", q);
  if (status) params.set("status", status);
  if (priority) params.set("priority", priority);
  if (category) params.set("category", category);

  try {
    const [stats, tickets] = await Promise.all([
      api("/api/stats"),
      api(`/api/tickets?${params.toString()}`),
    ]);
    cachedTickets = tickets;

    document.getElementById("kpi-abertos").textContent = stats.abertos;
    document.getElementById("kpi-criticos").textContent = stats.criticos_altos;
    document.getElementById("kpi-atendimento").textContent = stats.em_atendimento;
    document.getElementById("kpi-resolvidos").textContent = stats.resolvidos;

    const tbody = document.getElementById("tickets-tbody");
    if (!tickets.length) {
      tbody.innerHTML = `<tr><td colspan="6" class="px-4 py-8 text-center text-slate-500">Nenhum chamado encontrado com os filtros atuais.</td></tr>`;
      return;
    }

    tbody.innerHTML = tickets
      .map(
        (t) => `
      <tr class="hover:bg-slate-50">
        <td class="px-4 py-3 font-medium text-slate-500">#${t.id}</td>
        <td class="px-4 py-3">
          <div class="font-medium text-slate-900">${escapeHtml(t.title)}</div>
          <div class="text-xs text-slate-500">${escapeHtml(t.requester_name)} &bull; ${escapeHtml(t.department)}</div>
        </td>
        <td class="px-4 py-3">
          <div class="text-slate-900">${escapeHtml(t.category)}</div>
          <div class="text-xs text-indigo-600">${escapeHtml(t.queue)}</div>
        </td>
        <td class="px-4 py-3">
          ${badge(t.priority, PRIORITY_BADGES[t.priority] || PRIORITY_BADGES["Média"])}
          ${t.is_manual_override ? '<span class="ml-1 text-[10px] text-slate-400">(manual)</span>' : ""}
        </td>
        <td class="px-4 py-3">
          <span class="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${
            STATUS_BADGES[t.status] || "bg-slate-100 text-slate-700"
          }">${escapeHtml(t.status)}</span>
        </td>
        <td class="px-4 py-3 text-right">
          <button data-open-ticket="${t.id}" class="text-indigo-600 hover:text-indigo-800 font-medium text-xs">
            Detalhes / Triar
          </button>
        </td>
      </tr>`
      )
      .join("");
  } catch (err) {
    showToast(err.message, true);
  }
}

["filter-q", "filter-status", "filter-priority", "filter-category"].forEach((id) => {
  document.getElementById(id).addEventListener("input", loadQueue);
});

document.getElementById("btn-clear-filters").addEventListener("click", () => {
  document.getElementById("filter-q").value = "";
  document.getElementById("filter-status").value = "";
  document.getElementById("filter-priority").value = "";
  document.getElementById("filter-category").value = "";
  loadQueue();
});

/* Modal de Reclassificação */
function openTicketModal(ticketId) {
  const ticket = cachedTickets.find((t) => t.id === ticketId);
  if (!ticket) return;

  document.getElementById("edit-ticket-id").value = ticket.id;
  document.getElementById("modal-id").textContent = `Chamado #${ticket.id}`;
  document.getElementById("modal-title").textContent = ticket.title;
  document.getElementById("modal-meta").textContent = `${ticket.requester_name} (${ticket.department}) • Impacto: ${ticket.reported_impact}`;
  document.getElementById("modal-description").textContent = ticket.description;
  document.getElementById("modal-reason").textContent = ticket.triage_reason;

  document.getElementById("edit-status").value = ticket.status;
  document.getElementById("edit-priority").value = ticket.priority;
  document.getElementById("edit-category").value = ticket.category;
  document.getElementById("edit-queue").value = ticket.queue;
  document.getElementById("edit-note").value = ticket.manual_note || "";

  document.getElementById("ticket-modal").classList.remove("hidden");
}

function closeTicketModal() {
  document.getElementById("ticket-modal").classList.add("hidden");
}

document.getElementById("tickets-tbody").addEventListener("click", (e) => {
  const btn = e.target.closest("[data-open-ticket]");
  if (btn) openTicketModal(Number(btn.dataset.openTicket));
});

document.getElementById("modal-close").addEventListener("click", closeTicketModal);
document.getElementById("modal-cancel").addEventListener("click", closeTicketModal);

document.getElementById("reclassify-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const id = document.getElementById("edit-ticket-id").value;
  const payload = {
    status: document.getElementById("edit-status").value,
    priority: document.getElementById("edit-priority").value,
    category: document.getElementById("edit-category").value,
    queue: document.getElementById("edit-queue").value,
    manual_note: document.getElementById("edit-note").value,
  };
  try {
    await api(`/api/tickets/${id}`, {
      method: "PATCH",
      body: JSON.stringify(payload),
    });
    closeTicketModal();
    loadQueue();
    showToast(`Chamado #${id} atualizado!`);
  } catch (err) {
    showToast(err.message, true);
  }
});

/* Aba 3: Regras & Simulador */
async function loadRules() {
  try {
    const rules = await api("/api/rules");
    const tbody = document.getElementById("rules-tbody");
    tbody.innerHTML = rules
      .map(
        (r) => `
      <tr class="hover:bg-slate-50 ${r.active ? "" : "opacity-55"}">
        <td class="px-4 py-3 font-medium text-slate-900">${escapeHtml(r.name)}</td>
        <td class="px-4 py-3 text-xs text-slate-600">${escapeHtml(r.keywords)}</td>
        <td class="px-4 py-3">
          <div class="text-slate-900">${escapeHtml(r.category)}</div>
          <div class="text-xs text-indigo-600">${escapeHtml(r.queue)}</div>
        </td>
        <td class="px-4 py-3 font-semibold text-slate-700">+${r.weight}</td>
        <td class="px-4 py-3">
          <button data-toggle-rule="${r.id}" data-active="${r.active}"
            class="px-2.5 py-0.5 rounded-full text-xs font-medium ${
              r.active ? "bg-emerald-100 text-emerald-800" : "bg-slate-200 text-slate-600"
            }">
            ${r.active ? "Ativa" : "Inativa"}
          </button>
        </td>
        <td class="px-4 py-3 text-right">
          <button data-delete-rule="${r.id}" class="text-rose-600 hover:text-rose-800 text-xs font-medium">
            Excluir
          </button>
        </td>
      </tr>`
      )
      .join("");
  } catch (err) {
    showToast(err.message, true);
  }
}

document.getElementById("simulate-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  try {
    const res = await api("/api/triage/simulate", {
      method: "POST",
      body: JSON.stringify({
        title: document.getElementById("sim-title").value,
        description: document.getElementById("sim-description").value,
        reported_impact: document.getElementById("sim-impact").value,
      }),
    });
    const out = document.getElementById("sim-output");
    out.classList.remove("hidden");
    out.innerHTML = `
      <div><strong>Categoria:</strong> ${escapeHtml(res.category)} &bull; <strong>Fila:</strong> ${escapeHtml(res.queue)} &bull; <strong>Prioridade:</strong> ${escapeHtml(res.priority)} (Score: ${res.score})</div>
      <div class="text-slate-600">${escapeHtml(res.reason)}</div>
    `;
  } catch (err) {
    showToast(err.message, true);
  }
});

document.getElementById("rule-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  try {
    await api("/api/rules", {
      method: "POST",
      body: JSON.stringify({
        name: document.getElementById("rule-name").value,
        keywords: document.getElementById("rule-keywords").value,
        category: document.getElementById("rule-category").value,
        queue: document.getElementById("rule-queue").value,
        weight: Number(document.getElementById("rule-weight").value),
        active: true,
      }),
    });
    e.target.reset();
    loadRules();
    showToast("Regra adicionada!");
  } catch (err) {
    showToast(err.message, true);
  }
});

document.getElementById("rules-tbody").addEventListener("click", async (e) => {
  const toggleBtn = e.target.closest("[data-toggle-rule]");
  if (toggleBtn) {
    const id = toggleBtn.dataset.toggleRule;
    const isActive = toggleBtn.dataset.active === "true";
    try {
      await api(`/api/rules/${id}`, {
        method: "PATCH",
        body: JSON.stringify({ active: !isActive }),
      });
      loadRules();
      showToast("Status da regra atualizado!");
    } catch (err) {
      showToast(err.message, true);
    }
    return;
  }

  const deleteBtn = e.target.closest("[data-delete-rule]");
  if (deleteBtn) {
    const id = deleteBtn.dataset.deleteRule;
    try {
      await api(`/api/rules/${id}`, { method: "DELETE" });
      loadRules();
      showToast("Regra removida.");
    } catch (err) {
      showToast(err.message, true);
    }
  }
});

/* Inicialização */
document.querySelectorAll(".tab-btn").forEach((btn) => {
  btn.addEventListener("click", () => switchTab(btn.dataset.tab));
});
switchTab("open");
