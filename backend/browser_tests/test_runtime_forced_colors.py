"""Bounded Chromium emulation,not Windows theme,screen-reader or WCAG acceptance."""
import json,os
import pytest
from playwright.sync_api import sync_playwright,expect
from test_governed_purchase import workspace,capture_evidence
from test_runtime_focus_contrast import keyboard_sign_in,tab_to

def focus_sample(target):
 sample=target.evaluate("""el=>{const s=getComputedStyle(el),r=el.getBoundingClientRect();return {focused:el===document.activeElement,focus_visible:el.matches(':focus-visible'),outline_style:s.outlineStyle,outline_width:parseFloat(s.outlineWidth),outline_offset:parseFloat(s.outlineOffset),outline_color:s.outlineColor,forced_color_adjust:s.forcedColorAdjust,box_shadow:s.boxShadow,rect:{x:r.x,y:r.y,width:r.width,height:r.height},viewport:{width:innerWidth,height:innerHeight}}}""")
 assert sample['focused'] and sample['focus_visible'] and sample['outline_style']=='solid' and sample['outline_width']>=2 and sample['outline_offset']>=0
 rect=sample['rect'];assert rect['width']>0 and rect['height']>0 and rect['x']>=0 and rect['y']>=0 and rect['x']+rect['width']<=sample['viewport']['width'] and rect['y']+rect['height']<=sample['viewport']['height']
 return sample

@pytest.mark.parametrize('theme',['light','dark'])
@pytest.mark.parametrize('width',[320,1440])
def test_runtime_forced_colors_opaque_surface_and_keyboard(workspace,theme,width,record_testsuite_property):
 origin,password,ledger,stop_worker,_=workspace;stop_worker()
 with sync_playwright() as p:
  browser=p.chromium.launch(executable_path=os.environ.get('NEXUS_TEST_CHROMIUM') or None);page=browser.new_page(viewport={'width':width,'height':1000});page.emulate_media(forced_colors='active',reduced_motion='reduce');page.add_init_script("localStorage.setItem('nexus.appearance','"+theme+"')");errors=[];admissions=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda q:admissions.append(q.url) if q.method=='POST' and any(q.url==origin+path for path in ['/v1/agent-runs','/v1/console/actions']) else None)
  keyboard_sign_in(page,origin,password)
  menu=page.get_by_role('button',name='Open navigation',exact=True)
  if menu.is_visible():tab_to(page,menu);page.keyboard.press('Enter')
  tab_to(page,page.get_by_role('link',name='Agent execution',exact=True));page.keyboard.press('Enter');opener=page.get_by_role('button',name='Start durable run',exact=True);tab_to(page,opener);page.keyboard.press('Enter');dialog=page.get_by_role('dialog',name='Start a persisted agent run',exact=True);expect(dialog).to_be_visible()
  surface=dialog.evaluate(r"""el=>{const s=getComputedStyle(el),v=s.backgroundColor.match(/[\d.]+/g).map(Number);return {background_color:s.backgroundColor,background_image:s.backgroundImage,background_alpha:v.length===4?v[3]:1}}""")
  media=page.evaluate("""()=>({forced_colors:matchMedia('(forced-colors: active)').matches,reduced_motion:matchMedia('(prefers-reduced-motion: reduce)').matches,appearance:document.documentElement.dataset.appearance})""");assert media==dict(forced_colors=True,reduced_motion=True,appearance=theme)
  samples={}
  for name,target in [('close',dialog.get_by_role('button',name='Close runtime dialog',exact=True)),('cancel',dialog.get_by_role('button',name='Cancel',exact=True))]:
   tab_to(page,target);expect(target).to_be_focused();samples[name]=focus_sample(target);capture_evidence(page,f'forced-motion-{width}-{theme}-{name}.png')
  motion=page.evaluate("""()=>{const nodes=Array.from(document.querySelectorAll('*'));const failures=nodes.flatMap(el=>{const s=getComputedStyle(el);return s.transitionDuration.split(',').every(x=>parseFloat(x)===0)&&s.animationName==='none'&&s.scrollBehavior==='auto'?[]:[{tag:el.tagName,class_name:typeof el.className==='string'?el.className:'svg',transition_duration:s.transitionDuration,animation_name:s.animationName,scroll_behavior:s.scrollBehavior}]});return {elements:nodes.length,failures}}""");assert motion['elements']>0 and motion['failures']==[]
  semantics=dialog.aria_snapshot();assert 'Start a persisted agent run' in semantics and 'Close runtime dialog' in semantics
  page.keyboard.press('Escape');expect(dialog).not_to_be_visible();expect(opener).to_be_focused();assert not admissions and ledger.count()==0 and not errors
  record=dict(surface=surface,theme=theme,viewport=dict(width=width,height=1000),browser=browser.version,media=media,focus=samples,motion=motion,dialog_accessibility_snapshot=semantics,escape_restores_focus=True,run_or_action_admissions=0,receiver_effects=0,page_errors=errors,scope='One keyboard-only production-built sign-in/navigation/dialog schedule per theme/width with Chromium forced-colors active and reduced-motion reduce emulation. Computed focus outline and control rectangle only;not pixel/text/gradient contrast,outline clipping/occlusion or full zoom/reflow. Motion observes DOM element computed styles in this dialog state,not pseudo-elements,video,canvas,JS animation or all routes. Accessible-role/snapshot observations are not spoken screen-reader feedback,native Windows high-contrast settings or independent human/WCAG acceptance.')
  record_testsuite_property(f'forced_motion.{width}.{theme}',json.dumps(record,sort_keys=True));browser.close();assert surface['background_alpha']==1,'Forced-colours dialog requires an opaque surface; underlying page must not bleed through'
