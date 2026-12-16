"""Light-theme keyboard-created runtime dialog focus outlines against plain opaque adjacent surfaces."""
import json,os
import pytest
from playwright.sync_api import sync_playwright,expect
from test_governed_purchase import workspace,capture_evidence

def tab_to(page,target,limit=90):
 for _ in range(limit):
  if target.evaluate('(el)=>el===document.activeElement'):return
  page.keyboard.press('Tab')
 raise AssertionError('Keyboard target not reached in bounded traversal')

def keyboard_sign_in(page,origin,password):
 page.goto(origin)
 for target,value in [(page.locator('input[name="email"]'),'owner@nexus.local'),(page.locator('input[name="password"]'),password)]:
  tab_to(page,target);page.keyboard.press('Control+A');page.keyboard.insert_text(value)
 tab_to(page,page.get_by_role('button',name='Sign in to workspace',exact=True));page.keyboard.press('Enter');expect(page.get_by_role('link',name='AI command center',exact=True)).to_be_visible()

def luminance(rgb):
 values=[x/255 for x in rgb];linear=[x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in values];return sum(x*w for x,w in zip(linear,[.2126,.7152,.0722]))

def focus_observation(target,name):
 sample=target.evaluate(r'''el=>{const parse=x=>{if(!/^rgba?\(/.test(x))throw Error('Only computed sRGB rgba supported');const v=x.match(/[\d.]+/g).map(Number);return [v[0],v[1],v[2],v.length>3?v[3]:1]};let node=el.parentElement;const stack=[];for(;node;node=node.parentElement){const s=getComputedStyle(node);stack.push({tag:node.tagName,background:s.backgroundColor,image:s.backgroundImage,opacity:s.opacity,filter:s.filter,mix:s.mixBlendMode});if(parse(s.backgroundColor)[3]===1)break}let background=[255,255,255];for(const item of [...stack].reverse()){const c=parse(item.background);background=c.slice(0,3).map((x,i)=>x*c[3]+background[i]*(1-c[3]))}const s=getComputedStyle(el);return {focused:el===document.activeElement,focusVisible:el.matches(':focus-visible'),outlineColor:s.outlineColor,outline:parse(s.outlineColor),outlineStyle:s.outlineStyle,outlineWidth:parseFloat(s.outlineWidth),outlineOffset:parseFloat(s.outlineOffset),boxShadow:s.boxShadow,background,stack}}''')
 assert sample['focused'] and sample['focusVisible'] and sample['outlineStyle']=='solid' and sample['outlineWidth']>=1 and sample['outlineOffset']>=0 and sample['outline'][3]==1
 assert sample['stack'] and all(x['image']=='none' and x['opacity']=='1' and x['filter']=='none' and x['mix']=='normal' for x in sample['stack'])
 lo,hi=sorted([luminance(sample['outline'][:3]),luminance(sample['background'])]);return dict(control=name,contrast_ratio=(hi+.05)/(lo+.05),computed=sample)

@pytest.mark.parametrize('theme',['light'])
@pytest.mark.parametrize('width',[320,1440])
def test_runtime_dialog_keyboard_focus_outline_contrast(workspace,theme,width,record_testsuite_property):
 origin,password,ledger,stop_worker,_=workspace;stop_worker()
 with sync_playwright() as p:
  browser=p.chromium.launch(executable_path=os.environ.get('NEXUS_TEST_CHROMIUM') or None);page=browser.new_page(viewport={'width':width,'height':1000});page.add_init_script("localStorage.setItem('nexus.appearance','"+theme+"')");admissions=[];errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda q:admissions.append(q.url) if q.method=='POST' and q.url==origin+'/v1/agent-runs' else None)
  keyboard_sign_in(page,origin,password);menu=page.get_by_role('button',name='Open navigation',exact=True)
  if menu.is_visible():tab_to(page,menu);page.keyboard.press('Enter')
  tab_to(page,page.get_by_role('link',name='Agent execution',exact=True));page.keyboard.press('Enter');opener=page.get_by_role('button',name='Start durable run',exact=True);tab_to(page,opener);page.keyboard.press('Enter');dialog=page.get_by_role('dialog',name='Start a persisted agent run',exact=True);close=dialog.get_by_role('button',name='Close runtime dialog',exact=True);cancel=dialog.get_by_role('button',name='Cancel',exact=True)
  observations=[]
  for name,target in [('close',close),('cancel',cancel)]:
   tab_to(page,target);expect(target).to_be_focused();observations.append(focus_observation(target,name));capture_evidence(page,f'runtime-focus-{width}-{theme}-{name}.png')
  page.keyboard.press('Escape');expect(dialog).not_to_be_visible();expect(opener).to_be_focused();assert not admissions and ledger.count()==0 and not errors
  record_testsuite_property(f'runtime_focus.{width}.{theme}',json.dumps(dict(theme=theme,width=width,browser=browser.version,observations=observations,no_run_admissions=True,business_calls=0,escape_returns_focus=True,scope='Keyboard-only sign-in/navigation/dialog opening/control traversal;app-managed focus included. Computed opaque authored outline versus adjacent plain ancestor surface,with no background images/translucent ancestor opacity/filter/blend supported. Does not assess every focus cue,clipping/occlusion,forced colours,text/gradient contrast,screen reader,full WCAG or human accessibility acceptance.'),sort_keys=True));browser.close()
 assert all(x['contrast_ratio']>=3 for x in observations),[(x['control'],x['contrast_ratio']) for x in observations]
