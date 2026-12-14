import json,os
import pytest
from playwright.sync_api import sync_playwright,expect
from test_governed_purchase import workspace,sign_in,capture_evidence

def luminance(rgb):
 c=[x/255 for x in rgb];v=[x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in c];return sum(a*b for a,b in zip(v,[.2126,.7152,.0722]))

@pytest.mark.parametrize('theme',['light'])
@pytest.mark.parametrize('width',[320,1440])
def test_runtime_close_contrast(workspace,theme,width,record_testsuite_property):
 origin,password,ledger,stop_worker,_=workspace;stop_worker()
 with sync_playwright() as p:
  browser=p.chromium.launch(executable_path=os.environ.get('NEXUS_TEST_CHROMIUM') or None);page=browser.new_page(viewport={'width':width,'height':1000});page.add_init_script("localStorage.setItem('nexus.appearance','"+theme+"')");admissions=[]
  page.on('request',lambda q:admissions.append(q.url) if q.method=='POST' and q.url==origin+'/v1/agent-runs' else None)
  sign_in(page,origin,'owner@nexus.local',password);menu=page.get_by_role('button',name='Open navigation',exact=True)
  if menu.is_visible():menu.click()
  page.get_by_role('link',name='Agent execution',exact=True).click();opener=page.get_by_role('button',name='Start durable run',exact=True);opener.click();dialog=page.get_by_role('dialog',name='Start a persisted agent run',exact=True);close=dialog.get_by_role('button',name='Close runtime dialog',exact=True);expect(close).to_be_enabled()
  rows=[]
  for state in ['default','hover','focus']:
   if state=='hover':close.hover()
   if state=='focus':page.mouse.move(0,0);close.focus()
   page.wait_for_timeout(250)
   colors=close.evaluate('''el=>{const parse=x=>{const v=x.match(/[\\d.]+/g).map(Number);return [v[0],v[1],v[2],v.length>3?v[3]:1]};const stack=[];for(let n=el;n;n=n.parentElement){const s=getComputedStyle(n);stack.push({tag:n.tagName,background:s.backgroundColor,image:s.backgroundImage,opacity:s.opacity,filter:s.filter,mix:s.mixBlendMode});if(parse(s.backgroundColor)[3]===1)break}let rgb=[255,255,255];for(const v of [...stack].reverse()){const c=parse(v.background);rgb=c.slice(0,3).map((x,i)=>x*c[3]+rgb[i]*(1-c[3]))}const svg=getComputedStyle(el.querySelector('svg'));return {stroke:svg.stroke,color:getComputedStyle(el).color,foreground:parse(svg.stroke),background:rgb,stack,svgOpacity:svg.opacity}}''')
   assert all(x['image']=='none' and x['opacity']=='1' and x['filter']=='none' and x['mix']=='normal' for x in colors['stack']) and colors['foreground'][3]==1 and colors['svgOpacity']=='1'
   a,b=sorted([luminance(colors['foreground'][:3]),luminance(colors['background'])]);rows.append({'state':state,'ratio':(b+.05)/(a+.05),'computed':colors})
  capture_evidence(page,f'runtime-close-{width}-{theme}.png');page.keyboard.press('Escape');expect(dialog).not_to_be_visible();expect(opener).to_be_focused();assert not admissions and ledger.count()==0
  record_testsuite_property(f'runtime_close.{width}.{theme}',json.dumps({'theme':theme,'width':width,'height':1000,'browser':browser.version,'observations':rows,'no_run_admissions':True,'business_calls':0,'escape_returns_focus':True,'scope':'Computed authored SVG stroke versus composited ancestor background, opaque/no-image/no-filter assumptions checked. Programmatic initial focus and mouse hover helpers; not full keyboard/focus/contrast, native picker, screen-reader or independent accessibility acceptance.'},sort_keys=True));browser.close()
  assert all(x['ratio']>=3 for x in rows),[(x['state'],x['ratio']) for x in rows]
