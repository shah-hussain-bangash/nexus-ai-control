import { test } from "node:test";
import assert from "node:assert/strict";
import { comparisonRequest, checkedComparison } from "../src/quotationComparison.ts";
import type { QuotationDraft, SourcePin } from "../src/quotationReview.ts";
const sources: [SourcePin, SourcePin] = [
  { id:"first-source",version:1,content_hash:"a".repeat(64),env:"staging" },
  { id:"second-source",version:1,content_hash:"b".repeat(64),env:"staging" },
];
const context = { workspace_id:"northstar",user_id:"reviewer",environment:"staging",revision:1,binding_id:"binding" };
function drafts(): [QuotationDraft, QuotationDraft] {
  return [
    { currency:"AED",lines:[{ description:"مضخة pump",quantity:"2",unit_price:"10",stated_total:"20" }],
      stated_subtotal:"20",tax_percent:"5",stated_tax:"1",stated_total:"21",compared_with_source:false },
    { currency:"AED",lines:[{ description:"sensor",quantity:"2",unit_price:"9",stated_total:"18" }],
      stated_subtotal:"18",tax_percent:"5",stated_tax:"0.90",stated_total:"18.90",compared_with_source:false },
  ];
}
function request() { return comparisonRequest(sources,drafts(),["First quotation","Second quotation"],["sensor-1"],true); }
function response(): any {
  const amount = (value:string) => ({ calculated:value,stated:value,difference:"0.00",matches:true });
  const review = (index:number,line:string,tax:string,total:string) => ({
    format:"nexus-quotation-arithmetic-v1",currency:"AED",
    lines:[{ ...amount(line),position:1 }],summary:{ subtotal:amount(line),tax:amount(tax),total:amount(total) },
    mismatches:[],arithmetic_consistent:true,values_verified_from_source:false,approval_granted:false,
    purchase_created:false,provider_calls:0,
    source:{ document_id:sources[index].id,version:1,content_hash:sources[index].content_hash,environment:"staging" },
  });
  return { format:"nexus-quotation-comparison-v1",scope:{ workspace_id:"northstar",account_id:"reviewer",environment:"staging" },
    quotes:[{ label:"First quotation",review:review(0,"20.00","1.00","21.00") },{ label:"Second quotation",review:review(1,"18.00","0.90","18.90") }],
    item_refs:["sensor-1"],comparable:true,reasons:[],currency:"AED",
    rows:[{ position:1,item_ref:"sensor-1",first:"20.00",second:"18.00",difference:"-2.00" }],
    totals:{ subtotal:{ first:"20.00",second:"18.00",difference:"-2.00" },tax:{ first:"1.00",second:"0.90",difference:"-0.10" },
      total:{ first:"21.00",second:"18.90",difference:"-2.10" } },lower_entered_total:"second",
    values_verified_from_source:false,item_equivalence_verified:false,supplier_identity_verified:false,
    approval_granted:false,purchase_created:false,provider_calls:0,all_development_complete:false,customer_acceptance:false,production_ready:false };
}
test("requests pin two distinct sources and copy the confirmed mapped basket", () => {
  const data=drafts(), refs=[" sensor-1 "];
  const value=comparisonRequest(sources,data,["First quotation","Second quotation"],refs,true);
  assert.deepEqual(value.item_refs,["sensor-1"]);
  assert.equal(value.quotes[0].values.compared_with_source,true);
  data[0].lines[0].unit_price="999"; refs[0]="changed";
  assert.equal(value.quotes[0].values.lines[0].unit_price,"10");
  assert.equal(value.item_refs[0],"sensor-1");
});
test("missing confirmation, duplicate source, scope and mapping labels are refused", () => {
  assert.throws(() => comparisonRequest(sources,drafts(),["First","Second"],["x"],false));
  assert.throws(() => comparisonRequest([sources[0],sources[0]],drafts(),["First","Second"],["x"],true));
  assert.throws(() => comparisonRequest([sources[0],{ ...sources[1],env:"production" }],drafts(),["First","Second"],["x"],true));
  for (const refs of [[],["x"," x "],["bad\nitem"],Array(26).fill("x")])
    assert.throws(() => comparisonRequest(sources,drafts(),["First","Second"],refs,true));
  assert.throws(() => comparisonRequest(sources,drafts(),["same","same"],["x"],true));
});
test("a consistent price-only result retains exact signed differences", () => {
  const value=checkedComparison(response(),sources,request(),context);
  assert.equal(value.comparable,true); assert.equal(value.totals?.total.difference,"-2.10");
  assert.equal(value.lower_entered_total,"second");
  assert.equal("approval_granted" in value,false);
});
test("equivalent numeric spellings use the same quantity and tax assumptions", () => {
  const values=drafts();values[1].lines[0].quantity="2.000";values[1].tax_percent="5.000";
  const req=comparisonRequest(sources,values,["First quotation","Second quotation"],["sensor-1"],true);
  assert.equal(checkedComparison(response(),sources,req,context).comparable,true);
});
test("incompatible currency is displayable only with all ranked differences withheld", () => {
  const values=drafts();values[1].currency="USD";
  const req=comparisonRequest(sources,values,["First quotation","Second quotation"],["sensor-1"],true);
  const data=response();data.quotes[1].review.currency="USD";
  Object.assign(data,{ comparable:false,reasons:["currency_mismatch"],currency:null,rows:[],totals:null,lower_entered_total:null });
  assert.equal(checkedComparison(data,sources,req,context).comparable,false);
  data.rows=response().rows;
  assert.throws(() => checkedComparison(data,sources,req,context));
});
test("source, account, mapped items and authority claims must match", () => {
  for (const patch of [{ approval_granted:true },{ purchase_created:true },{ item_equivalence_verified:true },
    { supplier_identity_verified:true },{ production_ready:true },{ provider_calls:1 },{ item_refs:["other"] }])
    assert.throws(() => checkedComparison({ ...response(),...patch },sources,request(),context));
  const data=response();data.scope.account_id="other";
  assert.throws(() => checkedComparison(data,sources,request(),context));
  assert.throws(() => checkedComparison(response(),sources,request(),null));
  const changed=response();changed.quotes[1].review.source.version=2;
  assert.throws(() => checkedComparison(changed,sources,request(),context));
});
test("misstated deltas, lower-total labels and eligibility flags are rejected", () => {
  const row=response();row.rows[0].difference="0.00";
  assert.throws(() => checkedComparison(row,sources,request(),context));
  const total=response();total.totals.total.difference="-2.00";
  assert.throws(() => checkedComparison(total,sources,request(),context));
  assert.throws(() => checkedComparison({ ...response(),lower_entered_total:"first" },sources,request(),context));
  assert.throws(() => checkedComparison({ ...response(),comparable:false,reasons:[] },sources,request(),context));
});
test("large valid money values use exact integer-cent differences", () => {
  const values=drafts(), data=response();
  for (const [index,amount] of ["999999999.99","999999999.98"].entries()) {
    Object.assign(values[index],{ lines:[{ description:"bounded",quantity:"1",unit_price:amount,stated_total:amount }],
      stated_subtotal:amount,tax_percent:"0",stated_tax:"0",stated_total:amount });
    const row={ calculated:amount,stated:amount,difference:"0.00",matches:true };
    data.quotes[index].review.lines=[{ ...row,position:1 }];
    data.quotes[index].review.summary={ subtotal:row,tax:{ calculated:"0.00",stated:"0.00",difference:"0.00",matches:true },total:row };
  }
  const pair={ first:"999999999.99",second:"999999999.98",difference:"-0.01" };
  data.rows=[{ ...pair,position:1,item_ref:"sensor-1" }];
  data.totals={ subtotal:pair,tax:{ first:"0.00",second:"0.00",difference:"0.00" },total:pair };
  const req=comparisonRequest(sources,values,["First quotation","Second quotation"],["sensor-1"],true);
  assert.equal(checkedComparison(data,sources,req,context).totals?.total.difference,"-0.01");
});
