"use strict";
function investigationReport({summary, cases, payment_exceptions}, queues) {
  const rows = [...cases, ...payment_exceptions].filter(r => r.disposition !== "no_action");
  const clean = value => String(value ?? "").replace(/[\u0000-\u001f\u007f-\u009f\u2028-\u202e\u2066-\u2069]/g, " ");
  const lines = ["Ledgerdesk | Investigation review", rows.length + " items for review",
    "Observed gaps include confirmed and suspected shortfalls. Verify balances before collection.",
    "Overpayments and unapplied payments are separate. Amounts on invoices are signed gaps.", ""];
  for (const [key,label] of [["gap","Observed gap"],["confirmed_shortfall","Confirmed"],
      ["suspected_shortfall","Suspected"],["overpayment","Overpayments"]]) {
    for (const [currency,value] of Object.entries(summary[key + "_by_currency"])) {
      lines.push(label + " | " + clean(currency) + " " + clean(value));
    }
  }
  const groups = [];
  for (const [queue,[label,action]] of Object.entries(queues)) {
    const items = rows.filter(row => row.disposition === queue);
    if (!items.length) continue;
    groups.push({label, action, count:items.length});
    lines.push("", label + " (" + items.length + ")", action);
    for (const item of items) {
      const amount = item.amount == null ? "Unknown" : clean(item.currency) + " " + clean(item.amount);
      lines.push([clean(item.case_id ?? "Payment"), amount, clean(item.rule),
        item.sources.map(clean).join(", ")].join(" | "));
    }
  }
  return {groups, count:rows.length, text:lines.join("\n") + "\n"};
}
if (typeof module !== "undefined") module.exports = investigationReport;
