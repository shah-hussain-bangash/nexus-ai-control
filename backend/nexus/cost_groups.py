"""Operator-defined monthly ledger attribution; never provider-account verification."""
import re
from datetime import datetime,timezone
from fastapi import Request,Header,Query
from pydantic import Field,field_validator,model_validator
from sqlalchemy import select,update,func,case
from .db import WorkbenchRun,WorkspaceAsset,InferenceCall,Organization,now
from .runtime_context import runtime_environment
from .schemas import Strict
from .security import fail,digest
from .service import canonical,audit

KIND='model_cost_group_policy'
BOUNDARY='Operator-defined groups applied to the selected UTC accounting month using current mapping. Charged amounts use the app ledger and operator pricing; held reservations are estimates, not verified provider invoices or account balances. Changing groups reattributes this report without changing calls, charges, reservations, budgets or provider state.'

class Member(Strict):
    model_id:str=Field(pattern=r'^[A-Za-z0-9][A-Za-z0-9_-]{0,63}$')
    expected_model_version:int=Field(strict=True,ge=1)

class Group(Strict):
    id:str=Field(pattern=r'^[A-Za-z0-9][A-Za-z0-9_-]{0,47}$')
    label:str=Field(min_length=2,max_length=80)
    models:list[Member]=Field(default_factory=list,max_length=100)
    @field_validator('label')
    @classmethod
    def visible(cls,value):
        if len(value.strip())<2 or value.strip().casefold() in ('unassigned','all routes','total') or any(ord(c)<32 or ord(c)==127 for c in value):raise ValueError('Use a visible group name.')
        return value.strip()

class Policy(Strict):
    expected_version:int=Field(strict=True,ge=0)
    groups:list[Group]=Field(max_length=20)
    note:str=Field(min_length=10,max_length=1000)
    @field_validator('note')
    @classmethod
    def visible(cls,value):
        if len(value.strip())<10 or any(ord(c)<32 or ord(c)==127 for c in value):raise ValueError('Use a visible mapping reason.')
        return value.strip()
    @model_validator(mode='after')
    def unique(self):
        ids=[g.id for g in self.groups];labels=[g.label.casefold() for g in self.groups];models=[m.model_id for g in self.groups for m in g.models]
        if len(set(ids))!=len(ids) or len(set(labels))!=len(labels):raise ValueError('Group identifiers and names must be unique.')
        if len(models)>200 or len(set(models))!=len(models):raise ValueError('Assign at most 200 unique model routes, once each.')
        return self

class Recover(Strict):key:str=Field(pattern=r'^[A-Za-z0-9_-]{16,100}$')

def rows(db,user):
    return select(WorkbenchRun).where(WorkbenchRun.org_id==user.org_id,WorkbenchRun.env==runtime_environment(db,user.org_id),WorkbenchRun.kind==KIND)

def current(db,user):
    found=db.scalars(rows(db,user).where(WorkbenchRun.status=='active').limit(2)).all()
    if len(found)>1:fail(409,'COST_GROUP_POLICY_INCONSISTENT','Multiple active cost mappings require owner review.')
    return found[0] if found else None

def snapshot(row):
    return {'id':row.id,'status':row.status,'created':row.created,**{key:row.result[key] for key in ('version','groups','note')}} if row else {'id':None,'status':'not_configured','created':None,'version':0,'groups':[],'note':''}

def empty():return {'spent_micro_usd':0,'held_micro_usd':0,'calls':0,'charged_calls':0,'pending_calls':0,'unknown_calls':0,'other_calls':0,'routes_with_calls':0}

def public_totals(value):return {**value,'spent_micro_usd':str(value['spent_micro_usd']),'held_micro_usd':str(value['held_micro_usd'])}

def report(db,user,config,period):
    ownership={};groups={};labels=set()
    for group in config['groups']:
        if group['id'] in groups or group['label'].casefold() in labels:fail(409,'COST_GROUP_POLICY_INCONSISTENT','Duplicate cost groups require owner review.')
        groups[group['id']]={'id':group['id'],'label':group['label'],**empty()};labels.add(group['label'].casefold())
        for model in group['models']:
            if model['model_id'] in ownership:fail(409,'COST_GROUP_POLICY_INCONSISTENT','Duplicate route attribution requires owner review.')
            ownership[model['model_id']]=group['id']
    charged=InferenceCall.status.in_(('completed','reconciled'));held=InferenceCall.status.in_(('pending','unknown'))
    # All ledger amounts and state counts come from a single scoped statement.
    data=db.execute(select(InferenceCall.asset_id,func.count(),func.sum(case((charged,InferenceCall.charged),else_=0)),func.sum(case((held,InferenceCall.reserved),else_=0)),
        func.sum(case((charged,1),else_=0)),func.sum(case((InferenceCall.status=='pending',1),else_=0)),func.sum(case((InferenceCall.status=='unknown',1),else_=0)))
        .where(InferenceCall.org_id==user.org_id,InferenceCall.env==runtime_environment(db,user.org_id),InferenceCall.period==period).group_by(InferenceCall.asset_id)).all()
    unassigned=empty();total=empty()
    for model_id,calls,spent,reserved,settled,pending,unknown in data:
        value={'spent_micro_usd':int(spent or 0),'held_micro_usd':int(reserved or 0),'calls':calls,'charged_calls':int(settled or 0),'pending_calls':int(pending or 0),'unknown_calls':int(unknown or 0),'other_calls':calls-int(settled or 0)-int(pending or 0)-int(unknown or 0),'routes_with_calls':1}
        if any(number<0 for number in value.values()):fail(409,'COST_GROUP_LEDGER_INVALID','Ledger totals require private operator review.')
        bucket=groups[ownership[model_id]] if model_id in ownership else unassigned
        for key,number in value.items():bucket[key]+=number;total[key]+=number
    return {'period':period,'currency':'USD','mapping_version':config['version'],'groups':[public_totals(g) for g in groups.values()],'unassigned':public_totals(unassigned),'total':public_totals(total),'sampled_at':now()}

