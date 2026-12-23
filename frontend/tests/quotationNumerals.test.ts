import { test } from "node:test";
import assert from "node:assert/strict";
import { previewQuotationNumerals } from "../src/quotationNumerals.ts";
import { quotationRequest, type QuotationDraft } from "../src/quotationReview.ts";

const source={id:"quotation-source",version:1,content_hash:"a".repeat(64),env:"staging"};
function draft(): QuotationDraft {
  return {currency:"AED",lines:[{description:"مضخة ٢٣",quantity:"٢",unit_price:"١٠",stated_total:"٢٠"}],
    stated_subtotal:"٢٠",tax_percent:"٥",stated_tax:"١",stated_total:"٢١",compared_with_source:true};
}
test("Arabic-Indic and extended Arabic-Indic digits map literally to 0 through 9",()=>{
  for(const [typed,converted] of [["٠١٢٣٤٥٦٧٨٩","0123456789"],["۰۱۲۳۴۵۶۷۸۹","0123456789"]]){
    const input=draft();input.stated_total=typed;
    assert.equal(previewQuotationNumerals(input).next.stated_total,converted);
  }
});
test("two and three remain distinct without OCR-style correction or inference",()=>{
  for(const [typed,converted] of [["٢٣","23"],["٣٢","32"],["۲۳","23"],["۳۲","32"]]){
    const input=draft();input.lines[0].quantity=typed;
    assert.equal(previewQuotationNumerals(input).next.lines[0].quantity,converted);
  }
});
test("the Arabic decimal separator preserves order, precision and trailing zeroes",()=>{
  const input=draft();input.lines[0].unit_price="١٠٫٥٠";input.stated_tax="۰٫۰۵";
  const result=previewQuotationNumerals(input);
  assert.equal(result.next.lines[0].unit_price,"10.50");
  assert.equal(result.next.stated_tax,"0.05");
  assert.equal(result.changes.find(row=>row.field==="Line 1 unit price")?.typed,"١٠٫٥٠");
});
test("preview is immutable and applying requires fresh source confirmation",()=>{
  const input=draft(),before=structuredClone(input),result=previewQuotationNumerals(input);
  assert.deepEqual(input,before);assert.equal(result.changes.length,7);
  assert.equal(result.next.compared_with_source,false);
  assert.throws(()=>quotationRequest(source,result.next));
  const request=quotationRequest(source,{...result.next,compared_with_source:true});
  assert.equal(request.expected_content_hash,source.content_hash);
  assert.equal(request.lines[0].quantity,"2");assert.equal(request.stated_total,"21");
  input.lines[0].unit_price="999";
  assert.equal(result.next.lines[0].unit_price,"10");
});
test("descriptions and currency are never converted or treated as source facts",()=>{
  const result=previewQuotationNumerals(draft());
  assert.equal(result.next.lines[0].description,"مضخة ٢٣");assert.equal(result.next.currency,"AED");
  assert.equal("approval_granted" in result.next,false);
});
test("blank fields remain blank so partial entry does not invent amounts",()=>{
  const input=draft();input.lines[0].unit_price="";input.stated_total="";
  const result=previewQuotationNumerals(input);
  assert.equal(result.next.lines[0].unit_price,"");assert.equal(result.next.stated_total,"");
  assert.equal(result.changes.some(row=>row.field==="Stated grand total"),false);
});
test("grouping, whitespace, mixed families, signs and unsupported glyphs refuse the entire preview",()=>{
  for(const bad of ["١٬٠٠٠","1,000","١ ٠٠٠","١\u00a0٠٠٠"," ٢","٢\n","+٢","−٢","٢٪","٢e٣",
    "١.٢.٣","١٫٢.٣","1٢","١۲","\u202e٢","１２","O.5","I0","\u200f٢","١".repeat(33)]){
    const input=draft();input.lines[0].unit_price=bad;const before=structuredClone(input);
    assert.throws(()=>previewQuotationNumerals(input),/Line 1 unit price needs manual editing/);
    assert.deepEqual(input,before);
  }
});
test("literal conversion does not repair leading zeroes, excess precision or invalid rates",()=>{
  for(const [key,typed] of [["stated_total","٠١"],["stated_total","١٫٠٠١"],["tax_percent","١٠٠٫٠٠١"]] as const){
    const input=draft();input[key]=typed;
    const result=previewQuotationNumerals(input);
    assert.throws(()=>quotationRequest(source,{...result.next,compared_with_source:true}));
  }
});
test("line count and numeric preview input are bounded without truncation",()=>{
  for(const count of [0,26]){
    const input=draft();input.lines=Array(count).fill(input.lines[0]);
    assert.throws(()=>previewQuotationNumerals(input));
  }
  const input=draft();input.lines=Array.from({length:25},()=>({...input.lines[0]}));
  assert.equal(previewQuotationNumerals(input).changes.length,79);
  input.stated_total="١".repeat(32);
  assert.equal(previewQuotationNumerals(input).next.stated_total,"1".repeat(32));
});
test("ASCII drafts produce no conversion rows and remain independent copies",()=>{
  const ascii=previewQuotationNumerals(draft()).next;
  const result=previewQuotationNumerals(ascii);
  assert.deepEqual(result.changes,[]);assert.notEqual(result.next,ascii);
  assert.notEqual(result.next.lines[0],ascii.lines[0]);
});
