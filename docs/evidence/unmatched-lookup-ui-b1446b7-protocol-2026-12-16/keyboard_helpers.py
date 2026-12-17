"""Retained keyboard helpers; no direct focus/mouse/form interaction."""
import re
from playwright.sync_api import expect

def sign_in(page,origin,email,password):
    page.goto(origin)
    type_keyboard(page,page.locator('input[name="email"]'),email)
    type_keyboard(page,page.locator('input[name="password"]'),password)
    tab_to(page,page.get_by_role('button',name='Sign in to workspace',exact=True));page.keyboard.press('Enter')
    expect(page.get_by_role('link',name='AI command center',exact=True)).to_be_visible()

def navigate(page,name):
    menu=page.get_by_role('button',name='Open navigation',exact=True)
    if menu.is_visible():tab_to(page,menu);page.keyboard.press('Enter')
    link=page.get_by_role('link',name=name,exact=isinstance(name,str));tab_to(page,link);page.keyboard.press('Enter')
    expect(page.locator('#workspace-content')).to_be_focused()
    if page.viewport_size['width']<700:expect(page.locator('.sidebar')).not_to_be_in_viewport()

def tab_to(page,target,limit=70):
    for i in range(limit):
        if target.evaluate('(el)=>el===document.activeElement'):return i
        page.keyboard.press('Tab')
    raise AssertionError('Keyboard did not reach the target within the bounded traversal')

def type_keyboard(page,target,text):
    tab_to(page,target)
    page.keyboard.press('Control+A');page.keyboard.insert_text(text)

def native_choice(page,target,label):
    expect(target.get_by_role("option",name=label,exact=True)).to_have_count(1)
    tab_to(page,target)
    trace=[]
    page.keyboard.press('Home')
    for _ in range(target.locator('option').count()+2):
        current=target.locator('option:checked').inner_text();trace.append(current)
        if current==label:break
        page.keyboard.press('ArrowDown')
    else:raise AssertionError(f'Native keyboard selection never reached {label}: {trace}')
    page.keyboard.press('Tab')
    expect(target.locator('option:checked')).to_have_text(label)
    return {'target':label,'observed_choices':trace,'confirmed_after_tab':True}
