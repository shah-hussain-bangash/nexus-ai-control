import pytest
from playwright.sync_api import Locator,Page,Mouse,Touchscreen
@pytest.fixture(autouse=True)
def forbid_non_keyboard_helpers(monkeypatch):
    def prohibited(*args,**kwargs):raise AssertionError('Disallowed mouse/direct-focus/form helper in keyboard campaign')
    for cls,names in [(Locator,['focus','click','dblclick','fill','select_option','scroll_into_view_if_needed','dispatch_event','press','type','press_sequentially','tap','hover']), (Page,['focus','click','dblclick','fill','select_option','dispatch_event','press','type','hover']), (Mouse,['click','dblclick','move','wheel','down','up']), (Touchscreen,['tap'])]:
        for name in names:
            if hasattr(cls,name):monkeypatch.setattr(cls,name,prohibited)