def register_cost_groups(app,factory,human):
    @app.get('/v1/model-cost-groups')
    def inspect(request:Request,period:str=Query('',max_length=7)):
        selected=period or datetime.now(timezone.utc).strftime('%Y-%m')
        try:
            if not re.fullmatch(r'[0-9]{4}-(0[1-9]|1[0-2])',selected):raise ValueError()
            datetime.strptime(selected,'%Y-%m')
        except ValueError:fail(422,'INVALID_ACCOUNTING_PERIOD','Use an existing calendar month in YYYY-MM form.')
        with factory() as db:
            user=human(request,db,False,'export');config=snapshot(current(db,user))
            models=db.scalars(select(WorkspaceAsset).where(WorkspaceAsset.org_id==user.org_id,WorkspaceAsset.env==runtime_environment(db,user.org_id),WorkspaceAsset.kind=='model').order_by(WorkspaceAsset.name,WorkspaceAsset.id).limit(501)).all()
            if len(models)>500:fail(409,'COST_GROUP_MODEL_CAPACITY','Review the bounded model inventory before loading cost groups.')
            return {'policy':config,'models':[{'id':m.id,'name':m.name,'version':m.version,'status':m.status} for m in models],'report':report(db,user,config,selected),'scope':{'workspace_id':user.org_id,'environment':runtime_environment(db,user.org_id)},'boundary':BOUNDARY}

    @app.get('/v1/model-cost-groups/history')
    def history(request:Request,offset:int=Query(0,ge=0,le=10000),limit:int=Query(20,ge=1,le=50)):
        with factory() as db:
            user=human(request,db,False,'export');found=db.scalars(rows(db,user).order_by(WorkbenchRun.created.desc(),WorkbenchRun.id).offset(offset).limit(limit+1)).all()
            return {'items':[snapshot(row) for row in found[:limit]],'next_offset':offset+limit if len(found)>limit else None}

    @app.post('/v1/model-cost-groups/recover')
    def recover(body:Recover,request:Request):
        with factory.begin() as db:
            user=human(request,db,True,'export');old=next((row for row in db.scalars(rows(db,user).where(WorkbenchRun.author_id==user.id)) if row.result.get('key')==digest(body.key)),None)
            if not old:fail(404,'COST_GROUP_RECEIPT_NOT_FOUND','No cost mapping matches this account and environment.')
            return {**snapshot(old),'boundary':BOUNDARY}

    @app.put('/v1/model-cost-groups',status_code=201)
    def save(body:Policy,request:Request,idempotency_key:str=Header(default='',alias='Idempotency-Key')):
        if not re.fullmatch(r'[A-Za-z0-9_-]{16,100}',idempotency_key):fail(422,'IDEMPOTENCY_KEY_REQUIRED','Use a 16–100 character intent key.')
        fingerprint=digest(canonical(body.model_dump()))
        with factory.begin() as db:
            user=human(request,db,True,'members');db.execute(update(Organization).where(Organization.id==user.org_id).values(name=Organization.name))
            old=next((row for row in db.scalars(rows(db,user).where(WorkbenchRun.author_id==user.id)) if row.result.get('key')==digest(idempotency_key)),None)
            if old:
                if old.result['fingerprint']!=fingerprint:fail(409,'IDEMPOTENCY_CONFLICT','This key belongs to a different cost mapping.')
                return {**snapshot(old),'boundary':BOUNDARY}
            active=current(db,user);version=active.result['version'] if active else 0
            if body.expected_version!=version:fail(409,'STALE_VERSION','Reload the current cost mapping before saving.')
            count=db.scalar(select(func.count()).select_from(rows(db,user).subquery()))
            if count>=200 or body.groups and count>=199:fail(429,'COST_GROUP_HISTORY_CAPACITY','History reached its bound; the final slot is reserved for clearing all groups.')
            groups=[]
            for group in body.groups:
                members=[]
                for item in group.models:
                    model=db.scalar(select(WorkspaceAsset).where(WorkspaceAsset.id==item.model_id,WorkspaceAsset.org_id==user.org_id,WorkspaceAsset.env==runtime_environment(db,user.org_id),WorkspaceAsset.kind=='model'))
                    if not model:fail(404,'COST_GROUP_MODEL_NOT_FOUND','A selected model route is unavailable in this environment.')
                    if model.version!=item.expected_model_version:fail(409,'COST_GROUP_MODEL_CHANGED','Reload the selected route before reviewing attribution.')
                    members.append({'model_id':model.id,'reviewed_model_version':model.version})
                groups.append({'id':group.id,'label':group.label,'models':members})
            if active:active.status='superseded'
            row=WorkbenchRun(org_id=user.org_id,env=runtime_environment(db,user.org_id),author_id=user.id,kind=KIND,status='active',duration_ms=0,result={'key':digest(idempotency_key),'fingerprint':fingerprint,'version':version+1,'groups':groups,'note':body.note})
            db.add(row);db.flush();audit(db,user.org_id,user.id,'inference.cost_groups_changed',detail={'policy_id':row.id,'version':version+1,'groups':len(groups),'routes':sum(len(g['models']) for g in groups)})
            return {**snapshot(row),'boundary':BOUNDARY}
