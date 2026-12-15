const assert = require("node:assert/strict");
const report = require("../web/report.js");
const data = {
  summary:{gap_by_currency:{USD:"70",EUR:"2"},confirmed_shortfall_by_currency:{USD:"40"},
    suspected_shortfall_by_currency:{USD:"30",EUR:"2"},overpayment_by_currency:{USD:"12"}},
  cases:[{case_id:"A",disposition:"collections_review",amount:"40",currency:"USD",rule:"complete",sources:["invoices:2"]},
    {case_id:"B",disposition:"no_action"}, {case_id:"C",disposition:"evidence_review",amount:null,sources:["invoices:4"]}],
  payment_exceptions:[{disposition:"unapplied_payment",sources:["payments:7"],amount:"25",currency:"USD"}],
  source_records:{secret:"PRIVATE_MARKER"}
};
const result = report(data,{collections_review:["Collections","Check balance"],evidence_review:["Evidence","Check coverage"],unapplied_payment:["Payments","Check reference"]});
assert.equal(result.count,3);
for (const phrase of ["USD 70","EUR 2","USD 40","USD 30","USD 12","USD 25","payments:7","Unknown","Check balance"])
  assert.ok(result.text.includes(phrase),phrase);
assert.ok(!result.text.includes("PRIVATE_MARKER"));
assert.equal(report({...data,cases:[],payment_exceptions:[]},{}).count,0);
