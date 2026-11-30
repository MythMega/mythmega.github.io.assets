import json
import os
import urllib.parse
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

BASE_URL = (
    "https://raw.githubusercontent.com/MythMega/mythmega.github.io.assets/"
    "refs/heads/master/assets/category/pokemon/trainer"
)
DEFAULT_OUTPUT_FILE = "level_trainers.json"
MAX_LEVEL = 200  # Niveaux générés : 1, 5, 10, 15, ..., 100


def get_levels() -> list[int]:
    return [1] + list(range(5, MAX_LEVEL + 1, 5))


def list_png_files(directory: Path) -> list[str]:
    return sorted(
        p.name
        for p in directory.iterdir()
        if p.is_file() and p.suffix.lower() == ".png"
    )


def build_html_page(png_files: list[str], levels: list[int], default_file: str) -> str:
    data_json = json.dumps(
        {
            "pngFiles": png_files,
            "levels": levels,
            "baseUrl": BASE_URL,
            "defaultOutputFile": default_file,
        },
        ensure_ascii=False,
    ).replace("</", "<\\/")

    return f"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="UTF-8" />
<title>Éditeur de Sprites - Level / Shop / Challenge / None</title>
<style>
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0;
    font-family: system-ui, -apple-system, sans-serif;
    background: #121417;
    color: #eef1f4;
    display: flex;
    flex-direction: column;
    height: 100vh;
  }}
  header {{
    background: #1b1f24;
    border-bottom: 1px solid #2d333b;
    padding: 10px 16px;
    display: flex;
    flex-wrap: wrap;
    gap: 10px;
    align-items: center;
    justify-content: space-between;
  }}
  .file-bar {{
    display: flex;
    gap: 8px;
    align-items: center;
    flex-wrap: wrap;
  }}
  .file-bar input[type="text"] {{
    width: 210px;
    padding: 6px 9px;
    font-size: 13px;
  }}
  .actions {{
    display: flex;
    gap: 8px;
    align-items: center;
    flex-wrap: wrap;
  }}
  button {{
    font-family: inherit;
    cursor: pointer;
    border-radius: 6px;
    font-size: 13px;
  }}
  button.primary {{
    background: #238636;
    color: #fff;
    border: none;
    padding: 7px 13px;
    font-weight: 600;
  }}
  button.primary:hover {{ background: #2ea043; }}
  button.accent {{
    background: #1f6feb;
    color: #fff;
    border: none;
    padding: 7px 13px;
    font-weight: 600;
  }}
  button.accent:hover {{ background: #388bfd; }}
  button.secondary {{
    background: #24292f;
    color: #e6edf3;
    border: 1px solid #3b434d;
    padding: 7px 11px;
  }}
  button.secondary:hover {{ background: #2d333b; }}
  button.danger {{
    background: #3d181c;
    color: #ffa198;
    border: 1px solid #8e242c;
    padding: 6px 10px;
    font-size: 12px;
  }}
  .main-layout {{
    display: grid;
    grid-template-columns: 380px 1fr;
    flex: 1;
    min-height: 0;
  }}
  aside {{
    background: #181c20;
    border-right: 1px solid #2d333b;
    padding: 14px;
    display: flex;
    flex-direction: column;
    gap: 12px;
    overflow-y: auto;
  }}
  .tabs {{
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 4px;
    background: #11151a;
    padding: 4px;
    border-radius: 8px;
    border: 1px solid #2d333b;
  }}
  .tab-btn {{
    padding: 7px 4px;
    border: none;
    background: transparent;
    color: #9da7b3;
    font-weight: 600;
    font-size: 12px;
  }}
  .tab-btn.active {{
    background: #1f6feb;
    color: #fff;
  }}
  .level-list {{
    display: flex;
    gap: 5px;
    flex-wrap: wrap;
  }}
  .lvl-btn {{
    background: #24292f;
    color: #c9d1d9;
    border: 1px solid #373e47;
    border-radius: 6px;
    padding: 4px 7px;
    font-size: 12px;
  }}
  .lvl-btn.done {{
    border-color: #2ea043;
    color: #7ee787;
  }}
  .lvl-btn.active {{
    background: #1f6feb;
    border-color: #58a6ff;
    color: #fff;
    font-weight: 700;
  }}
  label {{
    font-size: 12px;
    color: #9da7b3;
    display: block;
    margin-bottom: 4px;
  }}
  input[type="text"], select {{
    width: 100%;
    padding: 7px 10px;
    border-radius: 6px;
    border: 1px solid #373e47;
    background: #0d1117;
    color: #f0f6fc;
    font-size: 13px;
  }}
  input.invalid, select.invalid {{
    border-color: #f85149;
    background: #2a1215;
  }}
  .selected-preview {{
    background: #11151a;
    border: 1px solid #2d333b;
    border-radius: 8px;
    padding: 10px;
    text-align: center;
  }}
  .selected-preview img {{
    max-width: 84px;
    max-height: 84px;
    image-rendering: pixelated;
    display: block;
    margin: 0 auto 6px;
  }}
  .item-list {{
    display: flex;
    flex-direction: column;
    gap: 6px;
    max-height: 190px;
    overflow-y: auto;
  }}
  .item-card {{
    background: #11151a;
    border: 1px solid #2d333b;
    border-radius: 6px;
    padding: 8px;
    cursor: pointer;
  }}
  .item-card.active {{
    border-color: #58a6ff;
    background: #17263b;
  }}
  .item-card.has-error {{
    border-color: #f85149;
  }}
  .item-title {{
    font-size: 12px;
    font-weight: 600;
  }}
  .item-sub {{
    font-size: 11px;
    color: #8b949e;
    margin-top: 2px;
  }}
  .status-box {{
    font-size: 12px;
    line-height: 1.4;
    padding: 8px 10px;
    border-radius: 6px;
    background: #11151a;
    border: 1px solid #2d333b;
    min-height: 36px;
    white-space: pre-line;
  }}
  .status-ok {{
    color: #7ee787;
    border-color: #238636;
  }}
  .status-err {{
    color: #ffa198;
    border-color: #f85149;
  }}
  .grid-panel {{
    display: flex;
    flex-direction: column;
    min-height: 0;
    padding: 14px 18px;
  }}
  .search-bar {{
    display: flex;
    gap: 8px;
    margin-bottom: 12px;
    align-items: center;
  }}
  .search-bar input {{
    flex: 1;
  }}
  .count-badge {{
    font-size: 13px;
    color: #9da7b3;
    white-space: nowrap;
  }}
  .grid {{
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(116px, 1fr));
    gap: 10px;
    overflow-y: auto;
    padding-right: 4px;
  }}
  .tile {{
    background: #1b1f24;
    border: 2px solid #2b3139;
    border-radius: 8px;
    padding: 8px 6px;
    text-align: center;
    cursor: pointer;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 6px;
  }}
  .tile:hover {{ border-color: #6e7681; }}
  .tile.selected {{
    border-color: #58a6ff;
    background: #17263b;
  }}
  .tile img {{
    width: 64px;
    height: 64px;
    object-fit: contain;
    image-rendering: pixelated;
  }}
  .tile .fname {{
    font-size: 11px;
    word-break: break-word;
    color: #d0d7de;
    line-height: 1.25;
  }}
  .hidden {{ display: none !important; }}
</style>
</head>
<body>
<header>
  <div class="file-bar">
    <label for="filePathInput" style="margin:0;">Fichier JSON :</label>
    <input type="text" id="filePathInput" />
    <button class="secondary" id="loadDiskBtn" type="button">Charger</button>
    <input type="file" id="uploadFileInput" accept=".json,application/json" style="display:none;" />
    <button class="secondary" id="pickLocalFileBtn" type="button">Importer…</button>
  </div>
  <div class="actions">
    <button class="accent" id="validateAllBtn" type="button">Valider tout</button>
    <button class="primary" id="saveBtn" type="button">Enregistrer le JSON</button>
  </div>
</header>

<div class="main-layout">
  <aside>
    <div class="tabs">
      <button type="button" class="tab-btn active" data-tab="level">level</button>
      <button type="button" class="tab-btn" data-tab="shop">shop (<span id="countShop">0</span>)</button>
      <button type="button" class="tab-btn" data-tab="challenge">challenge (<span id="countChallenge">0</span>)</button>
      <button type="button" class="tab-btn" data-tab="none">none (<span id="countNone">0</span>)</button>
    </div>

    <div id="levelPanel">
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:6px;">
        <strong id="currentLevelTitle">Niveau 1</strong>
        <div style="display:flex;gap:4px;">
          <button class="secondary" id="prevLevelBtn" type="button">←</button>
          <button class="secondary" id="nextLevelBtn" type="button">→</button>
        </div>
      </div>
      <div class="level-list" id="levelButtons"></div>
    </div>

    <div id="customCategoryPanel" class="hidden">
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:6px;">
        <strong id="customCategoryTitle">Entrées shop</strong>
        <button class="primary" id="addEntryBtn" type="button">+ Ajouter</button>
      </div>
      <div class="item-list" id="categoryItemList"></div>
    </div>

    <div id="editorForm">
      <div class="selected-preview">
        <img id="previewImg" src="" alt="" />
        <div id="previewFile" style="font-size:12px;color:#8b949e;word-break:break-all;">Aucune image sélectionnée</div>
      </div>

      <div id="idFieldWrap" class="hidden" style="margin-top:10px;">
        <label for="entryIdInput">ID</label>
        <input type="text" id="entryIdInput" placeholder="ex: shop-1" />
      </div>

      <div id="conditionComboWrap" class="hidden" style="margin-top:8px;">
        <label for="conditionTypeSelect">Condition de déblocage</label>
        <select id="conditionTypeSelect">
          <option value="shop">shop</option>
          <option value="challenge">challenge</option>
          <option value="none">none (aucune condition)</option>
        </select>
      </div>

      <div id="conditionValueWrap" class="hidden" style="margin-top:8px;">
        <label for="conditionValueInput" id="conditionValueLabel">Valeur</label>
        <input type="text" id="conditionValueInput" placeholder="Valeur requise" />
      </div>

      <div style="margin-top:8px;">
        <label for="nameFrInput">NameFR</label>
        <input type="text" id="nameFrInput" placeholder="Nom FR" />
      </div>

      <div style="margin-top:8px;">
        <label for="nameEnInput">NameEn</label>
        <input type="text" id="nameEnInput" placeholder="Nom EN" />
      </div>

      <div style="margin-top:10px;display:flex;gap:6px;">
        <button class="secondary" id="deleteEntryBtn" type="button" style="display:none;">Supprimer</button>
      </div>
    </div>

    <div class="status-box" id="statusBox">Prêt.</div>
  </aside>

  <section class="grid-panel">
    <div class="search-bar">
      <input type="text" id="searchInput" placeholder="Rechercher un fichier .png (ex: bugcatcher, gen1, ace)..." autofocus />
      <button class="secondary" id="clearSearchBtn" type="button">Rechercher / Effacer</button>
      <span class="count-badge" id="countBadge"></span>
    </div>
    <div class="grid" id="spriteGrid"></div>
  </section>
</div>

<script>
const APP_DATA = {data_json};

let activeTab = "level"; // "level" | "shop" | "challenge" | "none"
let currentLevelIdx = 0;
let levelEntries = {{}}; // level -> {{ ID, NameFR, NameEn, file }}
let customEntries = {{
  shop: [],
  challenge: [],
  none: [],
}};
let selectedCustomIdx = {{
  shop: null,
  challenge: null,
  none: null,
}};
let selectedFile = null;
let invalidIds = new Set();
let invalidCustomKeys = new Set();

function defaultName(filename) {{
  const stem = (filename || "").replace(/\\.png$/i, "").replace(/-/g, " ").trim();
  if (!stem) return "";
  return stem.charAt(0).toUpperCase() + stem.slice(1);
}}

function filenameFromPath(p) {{
  if (!p) return "";
  try {{
    const clean = p.split("?")[0];
    return decodeURIComponent(clean.split("/").pop() || "");
  }} catch {{
    return p.split("/").pop() || "";
  }}
}}

function generateIdForCategory(cat) {{
  const existingIds = new Set();
  Object.values(levelEntries).forEach(e => e && e.ID && existingIds.add(String(e.ID)));
  ["shop", "challenge", "none"].forEach(c => {{
    customEntries[c].forEach(e => e && e.ID && existingIds.add(String(e.ID)));
  }});

  let n = customEntries[cat].length + 1;
  while (existingIds.has(`${{cat}}-${{n}}`)) {{
    n++;
  }}
  return `${{cat}}-${{n}}`;
}}

function parseLoadedJson(rawArray) {{
  levelEntries = {{}};
  customEntries = {{ shop: [], challenge: [], none: [] }};
  invalidIds.clear();
  invalidCustomKeys.clear();

  if (!Array.isArray(rawArray)) return;

  for (const item of rawArray) {{
    if (!item || typeof item !== "object") continue;
    const fname = filenameFromPath(item.path || "");
    const conditions = Array.isArray(item.UnlockConditions) ? item.UnlockConditions : [];
    const levelCond = conditions.find(c => c && c.Type === "level");
    const itemId = String(item.ID || "");

    if (levelCond !== undefined || itemId.startsWith("level-")) {{
      let lvl = Number(levelCond?.Value);
      if (!Number.isFinite(lvl) && itemId.startsWith("level-")) {{
        lvl = Number(itemId.split("-", 1)[1]);
      }}
      if (Number.isFinite(lvl)) {{
        levelEntries[lvl] = {{
          ID: itemId || `level-${{lvl}}`,
          NameFR: item.NameFR ?? defaultName(fname),
          NameEn: item.NameEn ?? defaultName(fname),
          file: fname,
        }};
      }}
      continue;
    }}

    if (conditions.length === 0) {{
      customEntries.none.push({{
        ID: itemId || generateIdForCategory("none"),
        NameFR: item.NameFR ?? defaultName(fname),
        NameEn: item.NameEn ?? defaultName(fname),
        file: fname,
        value: "",
      }});
      continue;
    }}

    const firstCond = conditions[0] || {{}};
    const cat = firstCond.Type === "shop" ? "shop" : "challenge";
    customEntries[cat].push({{
      ID: itemId || generateIdForCategory(cat),
      NameFR: item.NameFR ?? defaultName(fname),
      NameEn: item.NameEn ?? defaultName(fname),
      file: fname,
      value: firstCond.Value !== undefined && firstCond.Value !== null ? String(firstCond.Value) : "",
    }});
  }}

  for (const cat of ["shop", "challenge", "none"]) {{
    selectedCustomIdx[cat] = customEntries[cat].length > 0 ? 0 : null;
  }}

  refreshUI();
}}

function syncFormToModel() {{
  const nameFr = document.getElementById("nameFrInput").value;
  const nameEn = document.getElementById("nameEnInput").value;

  if (activeTab === "level") {{
    const lvl = APP_DATA.levels[currentLevelIdx];
    if (!selectedFile && !nameFr && !nameEn) return;
    levelEntries[lvl] = {{
      ID: `level-${{lvl}}`,
      NameFR: nameFr,
      NameEn: nameEn,
      file: selectedFile || "",
    }};
    return;
  }}

  const idx = selectedCustomIdx[activeTab];
  if (idx === null || !customEntries[activeTab][idx]) return;

  const currentItem = customEntries[activeTab][idx];
  const newId = document.getElementById("entryIdInput").value.trim();
  const newVal = activeTab === "none" ? "" : document.getElementById("conditionValueInput").value.trim();
  const chosenCat = document.getElementById("conditionTypeSelect").value;

  const updatedItem = {{
    ID: newId,
    NameFR: nameFr,
    NameEn: nameEn,
    file: selectedFile || "",
    value: chosenCat === "none" ? "" : newVal,
  }};

  if (chosenCat !== activeTab) {{
    customEntries[activeTab].splice(idx, 1);
    selectedCustomIdx[activeTab] = customEntries[activeTab].length > 0
      ? Math.min(idx, customEntries[activeTab].length - 1)
      : null;

    customEntries[chosenCat].push(updatedItem);
    const movedIdx = customEntries[chosenCat].length - 1;
    selectedCustomIdx[chosenCat] = movedIdx;
    switchTab(chosenCat, {{ skipSync: true }});
    setStatus(`Entrée déplacée vers l'onglet "${{chosenCat}}".`, "ok");
    return;
  }}

  customEntries[activeTab][idx] = updatedItem;
}}

function validateSingleField(fieldEl) {{
  syncFormToModel();
  const idVal = document.getElementById("entryIdInput").value.trim();
  const valInput = document.getElementById("conditionValueInput");
  const condVal = valInput.value.trim();

  if (fieldEl && fieldEl.id === "entryIdInput") {{
    fieldEl.classList.toggle("invalid", !idVal);
  }}
  if (fieldEl && fieldEl.id === "conditionValueInput" && (activeTab === "shop" || activeTab === "challenge")) {{
    fieldEl.classList.toggle("invalid", condVal === "");
  }}

  renderLevelButtons();
  renderCategoryItemList();
  updateTabCounts();
}}

function validateAll() {{
  syncFormToModel();
  invalidIds.clear();
  invalidCustomKeys.clear();
  document.querySelectorAll(".invalid").forEach(el => el.classList.remove("invalid"));

  const errors = [];
  const seenIds = new Map(); // id -> first location label

  const registerId = (id, locLabel, customKey = null) => {{
    const clean = (id || "").trim();
    if (!clean) {{
      errors.push(`${{locLabel}} : ID manquant.`);
      if (customKey) invalidCustomKeys.add(customKey);
      return;
    }}
    if (seenIds.has(clean)) {{
      errors.push(`ID en doublon "${{clean}}" (${{locLabel}} et ${{seenIds.get(clean)}}).`);
      invalidIds.add(clean);
      if (customKey) invalidCustomKeys.add(customKey);
    }} else {{
      seenIds.set(clean, locLabel);
    }}
  }};

  for (const lvl of APP_DATA.levels) {{
    const e = levelEntries[lvl];
    if (e && (e.file || e.NameFR || e.NameEn)) {{
      registerId(e.ID || `level-${{lvl}}`, `level-${{lvl}}`);
    }}
  }}

  for (const cat of ["shop", "challenge", "none"]) {{
    customEntries[cat].forEach((item, idx) => {{
      const key = `${{cat}}:${{idx}}`;
      const loc = `${{cat}} #${{idx + 1}}`;
      registerId(item.ID, loc, key);
      if ((cat === "shop" || cat === "challenge") && String(item.value ?? "").trim() === "") {{
        errors.push(`${{loc}} (${{item.ID || "sans ID"}}) : valeur de condition "${{cat}}" manquante.`);
        invalidCustomKeys.add(key);
      }}
    }});
  }}

  if (activeTab !== "level") {{
    const idx = selectedCustomIdx[activeTab];
    if (idx !== null) {{
      const curKey = `${{activeTab}}:${{idx}}`;
      const curItem = customEntries[activeTab][idx];
      if (!curItem.ID.trim() || invalidIds.has(curItem.ID.trim())) {{
        document.getElementById("entryIdInput").classList.add("invalid");
      }}
      if ((activeTab === "shop" || activeTab === "challenge") && String(curItem.value ?? "").trim() === "") {{
        document.getElementById("conditionValueInput").classList.add("invalid");
      }}
      if (invalidCustomKeys.has(curKey) && !curItem.ID.trim()) {{
        document.getElementById("entryIdInput").classList.add("invalid");
      }}
    }}
  }}

  renderLevelButtons();
  renderCategoryItemList();
  updateTabCounts();

  if (errors.length === 0) {{
    setStatus("Validation réussie : tous les IDs sont uniques et toutes les conditions shop/challenge ont une valeur.", "ok");
    return true;
  }} else {{
    setStatus(errors.join("\\n"), "err");
    return false;
  }}
}}

function switchTab(tabName, opts = {{}}) {{
  if (!opts.skipSync) {{
    syncFormToModel();
  }}
  activeTab = tabName;

  document.querySelectorAll(".tab-btn").forEach(btn => {{
    btn.classList.toggle("active", btn.dataset.tab === activeTab);
  }});

  const isLevel = activeTab === "level";
  document.getElementById("levelPanel").classList.toggle("hidden", !isLevel);
  document.getElementById("customCategoryPanel").classList.toggle("hidden", isLevel);
  document.getElementById("idFieldWrap").classList.toggle("hidden", isLevel);
  document.getElementById("conditionComboWrap").classList.toggle("hidden", isLevel);
  document.getElementById("deleteEntryBtn").style.display = isLevel ? "none" : "inline-block";

  if (!isLevel) {{
    document.getElementById("customCategoryTitle").textContent = `Entrées ${{activeTab}}`;
  }}

  loadFormFromSelection();
}}

function loadFormFromSelection() {{
  document.getElementById("entryIdInput").classList.remove("invalid");
  document.getElementById("conditionValueInput").classList.remove("invalid");

  if (activeTab === "level") {{
    const lvl = APP_DATA.levels[currentLevelIdx];
    document.getElementById("currentLevelTitle").textContent = `Niveau ${{lvl}}`;
    const entry = levelEntries[lvl];
    selectedFile = entry?.file || null;
    document.getElementById("nameFrInput").value = entry?.NameFR || "";
    document.getElementById("nameEnInput").value = entry?.NameEn || "";
    document.getElementById("conditionValueWrap").classList.add("hidden");
  }} else {{
    const idx = selectedCustomIdx[activeTab];
    const item = idx !== null ? customEntries[activeTab][idx] : null;
    const hasItem = Boolean(item);

    document.getElementById("deleteEntryBtn").style.display = hasItem ? "inline-block" : "none";
    document.getElementById("conditionValueWrap").classList.toggle("hidden", activeTab === "none" || !hasItem);
    document.getElementById("conditionValueLabel").textContent =
      activeTab === "shop" ? "Prix (shop)" : "ID / valeur du challenge";
    document.getElementById("conditionValueInput").placeholder =
      activeTab === "shop" ? "ex: 25" : "ex: 6 ou venimous-1";

    selectedFile = item?.file || null;
    document.getElementById("entryIdInput").value = item?.ID || "";
    document.getElementById("conditionTypeSelect").value = activeTab;
    document.getElementById("conditionValueInput").value = item?.value ?? "";
    document.getElementById("nameFrInput").value = item?.NameFR || "";
    document.getElementById("nameEnInput").value = item?.NameEn || "";
  }}

  updatePreview();
  renderGrid();
  renderLevelButtons();
  renderCategoryItemList();
  updateTabCounts();
}}

function addCustomEntry() {{
  if (activeTab === "level") return;
  syncFormToModel();
  const cat = activeTab;
  const newItem = {{
    ID: generateIdForCategory(cat),
    NameFR: "",
    NameEn: "",
    file: "",
    value: "",
  }};
  customEntries[cat].push(newItem);
  selectedCustomIdx[cat] = customEntries[cat].length - 1;
  loadFormFromSelection();
  document.getElementById("entryIdInput").focus();
}}

function deleteCustomEntry() {{
  if (activeTab === "level") return;
  const idx = selectedCustomIdx[activeTab];
  if (idx === null || !customEntries[activeTab][idx]) return;
  customEntries[activeTab].splice(idx, 1);
  selectedCustomIdx[activeTab] = customEntries[activeTab].length > 0
    ? Math.min(idx, customEntries[activeTab].length - 1)
    : null;
  loadFormFromSelection();
}}

function selectFile(filename) {{
  selectedFile = filename;
  const def = defaultName(filename);
  document.getElementById("nameFrInput").value = def;
  document.getElementById("nameEnInput").value = def;
  updatePreview();
  syncFormToModel();
  renderGrid();
  renderLevelButtons();
  renderCategoryItemList();
}}

function updatePreview() {{
  const img = document.getElementById("previewImg");
  const label = document.getElementById("previewFile");
  if (selectedFile) {{
    img.src = "/img/" + encodeURIComponent(selectedFile);
    img.alt = selectedFile;
    label.textContent = selectedFile;
  }} else {{
    img.removeAttribute("src");
    img.alt = "";
    label.textContent = "Aucune image sélectionnée";
  }}
}}

function updateTabCounts() {{
  document.getElementById("countShop").textContent = String(customEntries.shop.length);
  document.getElementById("countChallenge").textContent = String(customEntries.challenge.length);
  document.getElementById("countNone").textContent = String(customEntries.none.length);
}}

function renderLevelButtons() {{
  const container = document.getElementById("levelButtons");
  container.innerHTML = "";
  APP_DATA.levels.forEach((lvl, idx) => {{
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "lvl-btn";
    const entry = levelEntries[lvl];
    if (entry && entry.file) btn.classList.add("done");
    if (activeTab === "level" && idx === currentLevelIdx) btn.classList.add("active");
    btn.textContent = `Nv.${{lvl}}`;
    btn.addEventListener("click", () => {{
      syncFormToModel();
      currentLevelIdx = idx;
      if (activeTab !== "level") {{
        switchTab("level", {{ skipSync: true }});
      }} else {{
        loadFormFromSelection();
      }}
    }});
    container.appendChild(btn);
  }});
}}

function renderCategoryItemList() {{
  if (activeTab === "level") return;
  const list = document.getElementById("categoryItemList");
  list.innerHTML = "";
  const items = customEntries[activeTab];
  const selIdx = selectedCustomIdx[activeTab];

  items.forEach((item, idx) => {{
    const div = document.createElement("div");
    const isErr = invalidCustomKeys.has(`${{activeTab}}:${{idx}}`) || (item.ID && invalidIds.has(item.ID));
    div.className = "item-card" + (idx === selIdx ? " active" : "") + (isErr ? " has-error" : "");
    const extra = activeTab === "none"
      ? "Aucune condition"
      : `${{activeTab}}: ${{item.value || "(vide)"}}`;
    div.innerHTML = `
      <div class="item-title">${{escapeHtml(item.ID || "(Sans ID)")}} — ${{escapeHtml(item.NameFR || "(Sans nom)")}}</div>
      <div class="item-sub">${{escapeHtml(extra)}} · ${{escapeHtml(item.file || "pas d'image")}}</div>
    `;
    div.addEventListener("click", () => {{
      syncFormToModel();
      selectedCustomIdx[activeTab] = idx;
      loadFormFromSelection();
    }});
    list.appendChild(div);
  }});
}}

function renderGrid() {{
  const query = document.getElementById("searchInput").value.trim().toLowerCase();
  const grid = document.getElementById("spriteGrid");
  grid.innerHTML = "";

  const filtered = APP_DATA.pngFiles.filter(f => f.toLowerCase().includes(query));
  document.getElementById("countBadge").textContent = `${{filtered.length}} / ${{APP_DATA.pngFiles.length}} images`;

  for (const fname of filtered) {{
    const tile = document.createElement("div");
    tile.className = "tile" + (fname === selectedFile ? " selected" : "");
    tile.title = fname;

    const img = document.createElement("img");
    img.src = "/img/" + encodeURIComponent(fname);
    img.alt = fname;
    img.loading = "lazy";

    const cap = document.createElement("div");
    cap.className = "fname";
    cap.textContent = fname;

    tile.appendChild(img);
    tile.appendChild(cap);
    tile.addEventListener("click", () => selectFile(fname));
    grid.appendChild(tile);
  }}
}}

function escapeHtml(str) {{
  return String(str)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}}

function buildOutputJson() {{
  syncFormToModel();
  const out = [];

  for (const lvl of APP_DATA.levels) {{
    const e = levelEntries[lvl];
    if (!e || !e.file) continue;
    out.push({{
      ID: e.ID || `level-${{lvl}}`,
      NameFR: e.NameFR,
      NameEn: e.NameEn,
      path: `${{APP_DATA.baseUrl}}/${{e.file}}`,
      UnlockConditions: [
        {{
          Type: "level",
          Value: lvl
        }}
      ]
    }});
  }}

  for (const cat of ["shop", "challenge", "none"]) {{
    for (const item of customEntries[cat]) {{
      if (!item.file && !item.NameFR && !item.NameEn && !item.value && !item.ID) continue;
      let conditions = [];
      if (cat === "none") {{
        conditions = [];
      }} else {{
        const raw = String(item.value ?? "").trim();
        const val = raw !== "" && !Number.isNaN(Number(raw)) ? Number(raw) : raw;
        conditions = [{{ Type: cat, Value: val }}];
      }}

      out.push({{
        ID: item.ID,
        NameFR: item.NameFR,
        NameEn: item.NameEn,
        path: item.file ? `${{APP_DATA.baseUrl}}/${{item.file}}` : "",
        UnlockConditions: conditions
      }});
    }}
  }}

  return out;
}}

async function loadFromDisk() {{
  const filePath = document.getElementById("filePathInput").value.trim();
  if (!filePath) return;
  const res = await fetch("/load?path=" + encodeURIComponent(filePath));
  if (!res.ok) {{
    setStatus("Fichier non trouvé ou non chargé (nouveau fichier possible).", "err");
    return;
  }}
  const payload = await res.json();
  parseLoadedJson(payload.data);
  setStatus(`Chargé depuis ${{payload.resolvedPath}}`, "ok");
}}

async function saveJson() {{
  if (!validateAll()) return;
  const filePath = document.getElementById("filePathInput").value.trim() || APP_DATA.defaultOutputFile;
  const data = buildOutputJson();
  const res = await fetch("/save", {{
    method: "POST",
    headers: {{ "Content-Type": "application/json" }},
    body: JSON.stringify({{ path: filePath, data }})
  }});
  if (res.ok) {{
    const info = await res.json();
    setStatus(`Enregistré (${{info.count}} entrées) dans ${{info.resolvedPath}}`, "ok");
  }} else {{
    setStatus("Erreur lors de l'enregistrement.", "err");
  }}
}}

function setStatus(msg, type = "") {{
  const box = document.getElementById("statusBox");
  box.textContent = msg;
  box.className = "status-box" + (type === "ok" ? " status-ok" : type === "err" ? " status-err" : "");
}}

function refreshUI() {{
  loadFormFromSelection();
}}

document.querySelectorAll(".tab-btn").forEach(btn => {{
  btn.addEventListener("click", () => switchTab(btn.dataset.tab));
}});

document.getElementById("addEntryBtn").addEventListener("click", addCustomEntry);
document.getElementById("deleteEntryBtn").addEventListener("click", deleteCustomEntry);

document.getElementById("conditionTypeSelect").addEventListener("change", () => {{
  syncFormToModel();
}});

for (const id of ["entryIdInput", "conditionValueInput", "nameFrInput", "nameEnInput"]) {{
  const el = document.getElementById(id);
  el.addEventListener("blur", () => validateSingleField(el));
}}

document.getElementById("prevLevelBtn").addEventListener("click", () => {{
  syncFormToModel();
  if (currentLevelIdx > 0) {{
    currentLevelIdx--;
    loadFormFromSelection();
  }}
}});

document.getElementById("nextLevelBtn").addEventListener("click", () => {{
  syncFormToModel();
  if (currentLevelIdx < APP_DATA.levels.length - 1) {{
    currentLevelIdx++;
    loadFormFromSelection();
  }}
}});

document.getElementById("searchInput").addEventListener("input", renderGrid);
document.getElementById("clearSearchBtn").addEventListener("click", () => {{
  const input = document.getElementById("searchInput");
  input.value = "";
  input.focus();
  renderGrid();
}});

document.getElementById("filePathInput").value = APP_DATA.defaultOutputFile;
document.getElementById("loadDiskBtn").addEventListener("click", loadFromDisk);
document.getElementById("pickLocalFileBtn").addEventListener("click", () => {{
  document.getElementById("uploadFileInput").click();
}});
document.getElementById("uploadFileInput").addEventListener("change", async (e) => {{
  const file = e.target.files?.[0];
  if (!file) return;
  const text = await file.text();
  try {{
    const parsed = JSON.parse(text);
    parseLoadedJson(parsed);
    setStatus(`JSON importé : ${{file.name}}`, "ok");
  }} catch {{
    setStatus("Fichier JSON invalide.", "err");
  }}
  e.target.value = "";
}});

document.getElementById("validateAllBtn").addEventListener("click", validateAll);
document.getElementById("saveBtn").addEventListener("click", saveJson);

refreshUI();
loadFromDisk();
</script>
</body>
</html>
"""


def make_handler(cwd: Path, html_content: str):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, format, *args):
            return

        def resolve_json_path(self, raw_path: str) -> Path:
            p = Path(raw_path)
            if not p.is_absolute():
                p = (cwd / p).resolve()
            return p

        def do_GET(self):
            parsed = urllib.parse.urlparse(self.path)
            if parsed.path in ("/", "/index.html"):
                body = html_content.encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
                return

            if parsed.path == "/load":
                qs = urllib.parse.parse_qs(parsed.query)
                raw_path = (qs.get("path") or [DEFAULT_OUTPUT_FILE])[0]
                target = self.resolve_json_path(raw_path)
                if not target.is_file():
                    self.send_response(404)
                    self.end_headers()
                    return
                data = json.loads(target.read_text(encoding="utf-8"))
                payload = json.dumps(
                    {"ok": True, "resolvedPath": str(target), "data": data},
                    ensure_ascii=False,
                ).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Content-Length", str(len(payload)))
                self.end_headers()
                self.wfile.write(payload)
                return

            if parsed.path.startswith("/img/"):
                rel_name = urllib.parse.unquote(parsed.path[len("/img/"):])
                safe_name = os.path.basename(rel_name)
                img_path = cwd / safe_name
                if img_path.is_file() and img_path.suffix.lower() == ".png":
                    data = img_path.read_bytes()
                    self.send_response(200)
                    self.send_header("Content-Type", "image/png")
                    self.send_header("Content-Length", str(len(data)))
                    self.end_headers()
                    self.wfile.write(data)
                    return

            self.send_response(404)
            self.end_headers()

        def do_POST(self):
            if self.path == "/save":
                length = int(self.headers.get("Content-Length", "0"))
                raw = self.rfile.read(length)
                body = json.loads(raw.decode("utf-8"))
                raw_path = body.get("path") or DEFAULT_OUTPUT_FILE
                data = body.get("data", [])
                target = self.resolve_json_path(raw_path)
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(
                    json.dumps(data, ensure_ascii=False, indent=4) + "\n",
                    encoding="utf-8",
                )
                resp = json.dumps(
                    {"ok": True, "count": len(data), "resolvedPath": str(target)},
                    ensure_ascii=False,
                ).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Content-Length", str(len(resp)))
                self.end_headers()
                self.wfile.write(resp)
                return

            self.send_response(404)
            self.end_headers()

    return Handler


def main():
    cwd = Path(".").resolve()
    png_files = list_png_files(cwd)
    if not png_files:
        print("Aucun fichier .png trouvé dans le dossier courant.")
        return

    levels = get_levels()
    html_content = build_html_page(png_files, levels, DEFAULT_OUTPUT_FILE)
    server = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(cwd, html_content))
    port = server.server_address[1]
    url = f"http://127.0.0.1:{port}/"

    print(f"Serveur lancé sur {url}")
    print(f"{len(png_files)} images .png chargées.")
    print("Appuie sur Ctrl+C dans le terminal pour quitter.")

    webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nArrêt du serveur.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()