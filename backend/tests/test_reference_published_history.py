"""Own historical metadata is distinct from source access and new publication authority."""
from sqlalchemy import select,func
from conftest import auth
from test_reference_handoff import reference,publish,send,withdrawal,grant,BASE,EVENT
from nexus.db import WorkbenchRun


def test_published_history_is_author_workspace_scoped_and_never_infers_a_grant(ctx,reference):
    receipt=publish(ctx,reference)
    auth(ctx)
    assert ctx['client'].get(BASE+'/published').json()['items']==[]
    _,publisher=auth(ctx,'engineer')
    history=ctx['client'].get(BASE+'/published')
    assert history.status_code==200
    item=history.json()['items'][0]
    assert item['evidence_id']==receipt['evidence_id'] and item['event_sha256']==receipt['event_sha256']
    assert item['producer_id']==publisher and item['can_withdraw']
    assert item['source']==reference['message']['source'] and item['subject_ids']==reference['message']['subject_ids']
    assert 'excerpt' not in str(history.json()) and 'content_base64' not in str(history.json())
    auth(ctx,org='other')
    assert ctx['client'].get(BASE+'/published').json()['items']==[]
    grant(ctx,'reference-publisher',version=1)
    auth(ctx,'engineer')
    revoked=ctx['client'].get(BASE+'/published').json()['items'][0]
    assert revoked['id']==item['id'] and not revoked['can_withdraw']
    assert ctx['connector'].count()==0


def test_source_deletion_and_consumer_revocation_do_not_prevent_authorized_withdrawal(ctx,reference):
    publish(ctx,reference)
    headers,_=auth(ctx)
    removed=ctx['client'].request('DELETE','/v1/documents/'+reference['document']['id'],headers=headers,
        json={'expected_version':1,'note':'Delete obsolete synthetic evidence.'})
    assert removed.status_code==200
    grant(ctx,reference['owner'],version=1)
    auth(ctx,'engineer')
    item=ctx['client'].get(BASE+'/published').json()['items'][0]
    assert item['can_withdraw'] and item['source']==reference['message']['source']
    revoked=send(ctx,withdrawal(reference))
    assert revoked.status_code==200 and revoked.json()['status']=='withdrawn'
    grant(ctx,'reference-publisher',version=1)
    replay=send(ctx,withdrawal(reference))
    assert replay.status_code==200 and replay.json()['id']==revoked.json()['id'] and replay.json()['replayed']
    history=ctx['client'].get(BASE+'/published').json()['items'][0]
    assert history['revision']==2 and history['status']=='withdrawn' and not history['can_withdraw']
    auth(ctx,'approver')
    hidden=ctx['client'].get(BASE+'/'+reference['message']['evidence_id']).json()
    assert hidden['source'] is None and not hidden['evidence_current']
    with ctx['db']() as db:
        assert db.scalar(select(func.count()).select_from(WorkbenchRun).where(WorkbenchRun.kind==EVENT))==2
    assert ctx['connector'].count()==0
