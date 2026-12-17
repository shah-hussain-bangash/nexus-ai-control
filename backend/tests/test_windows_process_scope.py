import pytest
from windows_process_scope import scoped_descendants


def test_only_descendants_created_after_the_current_parent_are_owned():
    parents = {10: 1, 20: 10, 30: 20, 40: 1}
    times = {10: 100, 20: 110, 30: 120, 40: 130}
    assert scoped_descendants(10, parents, times.get) == {10: 100, 20: 110, 30: 120}


def test_recycled_parent_pid_cannot_adopt_an_older_process_or_its_children():
    parents = {10: 1, 20: 10, 30: 20, 40: 10}
    times = {10: 100, 20: 50, 30: 150, 40: 110}
    assert scoped_descendants(10, parents, times.get) == {10: 100, 40: 110}


def test_recycled_intermediate_pid_cannot_adopt_a_stale_grandchild():
    parents = {20: 10, 30: 20, 40: 20}
    times = {10: 100, 20: 120, 30: 110, 40: 130}
    assert scoped_descendants(10, parents, times.get) == {10: 100, 20: 120, 40: 130}


def test_unavailable_candidate_identity_is_not_adopted_or_traversed():
    assert scoped_descendants(10, {20: 10, 30: 20}, {10: 100, 30: 120}.get) == {10: 100}


def test_unverifiable_root_fails_closed():
    with pytest.raises(RuntimeError, match='launcher creation time'):
        scoped_descendants(10, {20: 10}, {}.get)


def test_equal_resolution_timestamps_and_unordered_snapshot_are_supported():
    assert scoped_descendants(10, {30: 20, 20: 10}, {10: 100, 20: 100, 30: 100}.get) == {10: 100, 20: 100, 30: 100}


def test_pid_recycled_before_cleanup_handle_open_is_not_adopted(monkeypatch):
    import test_windows_local_shutdown as native
    class Kernel:
        closed = []
        def OpenProcess(self, rights, inherit, pid):
            assert rights == 0x1001 and inherit is False
            return pid * 10
        def CloseHandle(self, handle): self.closed.append(handle)
    k = Kernel()
    monkeypatch.setattr(native, 'creation_time', lambda kernel, handle: {100: 1000, 200: 9999}[handle])
    # PID20 belonged to the snapshot but now identifies a different process.
    assert native.hold_owned(k, {10: 1000, 20: 2000}) == [100]
    assert k.closed == [200]


def test_identity_query_error_closes_every_opened_handle(monkeypatch):
    import test_windows_local_shutdown as native
    class Kernel:
        closed = []
        def OpenProcess(self, rights, inherit, pid): return pid * 10
        def CloseHandle(self, handle): self.closed.append(handle)
    k = Kernel()
    def read(kernel, handle):
        if handle == 200: raise RuntimeError('Synthetic identity-query interruption')
        return 1000
    monkeypatch.setattr(native, 'creation_time', read)
    with pytest.raises(RuntimeError, match='identity-query interruption'):
        native.hold_owned(k, {10: 1000, 20: 2000})
    assert k.closed == [200, 100]
