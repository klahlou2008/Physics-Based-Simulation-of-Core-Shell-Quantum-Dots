"use strict";
const by = id => document.getElementById(id);
const text = (id, value) => { by(id).textContent = value; };
const records = new Map();
let selected = new Set(), current, detail, settings, db, batchAbort, revision = 0, busy = false;
const form = by("batchForm");
let latestBatch = [], batchFilename;
form.elements.mode.onchange = () => { form.elements.seed.disabled = form.elements.mode.value !== "random"; };

function options(select, entries) {
    select.replaceChildren(...entries.map(([value, label]) => new Option(label, value)));
}

function svgChart(record) {
    const width = 840, height = 325, xmin = 330, xmax = 1000;
    const left = 68, top = 43, right = 816, bottom = 267;
    const x = n => left + (n - xmin) / (xmax - xmin) * (right - left);
    const y = n => bottom - n * (bottom - top);
    const ticks = [330,400,500,600,700,800,900,1000];
    const xTicks = ticks.map(n => `<path d="M${x(n)} ${top}V${bottom}" stroke="#26394a"/><text x="${x(n)}" y="285" text-anchor="middle">${n}</text>`).join("");
    const yTicks = [0,.25,.5,.75,1].map(n => `<path d="M${left} ${y(n)}H${right}" stroke="#26394a"/><text x="59" y="${y(n)+4}" text-anchor="end">${n}</text>`).join("");
    const traces = [
        [record.absorption, "#7ac1ff", record.absorption_peak_nm],
        [record.emission, "#70ebac", record.emission_peak_nm]
    ].map(([values, color, peak]) => {
        const points = record.wavelength_nm.map((n,i) => n >= xmin && n <= xmax ? `${x(n).toFixed(2)},${y(values[i]).toFixed(2)}` : "").filter(Boolean).join(" ");
        const marker = peak >= xmin && peak <= xmax ? `<path d="M${x(peak)} ${top}V${bottom}" stroke="${color}" stroke-dasharray="4 4" opacity=".6"/>` : "";
        return marker + `<polyline points="${points}" fill="none" stroke="${color}" stroke-width="2.4"/>`;
    }).join("");
    return `<svg xmlns="http://www.w3.org/2000/svg" class="chart" viewBox="0 0 ${width} ${height}" role="img" aria-label="Calculated absorption and emission spectra"><rect width="100%" height="100%" rx="10" fill="#0a1521"/><g font-family="system-ui,sans-serif" font-size="13" fill="#b1c5d5">${xTicks}${yTicks}${traces}<text x="69" y="25" fill="#7ac1ff">— Absorption</text><text x="205" y="25" fill="#70ebac">— Emission</text><text x="435" y="310" text-anchor="middle">Wavelength (nm)</text><text x="17" y="155" text-anchor="middle" transform="rotate(-90 17 155)">Relative intensity</text></g></svg>`;
}

function renderDot() {
    const r = +by("radius").value, s = +by("thickness").value;
    text("radiusValue", r.toFixed(2) + " nm");
    text("thickValue", s.toFixed(2) + " nm");
    const inner = r * 11, outer = (r + s) * 11;
    const core = by("core").value === "CdSe" ? "#304f70" : "#584a86";
    const shell = by("shell").value === "CdS" ? "#4dbda8" : "#91cc70";
    by("dot").innerHTML = `<circle cx="160" cy="75" r="${outer}" fill="${shell}"/><circle cx="160" cy="75" r="${inner}" fill="${core}"/><path d="M20 141h11m-11 -4v8m11 -8v8" stroke="#254658" fill="none"/><text x="38" y="145" fill="#345565" font-family="sans-serif" font-size="12">1 nm</text>`;
}

async function post(path, request, signal) {
    const response = await fetch(path, {method:"POST", headers:{"Content-Type":"application/json"}, body:JSON.stringify(request), signal});
    if (!response.ok) throw new Error((await response.json()).error || "Request failed.");
    return response;
}

