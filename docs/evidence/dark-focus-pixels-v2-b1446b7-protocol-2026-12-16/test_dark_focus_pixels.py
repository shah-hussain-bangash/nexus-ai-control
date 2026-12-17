"""Selected fully opaque outline pixels on a rendered gradient; not a WCAG conformance audit."""
from pathlib import Path
import hashlib,io,json,math,os,re
from PIL import Image,__version__ as pillow_version
import pytest
from playwright.sync_api import sync_playwright,expect
from test_governed_purchase import workspace
from test_runtime_focus_contrast import tab_to,keyboard_sign_in,luminance

def snapshot(target):
 return target.evaluate('''el=>{let n=el.parentElement;const stack=[];for(;n;n=n.parentElement){const s=getComputedStyle(n);stack.push({tag:n.tagName,className:n.className,background:s.backgroundColor,image:s.backgroundImage,opacity:s.opacity,filter:s.filter,mix:s.mixBlendMode});if(n.classList.contains('ops-dialog'))break}const s=getComputedStyle(el),r=el.getBoundingClientRect();return {focused:el===document.activeElement,focusVisible:el.matches(':focus-visible'),color:s.outlineColor,style:s.outlineStyle,width:parseFloat(s.outlineWidth),offset:parseFloat(s.outlineOffset),shadow:s.boxShadow,opacity:s.opacity,rect:{left:r.left,right:r.right,top:r.top,bottom:r.bottom},stack,dpr:devicePixelRatio,viewport:[innerWidth,innerHeight]}}''')

def ratio(a,b):
 lo,hi=sorted([luminance(a),luminance(b)]);return (hi+.05)/(lo+.05)

def measure_pair(page,target,name,width):
 before=snapshot(target);assert before['focused'] and before['focusVisible'] and before['style']=='solid' and before['width']>=3 and before['offset']>=0 and before['dpr']==1 and before['opacity']=='1'
 assert all(x['opacity']=='1' and x['filter']=='none' and x['mix']=='normal' for x in before['stack']) and any(x['image'].startswith('linear-gradient(') for x in before['stack'])
 numbers=[float(x) for x in re.findall(r'[\d.]+',before['color'])];assert len(numbers) in [3,4] and (len(numbers)==3 or numbers[3]==1);rgb=tuple(int(x) for x in numbers[:3]);assert all(x==int(x) for x in numbers[:3])
 captures=Path(os.environ['NEXUS_BROWSER_EVIDENCE_DIR']);stem=f'dark-focus-{width}-{name}';focused=page.screenshot(path=str(captures/(stem+'-focused.png')),animations='disabled');reference=None
 tag=page.add_style_tag(content='.ops-dialog :focus-visible { outline-color: transparent !important; box-shadow: none !important; }')
 try:
  hidden=snapshot(target);assert hidden['focused'] and hidden['focusVisible'] and hidden['rect']==before['rect'] and hidden['viewport']==before['viewport']
  reference=page.screenshot(path=str(captures/(stem+'-reference-cue-hidden.png')),animations='disabled')
 finally:tag.evaluate('el=>el.remove()')
 after=snapshot(target);assert after==before
 actual=Image.open(io.BytesIO(focused)).convert('RGBA');baseline=Image.open(io.BytesIO(reference)).convert('RGBA');assert actual.size==baseline.size==tuple(before['viewport'])
 r=before['rect'];off=before['offset'];stroke=before['width'];mx=(r['left']+r['right'])/2;my=(r['top']+r['bottom'])/2
 points=[('left',(r['left']-off-stroke/2,my),(r['left']-off-stroke-2,my)),('right',(r['right']+off+stroke/2,my),(r['right']+off+stroke+2,my)),('top',(mx,r['top']-off-stroke/2),(mx,r['top']-off-stroke-2)),('bottom',(mx,r['bottom']+off+stroke/2),(mx,r['bottom']+off+stroke+2))]
 samples=[]
 for side,cue,adjacent in points:
  cue=tuple(math.floor(x) for x in cue);adjacent=tuple(math.floor(x) for x in adjacent)
  assert all(0<=x<actual.width and 0<=y<actual.height for x,y in [cue,adjacent])
  fg=actual.getpixel(cue);bg=actual.getpixel(adjacent);ref=baseline.getpixel(cue);assert fg[3]==bg[3]==ref[3]==255 and fg[:3]!=ref[:3],(side,fg,ref)
  samples.append(dict(side=side,cue_xy=cue,adjacent_xy=adjacent,cue_css_rgb=rgb,cue_pixel_rgba=fg,original_adjacent_rgba=bg,reference_under_cue_rgba=ref,rendered_adjacent_ratio=ratio(fg[:3],bg[:3]),css_adjacent_ratio=ratio(rgb,bg[:3]),css_reference_ratio=ratio(rgb,ref[:3])))
 return dict(control=name,computed=before,samples=samples,focused_png_sha256=hashlib.sha256(focused).hexdigest(),reference_png_sha256=hashlib.sha256(reference).hexdigest(),scope='Four cardinal midpoints only;nominal midpoint rendered cue colours and computed opaque sRGB outline colours are recorded separately;cue pixel must differ from paired reference. Original adjacent pixels and controlled cue-hidden reference beneath stroke are separate comparisons. Reference hides outline colour/shadow only;same focus,geometry,viewport restored. No full perimeter,AA/corners,all-controls/text,clipping/occlusion,forced-colours,spoken screen reader or WCAG conformance claim.')

@pytest.mark.parametrize('width',[320,1440])
def test_selected_dark_runtime_focus_pixels(workspace,width,record_testsuite_property):
 origin,password,ledger,stop_worker,_=workspace;stop_worker()
 with sync_playwright() as p:
  browser=p.chromium.launch(executable_path=os.environ.get('NEXUS_TEST_CHROMIUM') or None);page=browser.new_page(viewport=dict(width=width,height=1000),device_scale_factor=1);page.add_init_script("localStorage.setItem('nexus.appearance','dark')");admissions=[];errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda q:admissions.append(q.url) if q.method=='POST' and q.url==origin+'/v1/agent-runs' else None)
  keyboard_sign_in(page,origin,password);menu=page.get_by_role('button',name='Open navigation',exact=True)
  if menu.is_visible():tab_to(page,menu);page.keyboard.press('Enter')
  tab_to(page,page.get_by_role('link',name='Agent execution',exact=True));page.keyboard.press('Enter');opener=page.get_by_role('button',name='Start durable run',exact=True);tab_to(page,opener);page.keyboard.press('Enter');dialog=page.get_by_role('dialog',name='Start a persisted agent run',exact=True);observations=[]
  for name,target in [('close',dialog.get_by_role('button',name='Close runtime dialog',exact=True)),('cancel',dialog.get_by_role('button',name='Cancel',exact=True))]:
   tab_to(page,target);expect(target).to_be_focused();observations.append(measure_pair(page,target,name,width))
  page.keyboard.press('Escape');expect(dialog).not_to_be_visible();expect(opener).to_be_focused();assert not admissions and ledger.count()==0 and not errors
  record_testsuite_property('dark_focus_pixels.'+str(width),json.dumps(dict(width=width,theme='dark',browser=browser.version,pillow=pillow_version,observations=observations,no_run_admissions=True,business_calls=0,escape_returns_focus=True,reference_style_removed=True),sort_keys=True));browser.close()
 assert all(s['rendered_adjacent_ratio']>=3 and s['css_adjacent_ratio']>=3 and s['css_reference_ratio']>=3 for x in observations for s in x['samples'])
