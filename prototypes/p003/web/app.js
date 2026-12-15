"use strict";

const $ = id => document.getElementById(id);
const roles = ["invoices", "payments", "events"];
const downstream = roles.slice(1);
const names = {invoices: "Invoices", payments: "Payments", events: "Events"};
const files = Object.create(null);
const fileNames = Object.create(null);
const rawHeaders = Object.create(null);
const fields = {
  invoices: ["invoice_id","amount","currency","channel","payment_scope","invoice_time","amount_unit"],
  payments: ["payment_id","amount","currency","payment_time","amount_unit"],
  events: ["event_id","status","minutes","event_time","duration_unit"]
};
const assigned = Object.fromEntries(roles.map(role => [role,role]));
const fieldMaps = Object.create(null);
function fileAlias(slot) {
  const name = fileNames[slot];
  return roles.filter(r => fileNames[r] === name).length > 1 ? slot + "/" + name : name;
}
function payloadFiles() {
  return {
    files: Object.fromEntries(roles.map(slot => [fileAlias(slot), files[slot]])),
    mapping: {
      roles: Object.fromEntries(roles.map(role => [role,fileAlias(assigned[role])])),
      columns: fieldMaps
    }
  };
}
function renderMapping() {
  const box = $("mapping-cards");
  box.replaceChildren();
  $("mapping").hidden = !roles.every(slot => rawHeaders[slot]);
  if ($("mapping").hidden) return;
  for (const role of roles) {
    const slot = assigned[role];
    const card = element("div",null,"card");
    const choose = selectColumn(names[role] + " file", roles.map(fileAlias), "role-"+role, fileAlias(slot));
    const select = choose.querySelector("select");
    select.firstChild.remove();
    select.onchange = () => {
      const next = roles.find(r => fileAlias(r) === select.value);
      const previousOwner = roles.find(r => assigned[r] === next);
      assigned[previousOwner] = slot;
      assigned[role] = next;
      delete fieldMaps[role];
      delete fieldMaps[previousOwner];
      resetProfile();
      renderMapping();
      message("File assignments changed. Profile datasets to review the new relationships.");
    };
    card.append(choose);
    const columns = disclosure("Map " + names[role].toLowerCase() + " fields");
    const headers = rawHeaders[slot];
    if (!fieldMaps[role]) fieldMaps[role] = Object.fromEntries(fields[role].filter(f => headers.includes(f)).map(f => [f,f]));
    for (const field of fields[role]) {
      const entry = selectColumn(field,headers,"field-"+role+"-"+field,fieldMaps[role][field]);
      const input = entry.querySelector("select");
      input.firstChild.textContent = "Use original headers";
      input.onchange = () => {
        if (input.value) fieldMaps[role][field] = input.value;
        else delete fieldMaps[role][field];
        resetProfile();
        message("Column mapping changed. Profile datasets again before confirming.");
      };
      columns.append(entry);
    }
    card.append(columns);
    box.append(card);
  }
}
const readTickets = Object.create(null);
const keyTickets = Object.create(null);
const ready = Object.create(null);
let epoch = 0;
let sampleTicket = 0;
let sampleLoaded = false;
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

function clearSources(keepInput) {
  for (const role of roles) {
    readTickets[role]++;
    assigned[role] = role;
    delete rawHeaders[role];
    delete fieldMaps[role];
    delete files[role];
    delete fileNames[role];
    if (role !== keepInput) $(role).value = "";
    $(role + "-state").textContent = "Awaiting file";
  }
}