async function update() {
    renderDot();
    revision++;
    ["save","singleCSV","singleSVG"].forEach(id => by(id).disabled = true);
    if (busy) return;
    busy = true;
    const requested = revision;
    try {
        const response = await post("/api/single", {
            geometry:[by("core").value, +by("radius").value, by("shell").value, +by("thickness").value],
            model:by("model").value
        });
        const result = await response.json();
        if (requested !== revision) return;
        current = result;
        text("gap", result.electronic_gap_ev.toFixed(3) + " eV");
        text("absPeak", result.absorption_peak_nm.toFixed(1) + " nm");
        text("plPeak", result.emission_peak_nm.toFixed(1) + " nm");
        by("singleChart").innerHTML = svgChart(result);
        text("singleStatus", result.metadata.validation_status + " · Approximate band-edge spectra");
        by("singleStatus").classList.remove("error");
        ["save","singleCSV","singleSVG"].forEach(id => by(id).disabled = false);
    } catch (err) {
        if (requested === revision) {
            text("singleStatus", err.message);
            by("singleStatus").classList.add("error");
        }
    } finally {
        busy = false;
        if (requested !== revision) update();
    }
}

function database() {
    return new Promise((resolve, reject) => {
        const req = indexedDB.open("dlb-simulations-v1", 1);
        req.onupgradeneeded = () => req.result.createObjectStore("spectra", {keyPath:"simulation_id"});
        req.onsuccess = () => resolve(req.result);
        req.onerror = () => reject(req.error);
    });
}

function stored() {
    return new Promise((resolve, reject) => {
        const req = db.transaction("spectra").objectStore("spectra").getAll();
        req.onsuccess = () => resolve(req.result);
        req.onerror = () => reject(req.error);
    });
}

function save(result) {
    records.set(result.simulation_id, result);
    if (!db) return;
    const tx = db.transaction("spectra", "readwrite");
    tx.onerror = () => text("dbStatus", "Browser storage is unavailable. Export JSON before closing.");
    tx.objectStore("spectra").put(result);
}

function download(filename, content, type) {
    const anchor = document.createElement("a");
    const url = URL.createObjectURL(new Blob(Array.isArray(content) ? content : [content], {type}));
    anchor.href = url;
    anchor.download = filename;
    anchor.click();
    setTimeout(() => URL.revokeObjectURL(url), 2000);
}

function dlCSV(record) {
    const lines = record.wavelength_nm.map((n,i) => `${n},${record.absorption[i]},${record.emission[i]}`);
    download(record.simulation_id + ".csv", "wavelength_nm,absorption_relative,emission_relative\n" + lines.join("\n") + "\n", "text/csv");
}
function dlSVG(record) { download(record.simulation_id + ".svg", svgChart(record), "image/svg+xml"); }
function dlJSON(result, filename) {
    const parts = ['{"format":"dlb-json-v1","data_kind":"synthetic","records":['];
    for (const row of result) {
        if (parts.length > 1) parts.push(",");
        parts.push(JSON.stringify(row));
    }
    parts.push("]}");
    download(filename, parts, "application/json");
}

const columns = [["simulation_id","ID"],["core_material","Core"],["core_radius_nm","Radius (nm)"],["shell_material","Shell"],["shell_thickness_nm","Shell (nm)"],["electronic_gap_ev","Gap (eV)"],["absorption_peak_nm","Abs. (nm)"],["emission_peak_nm","PL (nm)"]];
let sortKey = "simulation_id", descending = false;

