"use strict";

const $ = id => document.getElementById(id);
const roles = ["invoices", "payments", "events"];
const downstream = roles.slice(1);
const names = {invoices: "Invoices", payments: "Payments", events: "Events"};
const descriptions = {
  invoices: "Expected amounts, currencies and channels.",
  payments: "Observed amounts and payment identifiers.",
  events: "Operational statuses, durations and event identifiers."
};
const files = Object.create(null);
const readTickets = Object.create(null);
const keyTickets = Object.create(null);
const ready = Object.create(null);
let epoch = 0;
let sampleTicket = 0;
let analysisTicket = 0;
let profilePayload;
const percent = ratio => (ratio * 100).toFixed(1).replace(/\.0$/, "") + "%";
const element = (tag, value, className) => {
  const result = document.createElement(tag);
  if (value != null) result.textContent = value;
  if (className) result.className = className;
  return result;
};
function message(value, error = false) {
  $("status").className = error ? "error" : "";
  $("status").textContent = value;
}
function step(panel) {
  for (const anchor of document.querySelectorAll("nav a")) {
    if (anchor.hash === "#" + panel) anchor.setAttribute("aria-current", "step");
    else anchor.removeAttribute("aria-current");
  }
}
function resetFindings() {
  analysisTicket++;
  for (const id of ["impact", "findings", "unknowns"]) $(id).replaceChildren();
  $("result-hint").textContent = "Confirm your relationships and investigate to see measured gaps, hypotheses and source records.";
  $("confirm").checked = false;
  $("investigate").disabled = true;
}
function resetProfile() {
  epoch++;
  profilePayload = null;
  for (const role of downstream) ready[role] = false;
  $("profiles").replaceChildren();
  $("relationships").replaceChildren();
  $("approval").hidden = true;
  $("profile-hint").textContent = "Add three datasets and profile them to inspect coverage and key quality.";
  $("key-hint").textContent = "Profile the datasets to compare matching keys before connecting rows.";
  resetFindings();
  step("source-panel");
  updateProfileButton();
}
function updateProfileButton() {
  $("profile").disabled = !roles.every(role => typeof files[role] === "string");
}
async function post(path, payload) {
  const response = await fetch(path, {method:"POST", headers:{"Content-Type":"application/json"}, body:JSON.stringify(payload)});
  const body = await response.json();
  if (!response.ok || body.error) throw Error(body.error || "The workspace could not process this request.");
  return body;
}

