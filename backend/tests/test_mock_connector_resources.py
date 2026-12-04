"""Connections must close deterministically, including ambiguous synthetic effects."""
import sqlite3
import pytest
from nexus.mock_connector import MockBusiness,UncertainOutcome

@pytest.mark.parametrize('simulation',['normal','timeout_after_commit','fail_before_commit'])
def test_synthetic_connector_releases_all_owned_database_connections(tmp_path,monkeypatch,simulation):
    opened=[]
    class Tracked(sqlite3.Connection):
        closed=False
        def close(self):
            super().close();self.closed=True
    def connect(self):
        connection=sqlite3.connect(self.path,factory=Tracked)
        opened.append(connection)
        return connection
    monkeypatch.setattr(MockBusiness,'connect',connect)
    connector=MockBusiness(tmp_path/'ledger.db')
    envelope={'action':'purchase:create','arguments':{'supplier_id':'SUP-DEMO-104','amount':'3000.00','currency':'USD','purpose':'Disposable handle lifecycle'}}
    try:connector.invoke('synthetic-resource-0001',envelope,simulation)
    except (UncertainOutcome,ValueError):pass
    assert connector.lookup('synthetic-resource-0001') is not None if simulation!='fail_before_commit' else connector.lookup('synthetic-resource-0001') is None
    assert connector.count()==(0 if simulation=='fail_before_commit' else 1)
    # Retain references so GC cannot hide a missing close on Windows or POSIX.
    assert opened and all(connection.closed for connection in opened)