function btn(label, click) {
    const button = document.createElement("button");
    button.textContent = label;
    button.onclick = click;
    return button;
}
function renderDatabase() {
    const search = by("search").value.toLowerCase(), filter = by("filter").value;
    const rows = [...records.values()].filter(r => {
        const pair = r.core_material + "/" + r.shell_material;
        return (!filter || filter === pair) && (pair + " " + r.simulation_id + " " + r.metadata.model).toLowerCase().includes(search);
    });
    rows.sort((a,b) => {
        const p = a[sortKey], q = b[sortKey];
        return (typeof p === "number" ? p-q : p.localeCompare(q)) * (descending ? -1 : 1);
    });
    const fragment = document.createDocumentFragment();
    for (const r of rows) {
        const tr = document.createElement("tr");
        const select = document.createElement("input");
        select.type = "checkbox";
        select.checked = selected.has(r.simulation_id);
        select.setAttribute("aria-label", "Select " + r.simulation_id);
        select.onchange = () => {
            if (select.checked) selected.add(r.simulation_id);
            else selected.delete(r.simulation_id);
            updateSelection();
        };
        tr.insertCell().append(select);
        for (const [key] of columns) tr.insertCell().textContent = typeof r[key] === "number" ? r[key].toFixed(2) : r[key];
        tr.insertCell().append(btn("View spectra", () => {
            detail = r;
            by("details").hidden = false;
            text("detailTitle", r.core_material+"/"+r.shell_material+" · "+r.simulation_id);
            by("detailChart").innerHTML = svgChart(r);
            by("details").scrollIntoView({block:"nearest"});
        }));
        fragment.append(tr);
    }
    by("rows").replaceChildren(fragment);
    text("dbStatus", rows.length + " shown · " + records.size + " stored");
    updateSelection();
}
function updateSelection() {
    by("exportSelected").disabled = !selected.size;
    by("exportAll").disabled = !records.size;
}
function tab(id) {
    for (const button of document.querySelectorAll("[data-tab]")) {
        button.setAttribute("aria-pressed", String(button.dataset.tab === id));
        by(button.dataset.tab).hidden = button.dataset.tab !== id;
    }
    if (id === "database") renderDatabase();
}

form.addEventListener("submit", async event => {
    event.preventDefault();
    const f = new FormData(form);
    const request = {
        pairs: f.getAll("pair").map(x => x.split("/")), model:f.get("model"),
        mode:f.get("mode"), count:+f.get("count"), seed:f.get("seed") ? Number(f.get("seed")) : crypto.getRandomValues(new Uint32Array(1))[0],
        radius:[+f.get("rmin"),+f.get("rmax")], shell:[+f.get("smin"),+f.get("smax")]
    };
    by("runBatch").disabled = true;
    by("stopBatch").disabled = false;
    by("progress").value = 0;
    by("progress").max = request.count;
    text("batchStatus", "Starting…");
    batchAbort = new AbortController();
    let done = 0, added = 0, complete = false;
    const batchRows = [];
    const seedLabel = request.mode === "random" ? " Seed " + request.seed + "." : "";
    try {
        const response = await post("/api/batch", request, batchAbort.signal);
        const reader = response.body.getReader(), decoder = new TextDecoder();
        let buffer = "";
        function consume(line) {
            if (!line) return;
            const item = JSON.parse(line);
            if (item.error) throw new Error(item.error);
            if (item.complete) complete = true;
            if (item.record) {
                if (done === 0) {
                    latestBatch = batchRows;
                    batchFilename = "spectra-" + request.mode + "-" + new Date().toISOString().replace(/[:.]/g,"-") + ".json";
                    by("exportBatch").disabled = true;
                }
                if (!records.has(item.record.simulation_id)) added++;
                batchRows.push(item.record);
                save(item.record);
                by("progress").value = ++done;
            }
        }
        while (true) {
            const packet = await reader.read();
            if (packet.done) break;
            buffer += decoder.decode(packet.value, {stream:true});
            const lines = buffer.split("\n");
            buffer = lines.pop();
            lines.forEach(consume);
            text("batchStatus", done + " / " + request.count + " simulations generated");
        }
        consume(buffer + decoder.decode());
        if (!complete || done !== request.count) throw new Error("The stream ended early.");
        text("batchStatus", done + " simulations generated. " + added + " new · " + records.size + " in database." + seedLabel);
    } catch (err) {
        text("batchStatus", (err.name === "AbortError" ? "Batch stopped" : err.message) + " · " + done + " simulations saved.");
    } finally {
        by("exportBatch").disabled = !latestBatch.length;
        by("runBatch").disabled = false;
        by("stopBatch").disabled = true;
        if (!by("database").hidden) renderDatabase();
    }
});