for (const role of roles) {
  readTickets[role] = 0;
  const card = element("div", null, "card");
  const label = element("label", names[role]);
  label.htmlFor = role;
  const input = element("input");
  input.type = "file";
  input.id = role;
  input.accept = ".csv,text/csv";
  const output = element("output", "Awaiting file");
  output.id = role + "-state";
  output.htmlFor = role;
  card.append(label, element("p", descriptions[role]), input, output);
  $("uploads").append(card);
  input.addEventListener("change", async () => {
    sampleTicket++;
    const ticket = ++readTickets[role];
    delete files[role];
    resetProfile();
    const file = input.files[0];
    output.textContent = file ? "Reading file…" : "Awaiting file";
    message("");
    if (!file) return;
    try {
      if (file.size > 512 * 1024) throw Error("Choose a file of 512 KiB or smaller.");
      const data = new TextDecoder("utf-8", {fatal:true}).decode(await file.arrayBuffer());
      if (ticket !== readTickets[role]) return;
      files[role] = data;
      output.textContent = file.name + " · " + file.size.toLocaleString() + " bytes";
      updateProfileButton();
      if (!$("profile").disabled) message("Three sources ready. Profile datasets to inspect matching keys.");
    } catch (error) {
      if (ticket !== readTickets[role]) return;
      output.textContent = "Choose another UTF-8 CSV.";
      message(names[role] + " — " + error.message, true);
    }
  });
}
$("sample").onclick = async () => {
  const ticket = ++sampleTicket;
  for (const role of roles) {
    readTickets[role]++;
    delete files[role];
    $(role).value = "";
    $(role + "-state").textContent = "Awaiting file";
  }
  resetProfile();
  message("Loading synthetic files…");
  try {
    const contents = await Promise.all(roles.map(async role => {
      const response = await fetch("/samples/" + role + ".csv");
      if (!response.ok) throw Error("Could not load the " + role + " sample.");
      return response.text();
    }));
    if (ticket !== sampleTicket) return;
    roles.forEach((role, index) => {
      files[role] = contents[index];
      $(role + "-state").textContent = role + ".csv · synthetic sample";
    });
    updateProfileButton();
    message("Sample files ready. Choose Profile datasets.");
  } catch (error) { if (ticket === sampleTicket) message(error.message, true); }
};
function disclosure(title, className) {
  const details = element("details", null, className);
  details.append(element("summary", title));
  return details;
}
function table(headers, rows) {
  const wrap = element("div", null, "scroll");
  const tbl = element("table");
  const head = tbl.createTHead().insertRow();
  for (const header of headers) head.append(element("th", header));
  const body = tbl.createTBody();
  for (const values of rows) {
    const row = body.insertRow();
    for (const value of values) row.append(element("td", value));
  }
  wrap.append(tbl);
  return wrap;
}
function renderProfiles(profiles) {
  $("profile-hint").textContent = "Coverage counts nonblank cells. Repeats count additional occurrences of each nonblank value. Type checks apply to numeric measures and currencies.";
  for (const role of roles) {
    const {headers, rows, columns} = profiles[role];
    const details = disclosure(names[role] + " · " + rows + " rows · " + headers.length + " columns");
    const values = headers.map(header => {
      const c = columns[header];
      return [header, percent(c.coverage), c.missing, c.invalid, c.distinct, c.duplicate_rows];
    });
    details.append(table(["Column","Coverage","Missing","Invalid","Distinct","Repeats"],values));
    $("profiles").append(details);
  }
}
function selectColumn(labelText, headers, id, selected) {
  const label = element("label",labelText);
  const select = element("select");
  select.id = id;
  const empty = element("option","Choose a column");
  empty.value = "";
  select.append(empty);
  for (const header of headers) {
    const option = element("option",header);
    option.value = header;
    select.append(option);
  }
  select.value = selected || "";
  label.append(select);
  return label;
}
function pairFor(role) { return [$(role + "-left").value, $(role + "-right").value]; }
function updateConfirm() {
  $("confirm").disabled = !downstream.every(role => ready[role]);
  $("investigate").disabled = $("confirm").disabled || !$("confirm").checked;
}
function renderRelationships({profiles,suggestions}) {
  $("key-hint").textContent = "Suggestions favor exact overlap on both sides and distinct shared values. Review each pair or select other columns, then confirm.";
  for (const role of downstream) {
    keyTickets[role] = 0;
    const box = element("div",null,"relationship");
    const options = suggestions[role];
    const best = options[0];
    box.append(element("h3","Invoices → " + names[role]));
    const selectors = element("div",null,"pair");
    selectors.append(selectColumn("Invoice column",profiles.invoices.headers,role+"-left",best?.left),
                     selectColumn(names[role]+" column",profiles[role].headers,role+"-right",best?.right));
    const evidence = element("div");
    evidence.id = role + "-evidence";
    box.append(selectors,evidence);
    $("relationships").append(box);
    async function evaluate() {
      const [left,right] = pairFor(role);
      const generation = epoch;
      const ticket = ++keyTickets[role];
      resetFindings();
      ready[role] = false;
      updateConfirm();
      step("key-panel");
      if (!left || !right) { evidence.textContent = "Select both columns to measure overlap."; return; }
      evidence.textContent = "Measuring overlap…";
      try {
        const known = options.find(item => item.left === left && item.right === right);
        const item = known || await post("/relationship",{files,role,left,right});
        if (generation !== epoch || ticket !== keyTickets[role]) return;
        evidence.replaceChildren(element("p", (item === best ? "Suggested pair" : "Selected pair") + " · " + item.cardinality + " · " + item.matched_keys + " shared keys"),
          element("p",item.matched_left + " invoices (" + percent(item.coverage) + ") and " + item.matched_right + " " + role + " (" + percent(item.right_coverage) + ") overlap. A direct join would produce " + item.join_rows + " rows.", "muted"),
          element("p","Risk — " + item.risk,"muted"));
        ready[role] = true;
        updateConfirm();
      } catch (error) {
        if (generation === epoch && ticket === keyTickets[role]) evidence.textContent = error.message;
      }
    }
    selectors.addEventListener("change",evaluate);
    evaluate();
    if (options.length > 1) {
      const alternatives = disclosure("Compare candidate pairs (" + options.length + ")");
      alternatives.append(table(["Invoice key",names[role]+" key","Invoice coverage","Downstream coverage","Cardinality"],options.map(item =>
        [item.left,item.right,percent(item.coverage),percent(item.right_coverage),item.cardinality])));
      box.append(alternatives);
    }
  }
  $("approval").hidden = false;
  updateConfirm();
}
$("profile").onclick = async () => {
  resetProfile();
  const generation = epoch;
  $("profile").disabled = true;
  message("Profiling the three sources…");
  try {
    const payload = await post("/profile",{files});
    if (generation !== epoch) return;
    profilePayload = payload;
    renderProfiles(payload.profiles);
    renderRelationships(payload);
    step("profile-panel");
    message("Profile complete. Inspect column quality and confirm the two matching keys.");
    $("profile-panel").scrollIntoView();
  } catch (error) { if (generation === epoch) message(error.message,true); }
  finally { if (generation === epoch) updateProfileButton(); }
};
$("confirm").addEventListener("change", () => {
  if (!$("confirm").checked) resetFindings();
  updateConfirm();
});
function sourceList(refs, records) {
  const box = element("div",null,"sources");
  const panel = disclosure("Source rows (" + refs.length + ")");
  box.append(panel);
  panel.addEventListener("toggle", () => {
    if (!panel.open || panel.childElementCount > 1) return;
    for (const ref of refs) {
      const row = disclosure(ref);
      row.append(element("pre",JSON.stringify(records[ref],null,2)));
      panel.append(row);
    }
  });
  return box;
}
function metric(label,value) {
  const tile = element("div",null,"metric");
  tile.append(element("small",label),element("strong",value));
  return tile;
}
function comparisonDirection(score) {
  if (score == null) return "Insufficient comparison";
  if (score === 0) return "No observed difference";
  return score > 0 ? "Positive association" : "Negative association";
}
function renderFinding(f,records) {
  const panel = disclosure(f.case,"finding");
  panel.firstChild.append(element("span",f.currency + " " + f.gap + " gap","tag"));
  panel.addEventListener("toggle", () => {
    if (!panel.open || panel.childElementCount > 1) return;
    panel.append(element("h3","Measured impact"),element("p",f.formula),
      element("p", f.minutes == null ? "Linked duration unknown." :
        f.minutes + " recorded event minutes · " + f.duration_coverage + " duration coverage for linked records · operational rank " + f.minutes_rank),
      sourceList(f.sources,records),element("h3","Ranked hypotheses"));
    if (!f.hypotheses.length) panel.append(element("p","No supported candidate event signal. The cause remains unresolved."));
    f.hypotheses.forEach((h,index) => {
      const card = element("div",null,"evidence");
      card.append(element("h4",(index+1) + ". " + h.title),
        element("p",comparisonDirection(h.score) + " · " + h.ranking + " · " + (h.score == null ? "unscored" : (100*h.score).toFixed(1) + " percentage points")),
        element("h4","Observed comparison"),element("p",h.support),
        element("h4","Counterexamples and limitations"),element("p",h.conflict),
        element("h4","How to falsify"),element("p",h.test),sourceList(h.sources,records));
      panel.append(card);
    });
  });
  return panel;
}
function renderResults({summary,findings,unknowns,source_records}) {
  $("result-hint").textContent = "Cases are ordered by shortfall within each currency. Operational rank compares measured event minutes across cases. Associations require a separate causal test.";
  const metrics = element("div",null,"metrics");
  metrics.append(metric("Invoices with a shortfall",summary.findings),metric("Invoices with comparable payments",summary.comparable_cases),
    metric("Invoices with an unmeasured gap",summary.abstained_cases),
    metric("Recorded time on shortfall cases",summary.findings > 0 && summary.unknown_duration_findings === summary.findings ? "Unknown" : summary.minutes + " min"));
  for (const [currency,amount] of Object.entries(summary.gap_by_currency)) metrics.append(metric(currency+" shortfall",amount));
  const coverage = "Among shortfall cases, " + summary.partial_duration_findings + " have partial linked-duration evidence and " + summary.unknown_duration_findings + " have unknown duration. Recorded time sums only usable linked event durations.";
  $("impact").replaceChildren(metrics,element("p",coverage),element("p","Exact replays excluded — " + roles.map(r => r + " " + summary.replays[r]).join(", ") + ".","muted"));
  $("findings").replaceChildren();
  for (const finding of findings) $("findings").append(renderFinding(finding,source_records));
  if (!findings.length) $("findings").append(element("p","No measured positive shortfalls among comparable invoices."));
  const exclusions = disclosure("Unknown, excluded or unattributed evidence (" + unknowns.length + ")");
  exclusions.addEventListener("toggle", () => {
    if (!exclusions.open || exclusions.childElementCount > 1) return;
    if (!unknowns.length) exclusions.append(element("p","No excluded records reported."));
    for (const entry of unknowns) {
      const row = element("div",null,"evidence");
      row.append(element("strong",entry.reason));
      const values = [];
      if (entry.amount != null) values.push("Source amount " + (entry.amount || "(blank)") + " · currency " + (entry.currency || "(unknown)") + " · amount unit " + (entry.amount_unit || "(unknown)"));
      if (entry.duration != null) values.push("Source duration " + (entry.duration || "(blank)") + " " + (entry.duration_unit || "(unit unknown)"));
      if (values.length) row.append(element("p",values.join(" · ")));
      row.append(sourceList(entry.sources,source_records));
      exclusions.append(row);
    }
  });
  $("unknowns").replaceChildren(exclusions);
}
$("investigate").onclick = async () => {
  if (!profilePayload || !$("confirm").checked || !downstream.every(role => ready[role])) return;
  const ticket = ++analysisTicket;
  const keys = Object.fromEntries(downstream.map(role => [role,pairFor(role)]));
  $("investigate").disabled = true;
  message("Investigating confirmed relationships…");
  try {
    const response = await post("/investigate",{files,keys,confirmed:true});
    if (ticket !== analysisTicket) return;
    renderResults(response);
    step("result-panel");
    message("Investigation complete. Expand a finding to inspect its calculation, hypotheses and source rows.");
    $("result-panel").scrollIntoView();
  } catch (error) { if (ticket === analysisTicket) message(error.message,true); }
  finally { if (ticket === analysisTicket) updateConfirm(); }
};
