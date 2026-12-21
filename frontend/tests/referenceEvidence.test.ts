import {test} from "node:test";
import assert from "node:assert/strict";
import {checkedReferenceList, usableReference, referenceRequest, checkedReferencePreview, referenceQueueBody,
  checkedReferenceRun, checkedReferenceCancellation, referenceNeedsFreshReview} from "../src/referenceEvidence.ts";
import {sendLiveIntent, liveIntentScope} from "../src/liveIntent.ts";
import {readRecovery} from "../src/inferenceRecovery.ts";
const hash = "a".repeat(64);
function evidence() {
  return checkedReferenceList({items:[{id: hash, evidence_id: "12345678-1234-1234-1234-123456789abc", revision:1,
    event_type:"evidence.reviewed", status:"reviewed", expires_at: Math.floor(Date.now()/1000)+1800,
    event_sha256:hash, source_readable:true, evidence_current:true,
    source:{system:"nawa-reference", document_id:"document-1", document_version:1, document_sha256:hash, chunk:1, sha256:hash}}]})[0];
}
function preview() {
  const ref=evidence(), request=referenceRequest("agent","tool","SUP-DEMO-104","00125.00","Synthetic equipment");
  const {system,...pin}=ref.source!;
  const value={preview_digest:hash, proposal_evidence:{version:2,sources:[pin],handoff:{
    evidence_id:ref.evidence_id, revision:ref.revision,event_sha256:ref.event_sha256}},
    workflow:{agent_id:"agent",steps:[{kind:"checkpoint"},{kind:"approval"},{kind:"governed_action",tool_id:"tool",
      request:{action:"purchase:create",resource:"purchase_requests",simulation:"normal",schema_version:"1",tool_version:"1.0",arguments:request.arguments}},
      {kind:"output"}]}};
  return {ref,request,value};
}
test("reference selection withholds unreadable sources and blocks expired or withdrawn evidence",()=>{
  const ref=evidence();
  assert(usableReference(ref));
  assert(!usableReference(ref,ref.expires_at));
  const withheld={...ref,source:null,source_readable:false,evidence_current:false};
  assert.equal(checkedReferenceList({items:[withheld]})[0].source,null);
  assert(!usableReference(withheld));
  assert(!usableReference({...ref,event_type:"evidence.withdrawn",status:"withdrawn",evidence_current:false}));
  for(const changed of [
    {...withheld,source:ref.source},{...ref,source:null},{...ref,id:null},{...ref,expires_at:Number.MAX_SAFE_INTEGER},
    {...ref,revision:21},{...ref,status:"withdrawn"},{...ref,source:{...ref.source,chunk:0}},
  ]) assert.throws(()=>checkedReferenceList({items:[changed]}));
  assert.throws(()=>checkedReferenceList({items:[ref,ref]}));
});
test("reference preview binds the exact source revision and normalized typed action",()=>{
  const {ref,request,value}=preview();
  assert.equal(request.arguments.amount,"125.00");
  assert.equal(checkedReferencePreview(value,ref,request).preview_digest,hash);
  for(const mutate of [
    (v:any)=>v.proposal_evidence.handoff.revision++,
    (v:any)=>v.proposal_evidence.sources[0].sha256="b".repeat(64),
    (v:any)=>v.workflow.steps[2].request.arguments.amount="1.00",
    (v:any)=>v.workflow.steps[2].tool_id="other",
    (v:any)=>v.workflow.steps.splice(1,1),
  ]) {const other=structuredClone(value);mutate(other);assert.throws(()=>checkedReferencePreview(other,ref,request));}
  assert.throws(()=>referenceRequest("agent","tool","SUP-DEMO-104","-1.00","Purchase"));
  assert.throws(()=>referenceRequest("agent","tool","SUP-DEMO-104","1.0","Purchase"));
});
test("reference queue requires visible review and complete original operation receipts",()=>{
  const {ref,request,value}=preview(), p=checkedReferencePreview(value,ref,request);
  assert.throws(()=>referenceQueueBody(p,request,false,"Reviewed."));
  assert.throws(()=>referenceQueueBody(p,request,true,"bad\nnote"));
  const queued=referenceQueueBody(p,request,true,"  Reviewed exact evidence.  ");
  assert.equal(queued.note,"Reviewed exact evidence.");
  const run={id:"recorded-run",status:"waiting_review",definition:{proposal_evidence:value.proposal_evidence,
    handoff_source:{reference:value.proposal_evidence.handoff,review_digest:hash}}};
  assert.equal(checkedReferenceRun(run,hash).id,run.id);
  assert.equal(checkedReferenceCancellation({id:run.id,status:run.status,run}).run.id,run.id);
  assert.equal(checkedReferenceCancellation({id:hash,status:"cancelled",run:null}).status,"cancelled");
  for(const receipt of [{id:hash,status:"cancelled"},{id:hash,status:"queued",run:null},
    {id:"other",status:run.status,run}]) assert.throws(()=>checkedReferenceCancellation(receipt));
  assert.throws(()=>checkedReferenceRun(run,"b".repeat(64)));
});
test("reference recovery preserves uncertain and conflicting keys, retires definite stale admissions, and stays scoped",async()=>{
  const data=new Map<string,string>(), storage={
    getItem:(key:string)=>data.get(key)||null, setItem:(key:string,value:string)=>{data.set(key,value);},
    removeItem:(key:string)=>{data.delete(key);}};
  const scope=liveIntentScope("reference-handoff","org","owner","staging");
  assert.notEqual(scope,liveIntentScope("run","org","owner","staging"));
  for(const [org,user,env] of [["other","owner","staging"],["org","reviewer","staging"],["org","owner","production"]])
    assert.notEqual(scope,liveIntentScope("reference-handoff",org,user,env));
  const body={preview_digest:hash,note:"Review note"};
  for(const code of ["NETWORK_ERROR","REFERENCE_INTENT_CONFLICT"]) {
    await assert.rejects(sendLiveIntent(storage,scope,body,async()=>{throw Object.assign(Error(code),{status:409,code});},()=>"original-reference-intent-001"));
    assert.equal(readRecovery(storage,scope)?.key,"original-reference-intent-001");
  }
  assert(!JSON.stringify([...data.values()]).includes("Review note"));
  assert(!referenceNeedsFreshReview({status:409,code:"REFERENCE_INTENT_CONFLICT"}));
  const error={status:409,code:"REFERENCE_EVIDENCE_CHANGED"};
  assert(referenceNeedsFreshReview(error));
  await assert.rejects(sendLiveIntent(storage,scope,body,async()=>{throw error;}));
  assert.equal(readRecovery(storage,scope),null);
});