async function init() {
    settings = await fetch("/api/settings").then(r => r.json());
    text("version", settings.version);
    options(by("core"), [...new Set(settings.pairs.map(p => p[0]))].map(x => [x,x]));
    function shellOptions() {
        options(by("shell"), settings.pairs.filter(p => p[0] === by("core").value).map(p => [p[1],p[1]]));
    }
    shellOptions();
    by("core").onchange = () => { shellOptions(); update(); };
    for (const id of ["shell","radius","thickness","model"]) by(id).oninput = update;
    for (const pair of settings.pairs) {
        const value = pair.join("/");
        const label = document.createElement("label"), input = document.createElement("input");
        input.type = "checkbox"; input.name = "pair"; input.value = value; input.checked = value === "CdSe/CdS";
        label.append(input, " " + value);
        by("pairs").append(label);
        by("filter").add(new Option(value,value));
    }
    const selectColumn = document.createElement("th");
    selectColumn.textContent = "Export";
    by("columns").append(selectColumn);
    for (const [key,label] of columns) {
        const th = document.createElement("th");
        th.append(btn(label, () => {
            descending = sortKey === key && !descending;
            sortKey = key;
            renderDatabase();
        }));
        by("columns").append(th);
    }
    const spectrum = document.createElement("th");
    spectrum.textContent = "Spectra";
    by("columns").append(spectrum);
    try {
        db = await database();
        for (const r of await stored()) records.set(r.simulation_id,r);
    } catch {
        text("dbStatus", "Browser storage is unavailable. Export before closing.");
    }
    update();
    fetch("/validation.json").then(r => r.json()).then(v => {
        const stats = v.holdout;
        const table = document.createElement("table");
        table.innerHTML = "<thead><tr><th>Model</th><th>Absorption MAPE</th><th>Emission MAPE</th></tr></thead>";
        const body = table.createTBody();
        for (const [name, values] of Object.entries(stats)) {
            const row = body.insertRow();
            [name,values.absorption.mape_pct.toFixed(2)+"%",values.emission.mape_pct.toFixed(2)+"%"].forEach(x => row.insertCell().textContent=x);
        }
        const note = document.createElement("p");
        note.textContent = "Five ensembles from one CdSe/CdS shell series, evaluated on TEM-derived geometries. The Chen et al. overlays use a separate digitized sample.";
        by("validation").append(note,table);
    }).catch(() => text("validation","Validation files are unavailable."));
}

document.querySelectorAll("[data-tab]").forEach(b => b.onclick = () => tab(b.dataset.tab));
by("save").onclick = () => { save(current); text("singleStatus", "Simulation saved · " + current.simulation_id); };
by("singleCSV").onclick = () => dlCSV(current);
by("singleSVG").onclick = () => dlSVG(current);
by("detailCSV").onclick = () => dlCSV(detail);
by("detailSVG").onclick = () => dlSVG(detail);
by("exportBatch").onclick = () => dlJSON(latestBatch, batchFilename);
by("exportAll").onclick = () => dlJSON([...records.values()],"all-spectra.json");
by("exportSelected").onclick = () => dlJSON([...selected].map(id => records.get(id)),"selected-spectra.json");
by("stopBatch").onclick = () => batchAbort?.abort();
by("search").oninput = renderDatabase;
by("filter").onchange = renderDatabase;
init().catch(e => text("singleStatus",e.message));
