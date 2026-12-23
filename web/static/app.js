const CAT_ORDER = ["专项基础", "学科基础", "专业核心", "通识选修", "专业选修"];
const BADGE = {
  empty: ["未填", "gray"],
  estimate: ["估算", "orange"],
  complete: ["已填完", "blue"],
  locked: ["已锁定", "green"],
};

let state = null;
let curTerm = "all";
const openSet = new Set();

const $ = (s) => document.querySelector(s);
const esc = (s) => String(s).replace(/[&<>"']/g, (m) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[m]));
const fmt = (v, n = 2) => (v === null || v === undefined ? "—" : Number(v).toFixed(n));

function toast(msg) {
  const t = $("#toast");
  t.textContent = msg;
  t.classList.add("show");
  clearTimeout(t._tm);
  t._tm = setTimeout(() => t.classList.remove("show"), 1600);
}

async function api(url, opts) {
  const r = await fetch(url, opts);
  if (!r.ok) throw new Error(r.status + " " + r.statusText);
  return r.json();
}

async function refresh() {
  state = await api("/api/state");
  render();
}

function render() {
  const cs = state.courses, s = state.summary;

  $("#gpa").textContent = s.gpa === null ? "--" : s.gpa.toFixed(2);
  $("#gpa-note").textContent = s.estimate ? "（含估算）" : s.gpa === null ? "（还没填分数）" : "";
  $("#meta").textContent = `计入 ${s.counted_courses} 门 · ${fmt(s.credits, 1)} 学分 · 已锁定 ${fmt(s.locked_credits, 1)} 学分`;

  const terms = [...new Set(cs.map((c) => c.term))].sort((a, b) => a - b);
  $("#terms").innerHTML = ["all", ...terms]
    .map((t) => {
      const label = t === "all" ? "全部" : `第${t}学期`;
      const ts = state.summary.by_term[t];
      const g = t !== "all" && ts && ts.gpa !== null ? ` ${ts.gpa.toFixed(2)}` : "";
      return `<button class="chip ${String(t) === String(curTerm) ? "on" : ""}" data-term="${t}">${label}${g}</button>`;
    })
    .join("");

  const show = cs.filter((c) => curTerm === "all" || String(c.term) === String(curTerm));
  let html = "";
  for (const cat of CAT_ORDER) {
    const arr = show
      .filter((c) => c.category === cat)
      .sort((a, b) => a.term - b.term || a.name.localeCompare(b.name, "zh"));
    if (!arr.length) continue;
    html += `<h2 class="sec">${cat}<span>${arr.length} 门</span></h2>`;
    for (const c of arr) html += cardHtml(c);
  }
  $("#list").innerHTML = html || '<p class="empty">这一学期还没有课程</p>';
}

function itemHtml(c, it, i) {
  const dis = it.confirmed ? "disabled" : "";
  const ph = c.locked ? "" : ' placeholder="预测分"';
  return `<div class="item" data-i="${i}">
    <input class="f-name" data-field="name" value="${esc(it.name)}" placeholder="分项名" ${c.locked ? "disabled" : ""}>
    <div class="f-w"><input type="number" data-field="weight" value="${it.weight}" step="0.5" min="0" max="100" ${c.locked ? "disabled" : ""}><span>%</span></div>
    <input type="number" class="f-score" data-field="score" value="${it.score === null ? "" : it.score}"${ph} step="0.5" min="0" max="100" ${dis}>
    <button class="mini ${it.confirmed ? "on" : ""}" data-act="confirm">${it.confirmed ? "🔒" : "确认"}</button>
    <button class="mini del" data-act="del">✕</button>
  </div>`;
}

function cardHtml(c) {
  const k = c.calc;
  const [label, cls] = BADGE[k.status] || ["未填", "gray"];
  const open = openSet.has(c.id);
  const wsum = (c.items || []).reduce((a, b) => a + Number(b.weight || 0), 0);
  const wok = Math.abs(wsum - 100) < 1e-6;
  const items = (c.items || []).map((it, i) => itemHtml(c, it, i)).join("");
  return `<article class="card ${k.counted ? "" : "off"} ${open ? "open" : ""}" data-id="${c.id}">
    <div class="card-head" data-act="toggle">
      <label class="inc-wrap"><input type="checkbox" data-act="included" ${c.included ? "checked" : ""}><span>计入</span></label>
      <div class="ttl-wrap">
        <span class="nm">${esc(c.name)}${c.note ? `<span class="tag">${esc(c.note)}</span>` : ""}</span>
        <span class="sub">第${c.term}学期 · ${c.credit} 学分${c.locked ? " · 已锁定" : ""}</span>
      </div>
      <div class="right"><div class="pt">${k.point === null ? "—" : k.point.toFixed(2)}</div><span class="badge ${cls}">${label}</span></div>
    </div>
    <div class="card-body">
      <div class="calc-row">
        <span>总评 <b>${fmt(k.total)}</b></span>
        <span>绩点 <b>${fmt(k.point)}</b></span>
        <span class="wsum ${wok ? "ok" : "bad"}">占比合计 ${wsum}%</span>
      </div>
      <div class="items">${items}</div>
      <div class="card-actions">
        <button data-act="add">＋ 添加分项</button>
        <button data-act="lock" class="${c.locked ? "unlock" : ""}">${c.locked ? "解锁本门" : "锁定整门课"}</button>
      </div>
    </div>
  </article>`;
}

const clone = (items) => (items || []).map((i) => ({ ...i }));

async function save(id, patch) {
  try {
    const before = JSON.stringify(patch);
    state = await api("/api/course/" + id, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: before,
    });
    render();
  } catch (e) {
    toast("保存失败：" + e.message);
    refresh();
  }
}

document.addEventListener("click", (e) => {
  const chip = e.target.closest(".chip");
  if (chip) {
    curTerm = chip.dataset.term;
    render();
    return;
  }
  const btn = e.target.closest("[data-act]");
  const card = e.target.closest(".card");
  if (!btn || !card) return;
  const c = state.courses.find((x) => x.id === card.dataset.id);
  if (!c) return;
  const act = btn.dataset.act;

  if (act === "toggle") {
    if (e.target.closest(".inc-wrap")) return;
    openSet.has(c.id) ? openSet.delete(c.id) : openSet.add(c.id);
    render();
  } else if (act === "add") {
    if (c.locked) return toast("这门课已锁定，先解锁");
    const items = clone(c.items);
    items.push({ name: "新分项", weight: 0, score: null, confirmed: false });
    openSet.add(c.id);
    save(c.id, { items });
  } else if (act === "del") {
    if (c.locked) return toast("这门课已锁定，先解锁");
    const i = Number(btn.closest(".item").dataset.i);
    const items = clone(c.items);
    items.splice(i, 1);
    save(c.id, { items });
  } else if (act === "confirm") {
    const i = Number(btn.closest(".item").dataset.i);
    const items = clone(c.items);
    const it = items[i];
    if (!it.confirmed && it.score === null) return toast("先填分数再确认");
    it.confirmed = !it.confirmed;
    save(c.id, { items });
  } else if (act === "lock") {
    if (c.locked) {
      if (!confirm("解锁这门课？解锁后可以继续改分。")) return;
      save(c.id, { locked: false });
    } else {
      if (!confirm("锁定这门课后不能再改分（可以再解锁）。")) return;
      save(c.id, { locked: true });
    }
  }
});

document.addEventListener("change", (e) => {
  const el = e.target;
  const card = el.closest(".card");
  if (!card) return;
  const c = state.courses.find((x) => x.id === card.dataset.id);
  if (!c) return;

  if (el.dataset.act === "included") {
    save(c.id, { included: el.checked });
    return;
  }
  const itemEl = el.closest(".item");
  if (!itemEl) return;
  const i = Number(itemEl.dataset.i);
  const field = el.dataset.field;
  const items = clone(c.items);
  if (field === "name") items[i].name = el.value || "分项";
  else if (field === "weight") items[i].weight = el.value === "" ? 0 : Number(el.value);
  else if (field === "score") items[i].score = el.value === "" ? null : Number(el.value);
  save(c.id, { items });
});

$("#btn-export").addEventListener("click", () => (location.href = "/api/export"));
$("#file-import").addEventListener("change", async (e) => {
  const f = e.target.files[0];
  if (!f) return;
  const text = await f.text();
  if (!confirm("用这个文件覆盖当前所有数据？")) return;
  try {
    state = await api("/api/import", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: text,
    });
    render();
    toast("已导入");
  } catch (err) {
    toast("导入失败：" + err.message);
  }
});
$("#btn-reset").addEventListener("click", async () => {
  if (!confirm("恢复到初始课程清单？你填的分数会被清空。")) return;
  state = await api("/api/reset", { method: "POST" });
  render();
  toast("已恢复初始");
});

refresh().catch((e) => toast("加载失败：" + e.message));
