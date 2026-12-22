import { test } from "node:test";
import { verifyComparisonEvidence, comparisonEvidenceFilename } from "../src/comparisonEvidence.ts";
import { canonicalEvidence } from "../src/supplierEvidence.ts";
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

async function packet(): Promise<any> {
  const c=response();c.boundary="Private comparison.";
  for (const q of c.quotes) {
    q.review.rounding="ROUND_HALF_UP: each line to 2 decimals; tax once on calculated subtotal";
    q.review.boundary="Entered values only.";
  }
  const value={payload:{format:"nexus-quotation-comparison-evidence",format_version:1,
    exported_at_utc:"2026-12-22T08:00:00.123456Z",source_release:"0.16.2",scope:c.scope,
    comparison_input:request(),comparison:c,all_development_complete:false,customer_acceptance:false,
    production_ready:false,boundary:"Private unsigned snapshot."},integrity:{algorithm:"sha256",
    canonicalization:"sorted-ascii-json-v1",digest:"",authenticated_signature:false}};
  await seal(value);return value;
}
async function seal(value:any) {
  const hash=await crypto.subtle.digest("SHA-256",new TextEncoder().encode(canonicalEvidence(value.payload)));
  value.integrity.digest=Array.from(new Uint8Array(hash),n=>n.toString(16).padStart(2,"0")).join("");
}
test("valid bilingual pair snapshot matches current source and account pins",async()=>{
  const value=await packet();
  assert.equal(await verifyComparisonEvidence(value,sources,request(),context),value);
});
test("unexpected fields in packet and nested review are rejected",async()=>{
  for (const mutate of [(v:any)=>v.extra=true,(v:any)=>v.payload.extra=true,
    (v:any)=>v.payload.comparison.quotes[1].review.source.extra=true,
    (v:any)=>v.payload.comparison.rows[0].extra=true]) {
    const value=await packet();mutate(value);await seal(value);
    await assert.rejects(()=>verifyComparisonEvidence(value,sources,request(),context));
  }
});
test("request, scope, source version and authority must still match",async()=>{
  for (const mutate of [(v:any)=>v.payload.comparison_input.item_refs=["other"],
    (v:any)=>v.payload.scope={...v.payload.scope,account_id:"other"},
    (v:any)=>v.payload.comparison.quotes[1].review.source.version=2,
    (v:any)=>v.payload.comparison.approval_granted=true,
    (v:any)=>v.integrity.authenticated_signature=true]) {
    const value=await packet();mutate(value);await seal(value);
    await assert.rejects(()=>verifyComparisonEvidence(value,sources,request(),context));
  }
});
test("changed packet content fails the recorded checksum",async()=>{
  const value=await packet();value.payload.boundary="Changed private snapshot.";
  await assert.rejects(()=>verifyComparisonEvidence(value,sources,request(),context),/checksum/);
});
test("incompatible currencies export only withheld ranking",async()=>{
  const value=await packet(),req=request();req.quotes[1].values.currency="USD";
  value.payload.comparison_input=req;
  const c=value.payload.comparison;c.quotes[1].review.currency="USD";
  Object.assign(c,{comparable:false,reasons:["currency_mismatch"],currency:null,rows:[],totals:null,lower_entered_total:null});
  await seal(value);await verifyComparisonEvidence(value,sources,req,context);
  c.lower_entered_total="second";await seal(value);
  await assert.rejects(()=>verifyComparisonEvidence(value,sources,req,context));
});
test("missing account context and unsafe filenames do not leak labels",async()=>{
  const value=await packet();await assert.rejects(()=>verifyComparisonEvidence(value,sources,request(),null));
  assert.equal(comparisonEvidenceFilename(sources),"nexus-comparison-first-source-v1--second-source-v1.json");
  assert.match(comparisonEvidenceFilename([{...sources[0],id:"../private name"},sources[1]]),/^nexus-comparison-___private_name-v1/);
});
