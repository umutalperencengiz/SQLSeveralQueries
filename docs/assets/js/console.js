/* COM2058 · SQL Labs — in-browser SQLite console */
(() => {
  "use strict";

  const content = window.SQL_CONTENT;
  if (!content) {
    console.error("SQL_CONTENT is missing. content.js failed to load.");
    return;
  }

  const labs = content.labs;
  const queries = content.queries;
  const tableMeta = content.tables;
  const queryById = new Map(queries.map((q) => [q.id, q]));
  const labById = new Map(labs.map((l) => [l.id, l]));

  const $ = (selector, root = document) => root.querySelector(selector);
  const $$ = (selector, root = document) => Array.from(root.querySelectorAll(selector));

  const el = {
    header: $("#site-header"),
    nav: $("#site-nav"),
    navToggle: $("#nav-toggle"),
    filters: $("#lab-filters"),
    search: $("#query-search"),
    queryList: $("#query-list"),
    queryCount: $("#query-count"),
    editor: $("#sql-editor"),
    lineNumbers: $("#line-numbers"),
    run: $("#run-query"),
    reset: $("#db-reset"),
    context: $("#editor-context"),
    note: $("#query-note"),
    engine: $("#engine-state"),
    status: $("#result-status"),
    result: $("#result-area"),
    copy: $("#copy-result"),
    csv: $("#download-csv"),
    schemaList: $("#schema-list"),
    schemaDetail: $("#schema-detail"),
    labIndex: $("#lab-index"),
    labsList: $("#labs-list"),
    lightbox: $("#lightbox"),
    lightboxImg: $("#lightbox-img"),
    lightboxCaption: $("#lightbox-caption"),
    lightboxClose: $("#lightbox-close"),
    toast: $("#toast"),
  };

  const DEFAULT_ID = "l3-2";
  const ROW_LIMIT = 300;
  const pad = (n) => String(n).padStart(2, "0");

  let SQL = null;
  let db = null;
  let seedBytes = null;
  let ready = false;
  let current = null;
  let currentTable = null;
  let lastResult = null;
  let activeLab = "all";
  let searchTerm = "";
  let pendingAction = null;

  /* ------------------------------------------------------------------ toast */

  let toastTimer = null;
  window.showToast = function showToast(message) {
    if (!el.toast) return;
    el.toast.textContent = message;
    el.toast.classList.add("show");
    window.clearTimeout(toastTimer);
    toastTimer = window.setTimeout(() => el.toast.classList.remove("show"), 2200);
  };

  /* ------------------------------------------------------------------ utils */

  function escapeHtml(value) {
    return String(value)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function highlightSql(sql) {
    const keywords = [
      "SELECT", "FROM", "WHERE", "GROUP", "BY", "HAVING", "ORDER", "LIMIT",
      "OFFSET", "JOIN", "LEFT", "RIGHT", "INNER", "OUTER", "ON", "AS", "AND",
      "OR", "NOT", "IN", "BETWEEN", "LIKE", "IS", "NULL", "DISTINCT", "UNION",
      "ALL", "EXISTS", "CASE", "WHEN", "THEN", "ELSE", "END", "ASC", "DESC",
      "CREATE", "TABLE", "INSERT", "INTO", "VALUES", "UPDATE", "SET", "DELETE",
      "PRIMARY", "KEY", "FOREIGN", "REFERENCES", "COUNT", "SUM", "AVG", "MIN",
      "MAX", "ROUND", "LOWER", "UPPER", "WITH", "OVER", "PARTITION",
    ];
    const pattern = new RegExp(
      "(--[^\\n]*)|('(?:''|[^'])*')|\\b(" + keywords.join("|") + ")\\b|\\b(\\d+(?:\\.\\d+)?)\\b",
      "gi"
    );
    let out = "";
    let last = 0;
    let match;
    while ((match = pattern.exec(sql)) !== null) {
      out += escapeHtml(sql.slice(last, match.index));
      if (match[1]) {
        out += `<span class="tok-com">${escapeHtml(match[1])}</span>`;
      } else if (match[2]) {
        out += `<span class="tok-str">${escapeHtml(match[2])}</span>`;
      } else if (match[3]) {
        out += `<span class="tok-kw">${escapeHtml(match[3])}</span>`;
      } else if (match[4]) {
        out += `<span class="tok-num">${escapeHtml(match[4])}</span>`;
      }
      last = pattern.lastIndex;
    }
    out += escapeHtml(sql.slice(last));
    return out;
  }

  function copyText(text) {
    if (!text) return Promise.resolve(false);
    if (navigator.clipboard && window.isSecureContext) {
      return navigator.clipboard.writeText(text).then(
        () => {
          window.showToast("Copied to clipboard");
          return true;
        },
        () => fallbackCopy(text)
      );
    }
    return Promise.resolve(fallbackCopy(text));
  }

  function fallbackCopy(text) {
    const area = document.createElement("textarea");
    area.value = text;
    area.setAttribute("readonly", "");
    area.style.position = "fixed";
    area.style.opacity = "0";
    document.body.appendChild(area);
    area.select();
    let ok = false;
    try {
      ok = document.execCommand("copy");
    } catch (error) {
      ok = false;
    }
    document.body.removeChild(area);
    if (ok) window.showToast("Copied to clipboard");
    return ok;
  }

  function setStatus(html) {
    el.status.innerHTML = html;
  }

  function setEngine(state, text) {
    el.engine.className = "engine-state" + (state ? " " + state : "");
    el.engine.textContent = text;
  }

  function scrollToConsole() {
    const target = $("#console");
    if (target) target.scrollIntoView({ behavior: "smooth", block: "start" });
  }

  /* ------------------------------------------------------------------ query rail */

  function labShort(lab) {
    return lab.kicker.split("·")[0].trim();
  }

  function renderFilters() {
    const usable = labs.filter((lab) => queries.some((q) => q.lab === lab.id));
    const parts = [`<button class="chip active" type="button" data-lab="all">All</button>`];
    usable.forEach((lab) => {
      parts.push(
        `<button class="chip" type="button" data-lab="${lab.id}" title="${escapeHtml(lab.title)}">${pad(lab.id)}</button>`
      );
    });
    el.filters.innerHTML = parts.join("");
  }

  function queryMatches(item, term) {
    if (!term) return true;
    const haystack = `${item.title} ${item.sql} ${item.note} lab ${item.lab}`.toLowerCase();
    return term
      .toLowerCase()
      .split(/\s+/)
      .filter(Boolean)
      .every((word) => haystack.includes(word));
  }

  function renderQueryList() {
    const term = searchTerm.trim();
    const visible = queries.filter(
      (item) => (activeLab === "all" || item.lab === Number(activeLab)) && queryMatches(item, term)
    );

    el.queryCount.textContent = String(visible.length);

    if (!visible.length) {
      el.queryList.innerHTML =
        '<p class="rail-empty">No query matches that search.<br>Try “join”, “group” or a lab number.</p>';
      return;
    }

    const groups = new Map();
    visible.forEach((item) => {
      if (!groups.has(item.lab)) groups.set(item.lab, []);
      groups.get(item.lab).push(item);
    });

    const html = [];
    groups.forEach((items, labId) => {
      const lab = labById.get(labId);
      html.push(`<div class="query-group">
        <div class="query-group-label"><span>Lab ${pad(labId)} · ${escapeHtml(labShort(lab))}</span><span>${items.length}</span></div>`);
      items.forEach((item) => {
        const active = current && current.id === item.id ? " active" : "";
        const kind = item.kind === "exercise" ? "exercise" : "";
        html.push(`<button class="query-item${active}" type="button" data-query-id="${item.id}">
          <span class="qi-dot ${kind}" aria-hidden="true"></span>
          <span><span class="qi-title">${escapeHtml(item.title)}</span><span class="qi-kind">${item.kind === "exercise" ? "exercise" : "example"}</span></span>
        </button>`);
      });
      html.push("</div>");
    });

    el.queryList.innerHTML = html.join("");
  }

  function markActiveQuery() {
    $$(".query-item", el.queryList).forEach((button) => {
      button.classList.toggle("active", Boolean(current && button.dataset.queryId === current.id));
    });
  }

  function setEditor(sql) {
    el.editor.value = sql;
    updateGutter();
    el.editor.scrollTop = 0;
    el.editor.scrollLeft = 0;
  }

  function updateGutter() {
    const lines = el.editor.value.split("\n").length;
    let text = "";
    for (let i = 1; i <= lines; i += 1) text += i + "\n";
    el.lineNumbers.textContent = text.trimEnd();
    el.lineNumbers.scrollTop = el.editor.scrollTop;
  }

  function setContext(label) {
    el.context.textContent = label;
  }

  function setNote(text) {
    el.note.textContent = text;
  }

  function loadById(id, options = {}) {
    const item = queryById.get(id);
    if (!item) return;

    let filterChanged = false;
    if (activeLab !== "all" && Number(activeLab) !== item.lab) {
      activeLab = "all";
      filterChanged = true;
      $$(".chip", el.filters).forEach((chip) => chip.classList.toggle("active", chip.dataset.lab === "all"));
    }

    current = item;
    setEditor(item.sql);
    setContext(`Lab ${pad(item.lab)} · ${labById.get(item.lab).title} · ${item.title}`);
    setNote(item.note);
    if (filterChanged) renderQueryList();
    else markActiveQuery();
    if (options.scroll) scrollToConsole();

    if (!ready) {
      pendingAction = () => runCurrent();
      return;
    }
    if (options.run !== false) runCurrent();
  }

  function loadSql(sql, options = {}) {
    current = null;
    setEditor(sql);
    setContext(options.context || "custom.sql");
    setNote(options.note || "A custom query. Edit it freely — the database is your sandbox.");
    markActiveQuery();
    if (options.scroll) scrollToConsole();
    if (!ready) {
      pendingAction = () => runCurrent();
      return;
    }
    if (options.run !== false) runCurrent();
  }

  /* ------------------------------------------------------------------ results */

  function formatNumber(value) {
    if (Number.isInteger(value)) return value.toLocaleString("en-US");
    return value.toLocaleString("en-US", { maximumFractionDigits: 4 });
  }

  function cellMarkup(value) {
    if (value === null || value === undefined) {
      return '<td class="cell-null">NULL</td>';
    }
    if (typeof value === "number") {
      return `<td class="cell-num" title="${escapeHtml(String(value))}">${escapeHtml(formatNumber(value))}</td>`;
    }
    if (value instanceof Uint8Array) {
      return `<td class="cell-null">BLOB (${value.length} bytes)</td>`;
    }
    const raw = String(value);
    const shown = raw.length > 160 ? raw.slice(0, 157) + "…" : raw;
    return `<td title="${escapeHtml(raw)}">${escapeHtml(shown)}</td>`;
  }

  function tableMarkup(columns, values, options = {}) {
    const limit = options.limit || values.length;
    const rows = values.slice(0, limit);
    const head = `<thead><tr>${options.index === false ? "" : '<th class="row-no">#</th>'}${columns
      .map((column) => `<th scope="col">${escapeHtml(column)}</th>`)
      .join("")}</tr></thead>`;
    const body = rows
      .map((row, index) => {
        const cells = row.map(cellMarkup).join("");
        return `<tr>${options.index === false ? "" : `<td class="row-no">${index + 1}</td>`}${cells}</tr>`;
      })
      .join("");
    return `<table class="result-table">${head}<tbody>${body}</tbody></table>`;
  }

  function renderResult(set, ms, statementCount) {
    const { columns, values } = set;
    const total = values.length;
    const shown = Math.min(total, ROW_LIMIT);
    const suffix = statementCount > 1 ? " · last of " + statementCount + " statements" : "";
    const status =
      total > ROW_LIMIT
        ? `<b>${shown} of ${total} rows</b> · ${ms.toFixed(2)} ms${suffix}`
        : `<b>${total} row${total === 1 ? "" : "s"}</b> · ${ms.toFixed(2)} ms${suffix}`;
    setStatus(status);

    const note =
      total > ROW_LIMIT
        ? `<div class="result-note">Showing the first ${ROW_LIMIT} rows — the CSV export contains all ${total}.</div>`
        : "";
    el.result.innerHTML =
      (total === 0
        ? `<div class="result-empty">The query ran successfully and returned no rows.<br>That can be a correct answer — try a wider filter.</div>`
        : tableMarkup(columns, values, { limit: ROW_LIMIT })) + note;

    lastResult = { columns, values };
    el.copy.disabled = total === 0;
    el.csv.disabled = total === 0;
  }

  function renderSuccess(message) {
    lastResult = null;
    el.copy.disabled = true;
    el.csv.disabled = true;
    setStatus("<b>Statement executed</b> · 0 rows returned");
    el.result.innerHTML = `<div class="success-panel">
      <span class="success-mark"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m5 12 4 4L19 6"></path></svg></span>
      <strong>${escapeHtml(message)}</strong>
      <span>The in-memory database is updated for this tab.</span>
    </div>`;
  }

  function renderError(error) {
    lastResult = null;
    el.copy.disabled = true;
    el.csv.disabled = true;
    setStatus("<b>Query failed</b>");
    el.result.innerHTML = `<div class="sql-error" role="alert">
      <strong>SQLite says</strong>
      <pre>${escapeHtml(error.message || String(error))}</pre>
      <p>Check the spelling of table and column names, quote text with single quotes, and end the statement with a semicolon.</p>
    </div>`;
  }

  function runCurrent() {
    if (!ready) return;
    const sql = el.editor.value.trim();
    if (!sql) {
      setNote("Write a query first — the editor is empty.");
      return;
    }
    const preset = current && sql === current.sql.trim();
    if (preset) setNote(current.note);
    else setNote("A custom query. Edit it freely — the database is your sandbox.");

    const started = performance.now();
    try {
      const sets = db.exec(sql);
      const ms = performance.now() - started;
      if (!sets.length) {
        const modified = typeof db.getRowsModified === "function" ? db.getRowsModified() : 0;
        renderSuccess(modified ? `${modified} row${modified === 1 ? "" : "s"} changed` : "Statement executed");
        return;
      }
      const last = sets[sets.length - 1];
      renderResult(last, ms, sets.length);
      el.result.scrollTop = 0;
    } catch (error) {
      renderError(error);
      console.error("SQL error:", error);
    }
  }

  function resultToDelimited(delimiter) {
    if (!lastResult) return "";
    const escapeCell = (value) => {
      if (value === null || value === undefined) return "";
      let text = String(value);
      if (delimiter === ",") {
        if (/[",\n\r]/.test(text)) text = '"' + text.replace(/"/g, '""') + '"';
      } else {
        text = text.replace(/\t/g, " ").replace(/\r?\n/g, " ");
      }
      return text;
    };
    const lines = [lastResult.columns.map(escapeCell).join(delimiter)];
    lastResult.values.forEach((row) => lines.push(row.map(escapeCell).join(delimiter)));
    return lines.join("\r\n");
  }

  /* ------------------------------------------------------------------ schema browser */

  function rowsIn(table) {
    try {
      const result = db.exec(`SELECT COUNT(*) FROM "${table}"`);
      return result[0].values[0][0];
    } catch (error) {
      return 0;
    }
  }

  function renderSchemaList() {
    const result = db.exec("SELECT name FROM sqlite_master WHERE type = 'table' ORDER BY name");
    const names = result.length ? result[0].values.map((row) => row[0]) : [];
    const groups = new Map();

    names.forEach((name) => {
      const meta = tableMeta[name] || { lab: 0, label: name, blurb: "" };
      if (!groups.has(meta.lab)) groups.set(meta.lab, []);
      groups.get(meta.lab).push({ name, meta, count: rowsIn(name) });
    });

    const html = [];
    Array.from(groups.keys())
      .sort((a, b) => a - b)
      .forEach((labId) => {
        html.push(`<div class="schema-group"><div class="schema-group-label">Lab ${pad(labId)}</div>`);
        groups.get(labId).forEach(({ name, meta, count }) => {
          html.push(`<button class="schema-item" type="button" data-table="${name}" title="SQL table: ${name}">
            <span>${escapeHtml(meta.label || name)}</span><span class="schema-count">${count}</span>
          </button>`);
        });
        html.push("</div>");
      });

    el.schemaList.innerHTML = html.join("");
    if (currentTable) markActiveTable(currentTable);
  }

  function markActiveTable(name) {
    $$(".schema-item", el.schemaList).forEach((button) => {
      button.classList.toggle("active", button.dataset.table === name);
    });
  }

  function showTable(name) {
    if (!ready || !db) return;
    const meta = tableMeta[name];
    if (!meta) return;
    currentTable = name;
    markActiveTable(name);

    const info = db.exec(`PRAGMA table_info("${name}")`);
    const columns = info.length
      ? info[0].values.map((row) => ({
          name: row[1],
          type: row[2] || "—",
          notnull: Boolean(row[3]),
          pk: Number(row[5]),
        }))
      : [];

    const sample = db.exec(`SELECT * FROM "${name}" LIMIT 5`);
    const sampleColumns = sample.length ? sample[0].columns : columns.map((column) => column.name);
    const sampleValues = sample.length ? sample[0].values : [];

    let ddl = "";
    try {
      const ddlResult = db.exec(
        `SELECT sql FROM sqlite_master WHERE type = 'table' AND name = '${name.replace(/'/g, "''")}'`
      );
      ddl = ddlResult.length ? ddlResult[0].values[0][0] || "" : "";
    } catch (error) {
      ddl = "";
    }

    const refs = [];
    Object.entries(tableMeta).forEach(([table, tableInfo]) => {
      Object.entries(tableInfo.fks || {}).forEach(([column, target]) => {
        if (target.split(".")[0] === name) refs.push(`${table}.${column}`);
      });
    });

    const columnRows = columns
      .map((column) => {
        const isPk = meta.pk.includes(column.name) || column.pk > 0;
        const fk = (meta.fks || {})[column.name];
        const key = isPk
          ? '<span class="key">PK</span>'
          : fk
          ? '<span class="key">FK</span>'
          : "—";
        const ref = fk ? `<span class="ref">→ ${escapeHtml(fk)}</span>` : "—";
        return `<tr><td>${escapeHtml(column.name)}</td><td class="type">${escapeHtml(column.type)}${column.notnull ? " · not null" : ""}</td><td>${key}</td><td>${ref}</td></tr>`;
      })
      .join("");

    const pkBadge = meta.pk && meta.pk.length
      ? `<span class="badge pk">PK ${escapeHtml(meta.pk.join(", "))}</span>`
      : '<span class="badge">no primary key</span>';
    const fkCount = Object.keys(meta.fks || {}).length;

    el.schemaDetail.innerHTML = `
      <p class="eyebrow">Lab ${pad(meta.lab)} · table ${escapeHtml(name)}</p>
      <div class="schema-detail-head">
        <div>
          <h3>${escapeHtml(meta.label || name)}</h3>
          <p class="schema-blurb">${escapeHtml(meta.blurb || "")}</p>
        </div>
        <div class="schema-actions">
          <button class="icon-btn" type="button" data-table-select="${escapeHtml(name)}">SELECT *</button>
          <button class="icon-btn" type="button" data-copy-ddl="${escapeHtml(name)}">Copy CREATE</button>
        </div>
      </div>
      <div class="badges">
        <span class="badge">${rowsIn(name)} rows</span>
        <span class="badge">${columns.length} columns</span>
        ${pkBadge}
        ${fkCount ? `<span class="badge fk">${fkCount} foreign key${fkCount === 1 ? "" : "s"}</span>` : ""}
      </div>
      <div class="schema-subhead"><h4>Columns</h4><span>declared types</span></div>
      <div class="schema-table-wrap">
        <table class="schema-table">
          <thead><tr><th>Name</th><th>Type</th><th>Key</th><th>References</th></tr></thead>
          <tbody>${columnRows}</tbody>
        </table>
      </div>
      ${refs.length ? `<p class="console-footnote">Referenced by ${refs.map((ref) => `<code>${escapeHtml(ref)}</code>`).join(", ")}.</p>` : ""}
      <div class="schema-subhead"><h4>Sample rows</h4><span>first ${Math.min(5, sampleValues.length)} of ${rowsIn(name)}</span></div>
      <div class="schema-table-wrap">
        ${sampleValues.length ? tableMarkup(sampleColumns, sampleValues, { index: false }) : '<div class="result-empty">This table is empty.</div>'}
      </div>
      ${ddl ? `<details class="ddl"><summary>CREATE statement</summary><pre>${escapeHtml(ddl)}</pre></details>` : ""}
    `;

    const selectButton = $("[data-table-select]", el.schemaDetail);
    if (selectButton) {
      selectButton.addEventListener("click", () => {
        loadSql(`SELECT *\nFROM "${name}"\nLIMIT 25;`, {
          context: `Schema · ${meta.label || name}`,
          note: `The first 25 rows of ${meta.label || name}. Remove the LIMIT to see everything.`,
          scroll: true,
          run: true,
        });
      });
    }

    const copyButton = $("[data-copy-ddl]", el.schemaDetail);
    if (copyButton) {
      copyButton.addEventListener("click", () => copyText(ddl || `-- No CREATE statement for ${name}`));
    }
  }

  /* ------------------------------------------------------------------ boot */

  async function boot() {
    renderFilters();
    renderQueryList();
    updateGutter();

    if (location.protocol === "file:") {
      fatal(
        "This demo needs a local web server. From the docs folder run `python -m http.server 5055`, then open http://127.0.0.1:5055/."
      );
      return;
    }

    if (typeof window.initSqlJs !== "function") {
      fatal("The SQLite engine (sql-wasm.js) did not load. Check your connection or the vendor folder.");
      return;
    }

    try {
      setEngine("", "booting engine…");
      SQL = await window.initSqlJs({
        locateFile: (file) => new URL(`assets/vendor/${file}`, document.baseURI).href,
      });
      const response = await fetch("assets/data/com2058.sqlite");
      if (!response.ok) throw new Error(`Could not load the database (HTTP ${response.status}).`);
      seedBytes = new Uint8Array(await response.arrayBuffer());
      db = new SQL.Database(seedBytes);
      ready = true;
      el.run.disabled = false;

      const tableCount = db.exec("SELECT COUNT(*) FROM sqlite_master WHERE type = 'table'")[0].values[0][0];
      setEngine("ready", `SQLite ready · ${tableCount} tables`);
      renderSchemaList();
      showTable("employee");

      if (pendingAction) {
        const action = pendingAction;
        pendingAction = null;
        action();
      } else {
        loadById(DEFAULT_ID, { run: true });
      }

      window.dispatchEvent(new CustomEvent("sql:ready", { detail: { tables: tableCount, queries: queries.length } }));
    } catch (error) {
      console.error("Engine boot failed:", error);
      fatal(
        "The SQLite engine could not start. " +
          (error && error.message ? error.message : "Unknown error.") +
          " If you opened the file directly, serve the folder with `python -m http.server 5055` instead."
      );
    }
  }

  function fatal(message) {
    ready = false;
    deactivate();
    setEngine("error", "engine unavailable");
    setStatus("<b>Engine unavailable</b>");
    setNote(message);
    el.result.innerHTML = `<div class="sql-error" role="alert">
      <strong>Engine unavailable</strong>
      <pre>${escapeHtml(message)}</pre>
    </div>`;
    el.schemaDetail.innerHTML = `<div class="schema-placeholder">
      <strong>Schema needs the engine</strong>
      <span>${escapeHtml(message)}</span>
    </div>`;
  }

  function deactivate() {
    el.run.disabled = true;
    el.copy.disabled = true;
    el.csv.disabled = true;
  }

  /* ------------------------------------------------------------------ events */

  el.filters.addEventListener("click", (event) => {
    const chip = event.target.closest(".chip");
    if (!chip) return;
    activeLab = chip.dataset.lab;
    $$(".chip", el.filters).forEach((button) => button.classList.toggle("active", button === chip));
    renderQueryList();
  });

  el.queryList.addEventListener("click", (event) => {
    const button = event.target.closest("[data-query-id]");
    if (!button) return;
    loadById(button.dataset.queryId, { run: true });
  });

  let searchTimer = null;
  el.search.addEventListener("input", () => {
    window.clearTimeout(searchTimer);
    searchTimer = window.setTimeout(() => {
      searchTerm = el.search.value;
      renderQueryList();
    }, 90);
  });

  el.search.addEventListener("keydown", (event) => {
    if (event.key !== "Enter") return;
    event.preventDefault();
    const first = $(".query-item", el.queryList);
    if (first) loadById(first.dataset.queryId, { run: true });
  });

  el.run.addEventListener("click", runCurrent);

  el.reset.addEventListener("click", () => {
    if (!SQL || !seedBytes) return;
    try {
      if (db) db.close();
      db = new SQL.Database(seedBytes);
      ready = true;
      lastResult = null;
      el.copy.disabled = true;
      el.csv.disabled = true;
      renderSchemaList();
      if (currentTable) showTable(currentTable);
      const tableCount = db.exec("SELECT COUNT(*) FROM sqlite_master WHERE type = 'table'")[0].values[0][0];
      setEngine("ready", `SQLite ready · ${tableCount} tables`);

      if (current) {
        setEditor(current.sql);
        runCurrent();
      } else {
        setStatus("<b>Database reset</b> · seed data restored");
        setNote("The database is back to its seed state. Run a query to see the results.");
        el.result.innerHTML = `<div class="result-placeholder">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" aria-hidden="true"><ellipse cx="12" cy="5.5" rx="7" ry="3"></ellipse><path d="M5 5.5v6c0 1.66 3.13 3 7 3s7-1.34 7-3v-6"></path><path d="M5 11.5v6c0 1.66 3.13 3 7 3s7-1.34 7-3v-6"></path></svg>
          <strong>Seed data restored</strong>
          <span>Every table is back to its original rows. Run a query from the library or write your own.</span>
        </div>`;
      }
      window.showToast("Database restored to the seed data");
    } catch (error) {
      console.error("Reset failed:", error);
      window.showToast("Could not reset the database");
    }
  });

  el.editor.addEventListener("input", () => {
    updateGutter();
    if (current && el.editor.value !== current.sql) {
      current = null;
      setContext("custom.sql");
      markActiveQuery();
    }
  });

  el.editor.addEventListener("scroll", () => {
    el.lineNumbers.scrollTop = el.editor.scrollTop;
  });

  el.editor.addEventListener("keydown", (event) => {
    if (event.key === "Tab" && !event.ctrlKey && !event.metaKey && !event.altKey) {
      event.preventDefault();
      const start = el.editor.selectionStart;
      const end = el.editor.selectionEnd;
      const value = el.editor.value;
      if (window.document.execCommand) {
        document.execCommand("insertText", false, "  ");
      } else {
        el.editor.value = value.slice(0, start) + "  " + value.slice(end);
        el.editor.selectionStart = el.editor.selectionEnd = start + 2;
      }
      updateGutter();
      return;
    }
    if ((event.ctrlKey || event.metaKey) && event.key === "Enter") {
      event.preventDefault();
      runCurrent();
    }
  });

  window.addEventListener("keydown", (event) => {
    if ((event.ctrlKey || event.metaKey) && event.key === "Enter") {
      if (event.target === el.editor) return;
      event.preventDefault();
      runCurrent();
      return;
    }
    const target = event.target;
    const typing = target && (target.tagName === "INPUT" || target.tagName === "TEXTAREA" || target.isContentEditable);
    if (event.key === "/" && !typing && !event.metaKey && !event.ctrlKey) {
      event.preventDefault();
      el.search.focus();
    }
  });

  el.copy.addEventListener("click", () => {
    if (!lastResult) return;
    copyText(resultToDelimited("\t"));
  });

  el.csv.addEventListener("click", () => {
    if (!lastResult) return;
    const blob = new Blob(["\ufeff" + resultToDelimited(",")], { type: "text/csv;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = "com2058-query.csv";
    document.body.appendChild(link);
    link.click();
    link.remove();
    URL.revokeObjectURL(url);
    window.showToast("CSV downloaded");
  });

  el.schemaList.addEventListener("click", (event) => {
    const button = event.target.closest("[data-table]");
    if (!button) return;
    showTable(button.dataset.table);
  });

  /* ------------------------------------------------------------------ labs */

  function figureButton(figure) {
    return `<button class="figure-open" type="button" data-full="${figure.src}" data-caption="${escapeHtml(figure.caption)}">
      <img src="${figure.src}" alt="${escapeHtml(figure.alt)}" loading="lazy">
      <span>View figure</span>
    </button>`;
  }

  function designCard(design) {
    return `<article class="design-card">
      <h4>${escapeHtml(design.title)}</h4>
      <p>${escapeHtml(design.note)}</p>
      <div class="design-tables">${design.tables
        .map(
          (table) =>
            `<div class="design-table-row"><code>${escapeHtml(table.name)}</code><span>${escapeHtml(table.cols)}</span></div>`
        )
        .join("")}</div>
      <ul class="design-rules">${design.rules.map((rule) => `<li>${escapeHtml(rule)}</li>`).join("")}</ul>
    </article>`;
  }

  function labCard(lab) {
    const firstQuery = lab.exercises.find((exercise) => exercise.query);
    const dataset = lab.dataset ? tableMeta[lab.dataset] : null;
    const tableChips = lab.tables
      .map(
        (table) =>
          `<button class="table-chip" type="button" data-schema-table="${table}" title="Open ${table} in the schema browser">${table}</button>`
      )
      .join("");

    const exercises = lab.exercises
      .map(
        (exercise) => `<li>
          <span class="ex-no">${pad(exercise.n)}</span>
          <span class="ex-text">${escapeHtml(exercise.text)}</span>
          ${exercise.query ? `<button class="ex-run" type="button" data-query="${exercise.query}">Load →</button>` : ""}
        </li>`
      )
      .join("");

    return `<article class="lab-card" id="lab-${lab.id}">
      <div class="lab-rail">
        <span class="lab-no">${pad(lab.id)}</span>
        <span class="lab-rail-label">Lab</span>
        <span class="lab-dataset">${dataset ? escapeHtml(lab.dataset) : "design"}</span>
      </div>
      <div class="lab-body">
        <div class="lab-topline">
          <span class="lab-kicker"><b>Lab ${pad(lab.id)}</b> · ${escapeHtml(lab.kicker)}</span>
        </div>
        <h3>${escapeHtml(lab.title)}</h3>
        <p class="lab-summary">${escapeHtml(lab.summary)}</p>
        <div class="lab-columns">
          <div>
            <div class="lab-block-title">What it teaches</div>
            <ul class="lab-points">${lab.points.map((point) => `<li>${escapeHtml(point)}</li>`).join("")}</ul>
            ${tableChips ? `<div class="table-chips">${tableChips}</div>` : ""}
          </div>
          <div>
            <div class="lab-block-title">${lab.id === 7 ? "Design briefs" : "Exercises"}</div>
            <ol class="lab-ex-list">${exercises}</ol>
          </div>
        </div>
        ${lab.figures ? `<div class="lab-figures">${lab.figures.map(figureButton).join("")}</div>` : ""}
        ${lab.designs ? `<div class="design-grid">${lab.designs.map(designCard).join("")}</div>` : ""}
        <div class="lab-footer">
          <a class="file-link" href="assets/labs/COM2058_LAB${lab.id}.docx" download>
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3v12"></path><path d="m7 10 5 5 5-5"></path><path d="M5 21h14"></path></svg>
            DOCX
          </a>
          <a class="file-link" href="assets/labs/COM2058_LAB${lab.id}.pdf" download>
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path><path d="M14 2v6h6"></path></svg>
            PDF
          </a>
          ${firstQuery ? `<button class="lab-console-link" type="button" data-query="${firstQuery.query}">Open in console →</button>` : ""}
        </div>
      </div>
    </article>`;
  }

  function renderLabs() {
    el.labIndex.innerHTML = labs
      .map((lab) => `<a href="#lab-${lab.id}"><b>${pad(lab.id)}</b> ${escapeHtml(labShort(lab))}</a>`)
      .join("");
    el.labsList.innerHTML = labs.map(labCard).join("");
  }

  /* ------------------------------------------------------------------ lightbox */

  let lastFocus = null;

  function openLightbox(src, caption, alt) {
    if (!el.lightbox) return;
    lastFocus = document.activeElement;
    el.lightboxImg.src = src;
    el.lightboxImg.alt = alt || caption || "Figure";
    el.lightboxCaption.textContent = caption || "";
    el.lightbox.hidden = false;
    document.body.style.overflow = "hidden";
    el.lightboxClose.focus();
  }

  function closeLightbox() {
    if (!el.lightbox || el.lightbox.hidden) return;
    el.lightbox.hidden = true;
    el.lightboxImg.removeAttribute("src");
    document.body.style.overflow = "";
    if (lastFocus && lastFocus.focus) lastFocus.focus();
  }

  /* ------------------------------------------------------------------ shared events */

  document.addEventListener("click", (event) => {
    const sqlButton = event.target.closest("[data-sql]");
    if (sqlButton) {
      event.preventDefault();
      loadSql(sqlButton.dataset.sql, {
        context: "Reference · custom example",
        note: "A reference example built from the same tables. Edit it and run it again.",
        scroll: true,
        run: true,
      });
      return;
    }

    const queryButton = event.target.closest("[data-query]");
    if (queryButton) {
      event.preventDefault();
      loadById(queryButton.dataset.query, { scroll: true, run: true });
      return;
    }

    const schemaButton = event.target.closest("[data-schema-table]");
    if (schemaButton) {
      event.preventDefault();
      showTable(schemaButton.dataset.schemaTable);
      const schema = $("#schema");
      if (schema) schema.scrollIntoView({ behavior: "smooth", block: "start" });
      return;
    }

    const figure = event.target.closest("[data-full]");
    if (figure) {
      openLightbox(figure.dataset.full, figure.dataset.caption, figure.querySelector("img")?.alt);
      return;
    }

    if (event.target.closest("#lightbox-close") || event.target === el.lightbox) {
      closeLightbox();
    }
  });

  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape") closeLightbox();
  });

  el.lightboxClose.addEventListener("click", closeLightbox);

  /* ------------------------------------------------------------------ nav + reveal + scrollspy */

  function closeNav() {
    el.nav.classList.remove("open");
    el.navToggle.setAttribute("aria-expanded", "false");
    el.navToggle.setAttribute("aria-label", "Open navigation");
  }

  el.navToggle.addEventListener("click", () => {
    const open = !el.nav.classList.contains("open");
    el.nav.classList.toggle("open", open);
    el.navToggle.setAttribute("aria-expanded", String(open));
    el.navToggle.setAttribute("aria-label", open ? "Close navigation" : "Open navigation");
  });

  el.nav.addEventListener("click", (event) => {
    if (event.target.closest("a")) closeNav();
  });

  document.addEventListener("click", (event) => {
    if (!el.nav.classList.contains("open")) return;
    if (el.nav.contains(event.target) || el.navToggle.contains(event.target)) return;
    closeNav();
  });

  window.addEventListener("resize", () => {
    if (window.innerWidth > 900) closeNav();
  });

  let ticking = false;
  function onScroll() {
    if (ticking) return;
    ticking = true;
    window.requestAnimationFrame(() => {
      el.header.classList.toggle("scrolled", window.scrollY > 8);
      ticking = false;
    });
  }
  window.addEventListener("scroll", onScroll, { passive: true });
  onScroll();

  if ("IntersectionObserver" in window) {
    const revealObserver = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (!entry.isIntersecting) return;
          entry.target.classList.add("is-visible");
          revealObserver.unobserve(entry.target);
        });
      },
      { rootMargin: "0px 0px -8% 0px", threshold: 0.05 }
    );
    $$(".reveal").forEach((node) => revealObserver.observe(node));

    const sectionLinks = $$(".site-nav a[href^='#']");
    const sections = sectionLinks
      .map((link) => document.querySelector(link.getAttribute("href")))
      .filter(Boolean);
    const spy = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (!entry.isIntersecting) return;
          sectionLinks.forEach((link) =>
            link.classList.toggle("active", link.getAttribute("href") === "#" + entry.target.id)
          );
        });
      },
      { rootMargin: "-35% 0px -55% 0px", threshold: 0 }
    );
    sections.forEach((section) => spy.observe(section));
  } else {
    $$(".reveal").forEach((node) => node.classList.add("is-visible"));
  }

  /* ------------------------------------------------------------------ highlight static snippets */

  $$(".sql-snippet").forEach((node) => {
    node.innerHTML = highlightSql(node.textContent);
  });

  /* ------------------------------------------------------------------ go */

  window.SqlConsole = {
    isReady: () => ready,
    loadById,
    loadSql,
    run: runCurrent,
    showTable,
    getDb: () => db,
    getQueries: () => queries,
    getCurrentTable: () => currentTable,
  };

  renderQueryList();
  renderLabs();
  boot();
})();