for (const role of roles) {
  readTickets[role] = 0;
  const card = element("div", null, "card");
  const label = element("label", "Source file " + (roles.indexOf(role)+1));
  label.htmlFor = role;
  const input = element("input");
  input.type = "file";
  input.id = role;
  input.accept = ".csv,text/csv";
  const output = element("output", "Awaiting file");
  output.id = role + "-state";
  output.htmlFor = role;
  card.append(label, input, output);
  $("uploads").append(card);
  input.addEventListener("change", async () => {
    sampleTicket++;
    if (sampleLoaded) {
      clearSources(role);
      sampleLoaded = false;
    }
    const ticket = ++readTickets[role];
    delete files[role];
    delete rawHeaders[role];
    delete fieldMaps[roles.find(r => assigned[r] === role)];
    renderMapping();
    resetProfile();
    const file = input.files[0];
    output.textContent = file ? "Reading file…" : "Awaiting file";
    message("");
    if (!file) return;
    try {
      if (file.size > 512 * 1024) throw Error("Choose a file of 512 KiB or smaller.");
      const data = new TextDecoder("utf-8", {fatal:true}).decode(await file.arrayBuffer());
      if (ticket !== readTickets[role]) return;
      let headers;
      try { headers = (await post("/headers",{csv:data})).headers; }
      catch (error) {
        if (ticket !== readTickets[role]) return;
        message(error.message,true);
      }
      if (ticket !== readTickets[role]) return;
      files[role] = data;
      fileNames[role] = file.name;
      rawHeaders[role] = headers;
      renderMapping();
      output.textContent = file.name + " · " + file.size.toLocaleString() + " bytes";
      updateProfileButton();
      if (headers && !$("profile").disabled) message("Three sources ready. Profile datasets to inspect matching keys.");
    } catch (error) {
      if (ticket !== readTickets[role]) return;
      output.textContent = "Choose another UTF-8 CSV.";
      message(names[role] + " — " + error.message, true);
    }
  });
}
$("sample").onclick = async () => {
  const ticket = ++sampleTicket;
  clearSources();
  sampleLoaded = false;
  resetProfile();
  renderMapping();
  message("Loading synthetic files…");
  try {
    const contents = await Promise.all(roles.map(async role => {
      const response = await fetch("/samples/routing/" + role + ".csv");
      if (!response.ok) throw Error("Could not load the " + role + " sample.");
      const csv = await response.text();
      return {csv,headers:(await post("/headers",{csv})).headers};
    }));
    if (ticket !== sampleTicket) return;
    roles.forEach((role, index) => {
      files[role] = contents[index].csv;
      fileNames[role] = role+".csv";
      rawHeaders[role] = contents[index].headers;
      $(role + "-state").textContent = role + ".csv · synthetic sample";
    });
    updateProfileButton();
    renderMapping();
    sampleLoaded = true;
    await profileSources(true);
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
function renderRelationships({profiles,suggestions}, useSampleKeys) {
  $("key-hint").textContent = "Suggestions favor exact overlap on both sides and distinct shared values. Review each pair or select other columns, then confirm.";
  for (const role of downstream) {
    keyTickets[role] = 0;
    const box = element("div",null,"relationship");
    const options = suggestions[role];
    const best = options[0];
    box.append(element("h3","Invoices → " + names[role]));
    const selectors = element("div",null,"pair");
    selectors.append(selectColumn("Invoice column",profiles.invoices.headers,role+"-left",useSampleKeys ? "invoice_id" : best?.left),
                     selectColumn(names[role]+" column",profiles[role].headers,role+"-right",useSampleKeys ? "invoice_ref" : best?.right));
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
        const item = known || await post("/relationship",{...payloadFiles(),role,left,right});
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
async function profileSources(useSampleKeys) {
  resetProfile();
  const generation = epoch;
  $("profile").disabled = true;
  message("Profiling the three sources…");
  try {
    const payload = await post("/profile",payloadFiles());
    if (generation !== epoch) return;
    profilePayload = payload;
    renderProfiles(payload.profiles);
    renderRelationships(payload, useSampleKeys);
    step("profile-panel");
    message("Profile complete. Inspect column quality and confirm the two matching keys.");
    $(useSampleKeys ? "key-panel" : "profile-panel").scrollIntoView();
  } catch (error) { if (generation === epoch) message(error.message,true); }
  finally { if (generation === epoch) updateProfileButton(); }
}
$("profile").onclick = () => profileSources(false);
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
      const cut = ref.lastIndexOf(":");
      const filename = profilePayload?.source_mapping?.[ref.slice(0,cut)]?.file;
      const row = disclosure(filename ? filename + " · row " + ref.slice(cut+1) : ref);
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
const stateNames = {
  confirmed_discrepancy:"Confirmed discrepancy", suspected_discrepancy:"Suspected discrepancy",
  unresolved:"Unresolved", clean:"Clean"
};
function renderFinding(c, measured, records) {
  const panel = disclosure(c.case_id,"finding");
  panel.dataset.state = c.state;
  panel.firstChild.append(element("span",stateNames[c.state],"tag"));
  panel.addEventListener("toggle", () => {
    if (!panel.open || panel.childElementCount > 1) return;
    panel.append(element("h3","Decision rule"),element("p",c.rule),
      element("p",c.amount == null ? "Amount unknown." : "Invoice minus observed payments: " + c.amount + " " + c.currency));
    if (measured) panel.append(element("p",measured.formula),
      element("p", measured.minutes == null ? "Linked duration unknown." :
        measured.minutes + " recorded event minutes · " + measured.duration_coverage + " duration coverage for linked records · operational rank " + measured.minutes_rank));
    panel.append(sourceList(c.sources,records));
    if (!c.hypotheses.length) {
      if (c.state !== "clean") panel.append(element("p","Cause unknown. No ranked association is available."));
      return;
    }
    panel.append(element("h3","Ranked hypotheses"));
    c.hypotheses.forEach((h,index) => {
      const card = element("div",null,"evidence");
      card.append(element("h4",(index+1) + ". " + h.title),
        element("p",comparisonDirection(h.score) + " · " + h.ranking + " · " + (h.score == null ? "unscored" : (100*h.score).toFixed(1) + " percentage points")),
        element("h4","Observed comparison"),element("p",h.support),
        element("h4","Counterexamples and limitations"),element("p",h.conflict),element("p",h.uncertainty),
        element("p","Event order: " + h.time_order.replaceAll("_"," ")));
      if (h.alternatives.length) card.append(element("p","Other observed signals: " + h.alternatives.join(", ")));
      card.append(element("h4","How to falsify"),element("p",h.test),sourceList(h.sources,records));
      panel.append(card);
    });
  });
  return panel;
}
const queues = {
  collections_review:["Confirmed shortfalls · collections review", "Verify the balance before any collection action."],
  cash_application:["Overpayments · cash application", "Review allocation or credit separately from shortfalls."],
  unapplied_payment:["Unapplied payments", "Check the payment reference and locate the correct invoice. Not netted against any balance."],
  evidence_review:["Evidence review", "Check extract coverage, ownership or currency before taking financial action."],
  no_action:["Clean · no action", "These invoices reconcile in the supplied snapshot."]
};
function renderResults({summary,findings,cases,payment_exceptions,unknowns,source_records}) {
  $("result-hint").textContent = "Expand a case to review its decision rule, amount and original records. Ranked hypotheses describe observed associations.";
  const metrics = element("div",null,"metrics");
  for (const [state,label] of Object.entries(stateNames)) {
    metrics.append(metric(label,cases.filter(c => c.state === state).length));
  }
  const snapshot = element("div",null,"metrics");
  for (const [field,label] of [
    ["confirmed_shortfall_by_currency","confirmed shortfall"], ["suspected_shortfall_by_currency","suspected shortfall"],
    ["gap_by_currency","observed gap"], ["overpayment_by_currency","overpayments"]
  ]) {
    for (const [currency,total] of Object.entries(summary[field])) {
      snapshot.append(metric(currency + " " + label,total));
    }
  }
  const unknownDuration = findings.length > 0 && summary.unknown_duration_findings === findings.length;
  snapshot.append(metric("Recorded event time",unknownDuration ? "Unknown" : summary.minutes + " min"));
  const coverage = summary.partial_duration_findings + " partial and " + summary.unknown_duration_findings +
    " unknown durations across " + findings.length + " cases with positive observed gaps.";
  $("impact").replaceChildren(metrics,element("h3","Amounts by evidence and currency"),
    element("p","Observed gap is confirmed plus suspected shortfalls. Overpayments and unapplied payments are not netted. Confirmed shortfall is not proof of collectible debt."),
    snapshot,element("p",coverage),element("p","Exact replays excluded — " + roles.map(r => r + " " + summary.replays[r]).join(", ") + ".","muted"));
  const report = investigationReport({summary,cases,payment_exceptions}, queues);
  const review = element("div",null,"evidence");
  review.append(element("h3", report.count + " items for review"));
  for (const group of report.groups) {
    review.append(element("p",group.count + " × " + group.label + ". " + group.action));
  }
  const download = element("button","Download review (.txt)");
  download.type = "button";
  download.onclick = () => {
    const link = document.createElement("a");
    link.href = URL.createObjectURL(new Blob([report.text], {type:"text/plain;charset=utf-8"}));
    link.download = "ledgerdesk-review.txt";
    link.click();
    setTimeout(() => URL.revokeObjectURL(link.href), 10000);
  };
  review.append(download,element("p","Includes case IDs, amounts, rules and row references. Keep the file private.","muted"));
  $("impact").prepend(review);
  $("findings").replaceChildren();
  if (!findings.length) $("findings").append(element("p","No measured positive shortfalls among comparable invoices."));
  const measured = new Map(findings.map(f => [f.case,f]));
  const byId = new Map(cases.map(c => [c.case_id,c]));
  const ordered = [...findings.map(f => byId.get(f.case)), ...cases.filter(c => !measured.has(c.case_id))];
  for (const [queue,[label,action]] of Object.entries(queues)) {
    const rows = ordered.filter(c => c.disposition === queue);
    const payments = payment_exceptions.filter(p => p.disposition === queue);
    if (!rows.length && !payments.length) continue;
    const section = element("section",null,"queue");
    section.dataset.queue = queue;
    section.append(element("h3",label),element("p",action,"muted"));
    rows.forEach(c => section.append(renderFinding(c,measured.get(c.case_id),source_records)));
    for (const payment of payments) {
      const row = element("div",null,"evidence");
      row.append(element("strong",payment.sources[0]),
        element("p",payment.rule),
        element("p",payment.amount == null ? "Amount unknown for routing." : "Payment: " + payment.amount + " " + payment.currency),
        sourceList(payment.sources,source_records));
      section.append(row);
    }
    $("findings").append(section);
  }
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
    const response = await post("/investigate",{...payloadFiles(),keys,confirmed:true});
    if (ticket !== analysisTicket) return;
    renderResults(response);
    step("result-panel");
    message("Investigation complete. Expand a finding to inspect its calculation, hypotheses and source rows.");
    $("result-panel").scrollIntoView();
  } catch (error) { if (ticket === analysisTicket) message(error.message,true); }
  finally { if (ticket === analysisTicket) updateConfirm(); }
};
