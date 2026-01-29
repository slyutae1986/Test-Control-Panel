(function () {
  "use strict";

  /**
   * ✅ 目标（按你的要求）
   * - 首页数据来自 mock.json
   * - JS 读取 JSON 渲染 KPI / 行动中心（不写死在 HTML）
   *
   * ⚠️ 注意：直接双击 index.html（file://）时，浏览器可能会拦截 fetch 本地文件。
   * 解决方式：用一个本地静态服务器（见下方 toast 提示）。
   */

  const MOCK_URL = "./mock.json";

  document.addEventListener("click", (e) => {
    const el = e.target.closest("[data-action]");
    if (!el) return;
    const action = el.getAttribute("data-action");
    console.log("[action]", action);
    toast(`已触发操作：${action}`);
  });

  init().catch((err) => {
    console.error(err);
    toast("mock.json 加载失败：建议用本地静态服务器打开（例如 python -m http.server）");
  });

  async function init() {
    const data = await loadMock();

    renderContext(data);
    renderKpis(data.kpis || []);
    renderActionCenter(data.action_center || null);

    // 让项目下拉有点“真实感”
    bindProjectSelect(data.context?.project || "PROJECT A");
  }

  async function loadMock() {
    // 优先 fetch mock.json
    const res = await fetch(MOCK_URL, { cache: "no-store" });
    if (!res.ok) throw new Error(`Failed to fetch mock.json: ${res.status}`);
    return res.json();
  }

  function renderContext(data) {
    const ctx = data.context || {};
    const env = ctx.environment || { label: "-" };
    const user = ctx.user || {};

    // env tag
    const envTag = document.getElementById("envTag");
    if (envTag) envTag.textContent = `当前环境：${env.label || "-"}`;

    // user
    const userName = document.getElementById("userName");
    if (userName) userName.textContent = user.name || "-";

    const userRole = document.getElementById("userRole");
    if (userRole) userRole.textContent = `角色：${user.role || "-"}`;

    // action center header
    if (data.action_center?.title) {
      const acTitle = document.getElementById("acTitle");
      if (acTitle) acTitle.textContent = data.action_center.title;
    }
    if (data.action_center?.subtitle) {
      const acSubtitle = document.getElementById("acSubtitle");
      if (acSubtitle) acSubtitle.textContent = data.action_center.subtitle;
    }
  }

  function renderKpis(kpis) {
    const grid = document.getElementById("kpiGrid");
    if (!grid) return;
    grid.innerHTML = "";

    kpis.forEach((kpi) => {
      const card = document.createElement("div");
      card.className = "card";
      card.setAttribute("data-action", kpi.action || "");

      const statusPill = kpi.status
        ? `<span class="pill ${pillClass(kpi.status.type)}">${escapeHtml(kpi.status.label)}</span>`
        : "";

      const valuePart = kpi.value
        ? `${escapeHtml(kpi.value)} · ${statusPill}`
        : statusPill;

      card.innerHTML = `
        <div class="title">${escapeHtml(kpi.title || "")}</div>
        <div class="value">${valuePart}</div>
        <div class="meta-row">
          <span>${escapeHtml(kpi.meta_left || "")}</span>
          <span class="link">${escapeHtml(kpi.meta_right || "查看")}</span>
        </div>
      `;

      grid.appendChild(card);
    });
  }

  function renderActionCenter(ac) {
    const root = document.getElementById("actionCenterRoot");
    if (!root) return;

    if (!ac || !Array.isArray(ac.sections)) {
      root.innerHTML = `<div class="sub">暂无行动项</div>`;
      return;
    }

    root.innerHTML = "";

    ac.sections.forEach((sec) => {
      const secEl = document.createElement("div");
      secEl.className = "ac-section";

      const badge = sec.badge
        ? `<span class="pill ${pillClass(sec.badge.type)}">${escapeHtml(sec.badge.label)}</span>`
        : `<span class="pill">${" "}</span>`;

      secEl.innerHTML = `
        <div class="ac-title">${escapeHtml(sec.title || "")} ${badge}</div>
      `;

      (sec.items || []).forEach((it) => {
        const card = document.createElement("div");
        card.className = "ac-card";

        const pri = it.priority
          ? `<span class="pill ${pillClass(it.priority.type)}">${escapeHtml(it.priority.label)}</span>`
          : "";

        const actionsHtml = (it.actions || [])
          .map((a) => {
            const cls = a.type === "primary" ? "chip primary" : a.type === "danger" ? "chip danger" : "chip";
            return `<button class="${cls}" type="button" data-action="${escapeHtml(a.action || "")}">${escapeHtml(a.label || "")}</button>`;
          })
          .join("");

        card.innerHTML = `
          <div class="row">
            <div>
              <p class="title">${escapeHtml(it.title || "")}</p>
              <p class="desc">${escapeHtml(it.desc || "")}</p>
            </div>
            ${pri}
          </div>
          <div class="ac-actions">${actionsHtml}</div>
        `;

        secEl.appendChild(card);
      });

      root.appendChild(secEl);
    });
  }

  function bindProjectSelect(currentProject) {
    const select = document.getElementById("projectSelect");
    if (!select) return;

    const projects = ["PROJECT A", "PROJECT B", "PROJECT C"];
    select.innerHTML = projects
      .map((p) => `<option ${p === currentProject ? "selected" : ""}>${p}</option>`)
      .join("");

    select.addEventListener("change", () => {
      toast(`已切换项目：${select.value}（demo：未做真实刷新）`);
    });
  }

  function pillClass(type) {
    if (!type) return "";
    const t = String(type).toLowerCase();
    if (t === "ok") return "ok";
    if (t === "warn" || t === "warning") return "warn";
    if (t === "danger" || t === "error") return "danger";
    if (t === "running") return "running";
    return "";
  }

  // ====== utilities ======
  function escapeHtml(s) {
    return String(s ?? "")
      .replaceAll("&", "&amp;")
      .replaceAll("<", "&lt;")
      .replaceAll(">", "&gt;")
      .replaceAll('"', "&quot;")
      .replaceAll("'", "&#039;");
  }

  function toast(message) {
    const id = "toast__panel";
    let root = document.getElementById(id);
    if (!root) {
      root = document.createElement("div");
      root.id = id;
      root.style.position = "fixed";
      root.style.right = "16px";
      root.style.bottom = "16px";
      root.style.display = "flex";
      root.style.flexDirection = "column";
      root.style.gap = "10px";
      root.style.zIndex = "9999";
      document.body.appendChild(root);
    }

    const t = document.createElement("div");
    t.textContent = message;
    t.style.background = "rgba(15, 23, 42, 0.92)";
    t.style.color = "#fff";
    t.style.padding = "10px 12px";
    t.style.borderRadius = "12px";
    t.style.fontSize = "13px";
    t.style.fontWeight = "700";
    t.style.boxShadow = "0 12px 30px rgba(15,23,42,.18)";
    t.style.maxWidth = "420px";
    t.style.wordBreak = "break-word";

    root.appendChild(t);

    setTimeout(() => {
      t.style.opacity = "0";
      t.style.transform = "translateY(4px)";
      t.style.transition = "all .18s ease";
    }, 1800);

    setTimeout(() => {
      t.remove();
      if (root && root.childElementCount === 0) root.remove();
    }, 2100);
  }
})();
