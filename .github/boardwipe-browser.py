"""Exercise the checkout on loopback only, in a fresh CI browser profile."""
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from urllib.request import Request,urlopen
from urllib.error import HTTPError
from threading import Thread
from tempfile import TemporaryDirectory
import json, time, subprocess, os, shutil, sys
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*args): pass
server=ThreadingHTTPServer(("127.0.0.1",0),Quiet)
Thread(target=server.serve_forever,daemon=True).start()
site=f"http://127.0.0.1:{server.server_port}/"
def request(path, data=None):
    req=Request("http://127.0.0.1:9515"+path, data=json.dumps(data).encode() if data is not None else None,headers={"Content-Type":"application/json"})
    try:
        with urlopen(req,timeout=45) as response:return json.load(response)["value"]
    except HTTPError as e:raise RuntimeError(json.load(e)["value"]["message"][:340])
def call(p,d):return request(prefix+p,d)
def js(script,*args):return call("/execute/sync",{"script":script,"args":args})
def until(script):
    for _ in range(150):
        if js("return !!("+script+")"):return
        time.sleep(.08)
    raise AssertionError(script)
def elem(selector):return call("/element",{"using":"css selector","value":selector})["element-6066-11e4-a52e-4f735466cecf"]
def click(s):call("/element/"+elem(s)+"/click",{})
def typeIn(s,text):call("/element/"+elem(s)+"/value",{"text":text})
def size(w,h):
    call("/goog/cdp/execute",{"cmd":"Emulation.setDeviceMetricsOverride","params":{"mobile":w<750,"width":w,"height":h,"deviceScaleFactor":1}})
    call("/goog/cdp/execute",{"cmd":"Emulation.setTouchEmulationEnabled","params":{"enabled":w<750}})
def show(route):
    call("/url",{"url":site+"#"+route})
    until("!document.body.classList.contains('opening-game') && !document.querySelector('#pack-status').open && document.querySelectorAll('#tiles .tile').length===9")
    time.sleep(.12)
def measure(label):
    result=js("""
    const shown=x=>x.getClientRects().length>0, r=x=>x.getBoundingClientRect();
    const active=document.querySelector('dialog[open]')||document.body, q=s=>Array.from(active.querySelectorAll(s)).filter(shown);
    const cut=q('.tile-name,.tile-credit,.move-name,button,form,.category-title,.dialog-head,.game-list,.feedback,.guess-card').filter(x=>x.scrollWidth>x.clientWidth+2&&x.clientWidth>0||x.scrollHeight>x.clientHeight+3&&getComputedStyle(x).overflowY==='hidden').map(x=>x.id||x.className);
    const b=document.querySelector('#tiles'),f=document.querySelector('#guess-form button'),info=q('.clue-info');
    return {width:innerWidth,page:document.documentElement.scrollWidth,modal:active!==document.body?[active.clientWidth,active.scrollWidth]:null,
      gridEnd:Math.round(r(b).bottom),submitEnd:Math.round(r(f).bottom),info:info[0]?r(info[0]).width:0,cut:[...new Set(cut)].slice(0,6),scroll:Math.round(scrollY)};
    """)
    print("SCREEN",label,json.dumps(result,separators=(',',':')),flush=True)
    assert result["page"]<=result["width"]+1
    assert not result["cut"],result["cut"]
    return result if not result["modal"] else check_modal(result)
def check_modal(result):
    if result["modal"]:assert result["modal"][1]<=result["modal"][0]+2
def shot(name,reset=True):
    import base64
    from pathlib import Path
    if reset:js("scrollTo(0,0)")
    time.sleep(.3)
    folder=Path('snapshots')
    folder.mkdir(exist_ok=True)
    (folder/(name+'.png')).write_bytes(base64.b64decode(call('/screenshot',None)))
def first_steps():
    size(1366,768)
    show("")
    until("!document.getElementById('practice-offer').hidden")
    shot("daily")
    size(390,844)
    shot("daily-phone")
    size(320,568)
    shot("daily-small")
    assert measure("new-phone")["submitEnd"]<=568
    size(320,568)
    show("")
    assert js("return !document.querySelector('#practice-offer').hidden && !document.querySelector('dialog[open]')")
    measure("welcome")
    original=js("return document.querySelector('#tiles').innerText")
    click("#practice-open")
    until("document.querySelectorAll('#practice-grid .tile').length===9")
    for w,h in [(320,568),(360,640),(390,844),(768,1024),(1024,640),(1366,768)]:
        size(w,h)
        time.sleep(.14)
        measure("lesson-"+str(w))
        assert js("""let el=document.querySelector('#panel');
           return el.scrollWidth<=el.clientWidth+1&&el.scrollHeight<=el.clientHeight+2"""),str(w)
    size(360,640)
    click("#practice-pencil")
    assert js("return document.querySelectorAll('#practice-grid .combo-pop').length") == 3
    assert js("return getComputedStyle(document.querySelector('#practice-grid .combo-pop')).animationName")=="combo-clear"
    typeIn("#practice-guess","Ruler\ue007")
    call("/goog/cdp/execute",{"cmd":"Emulation.setEmulatedMedia","params":{"features":[{"name":"prefers-reduced-motion","value":"reduce"}]}})
    click("#practice-scissors")
    until("!document.getElementById('practice-done').hidden")
    assert js("return getComputedStyle(document.querySelector('#practice-grid .combo-pop')).animationName")=="none"
    measure("lesson-done")
    shot("lesson")
    click("#practice-done")
    assert js("return document.querySelector('#tiles').innerText") == original
    assert js("return document.querySelector('#log-count').textContent")=="0"
    call("/goog/cdp/execute",{"cmd":"Emulation.setEmulatedMedia","params":{"features":[]}})
    call("/refresh",{})
    until("document.querySelectorAll('#tiles .tile').length===9")
    assert js("return document.getElementById('practice-offer').hidden")
    assert js("return document.getElementById('score-card').hidden")
    click("#help-button");click("#help-practice")
    until("document.querySelectorAll('#practice-grid .tile').length===9")
    click("#close-panel")
    show("practice")
    until("document.querySelector('#panel').open && location.hash===''")
    click("#close-panel")
    click("#unlimited-mode")
    until("location.hash.startsWith('#u=v12-mix-') && !document.querySelector('#pack-status').open")
    assert js("""const n=BoardwipeEngine.parseRoundCode(location.hash.slice(3)).seed,cat=BoardwipeEngine.mixedCategory(n);
       return BWStarterBoards[cat].includes(BWBoardSets.index(cat,n))""")
    print("PASS optional welcome, lesson, keyboard input, reduced motion, reload and Unlimited starter",flush=True)
def tap(selector):
    # W3C touch events are sent directly to the isolated Linux browser.
    x,y=js("const r=document.querySelector(arguments[0]).getBoundingClientRect(); return [Math.round(r.x+r.width/2),Math.round(r.y+r.height/2)]",selector)
    call("/actions",{"actions":[{"type":"pointer","id":"finger","parameters":{"pointerType":"touch"},"actions":[
        {"type":"pointerMove","origin":"viewport","duration":0,"x":x,"y":y},
        {"type":"pointerDown","button":0},{"type":"pause","duration":70},{"type":"pointerUp","button":0}]}]})
    time.sleep(.14)

def mobile_checks():
    failures=[]
    def check(label,all_tiles=True):
        time.sleep(.26)
        shot(label,False)
        measure(label)
        result=js("""
          const q=s=>document.querySelector(s), r=x=>x.getBoundingClientRect();
          const a=visualViewport.offsetTop,b=a+visualViewport.height,tiles=[...document.querySelectorAll("#tiles .tile")];
          const visible=e=>r(e).height&&r(e).top>=a-1&&r(e).bottom<=b+1;
          const controls=[...document.querySelectorAll("#guess,#guess-form button,#undo-correction,#confirm-finish,.guess-choice,#feedback")].filter(el=>r(el).height>0);
          const bad=tiles.filter(t=>{
            const name=r(t.querySelector(".tile-name")),box=r(t),icon=t.querySelector(".clue-info span");
            return name.left<box.left-1||name.right>box.right+1||name.top<box.top||name.bottom>box.bottom+1||
              icon&&r(icon).bottom>name.top+1&&r(icon).right>name.left+1;
          });
          return {keyboard:q("#normal-game").classList.contains("typing"),focus:document.activeElement.id,
            top:r(q("#tiles")).top, bottom:r(q("#tiles")).bottom, available:[a,b],
            clues:tiles.filter(visible).length,overlaps:bad.map(t=>t.innerText),
            controls:controls.filter(x=>!visible(x)).map(x=>x.id||x.className),
            hit:[r(q("#guess")).height,r(q("#guess-form button")).height],font:getComputedStyle(q("#guess")).fontSize};
        """)
        print("KEYBOARD",label,json.dumps(result),flush=True)
        if (all_tiles and result["clues"]!=9) or result["controls"] or result["overlaps"] or not result["keyboard"] or result["focus"]!="guess" or min(result["hit"])<44 or float(result["font"][:-2])<16:
            failures.append(label)
    size(390,844)
    show("u=v12-states-8p")
    js("scrollTo(0,0); window.lostFocus=0; document.getElementById('guess').addEventListener('blur',()=>lostFocus++)")
    typeIn("#guess","Califronia")
    for w,h in [(390,458),(360,370),(320,300),(667,230),(390,458)]:
        size(w,h)
        check("keys-"+str(w))
    tap("#guess-form button")
    until("!document.getElementById('undo-correction').hidden")
    check("keys-undo")
    size(320,323)
    check("keys-small-undo")
    size(390,458)
    time.sleep(.18)
    assert js("return lostFocus===0 && document.querySelector('#log-count').textContent==='1'")
    tap("#undo-correction")
    check("keys-edit")
    assert js("return lostFocus===0 && document.querySelector('#guess').value==='Califronia' && document.querySelector('#log-count').textContent==='0'")
    tap("#hide-keyboard")
    size(390,844)
    until("!document.querySelector('#normal-game').classList.contains('typing')")
    assert js("return document.activeElement.id!=='guess' && document.querySelector('#guess').value==='Califronia'")
    shot("after-keyboard",False)
    # A resizes-visual keyboard keeps the page height and can pan the viewport.
    show("u=v12-movies-9y")
    js("""scrollTo(0,0);document.getElementById('guess').focus();
        Object.defineProperties(visualViewport,{height:{value:400,configurable:true},offsetTop:{value:35,configurable:true}});
        visualViewport.dispatchEvent(new Event('resize'));""")
    check("visual-viewport")
    typeIn("#guess","zzzzzzzqwqwq"+chr(0xe007))
    until("document.querySelector('#feedback.error')")
    check("visual-error")
    js("""Object.defineProperty(visualViewport,'offsetTop',{value:360,configurable:true});
        visualViewport.dispatchEvent(new Event('resize'))""")
    check("visual-panned")
    js("""delete visualViewport.height; delete visualViewport.offsetTop; visualViewport.dispatchEvent(new Event('resize'))""")
    until("!document.querySelector('#normal-game').classList.contains('typing')")
    assert js("return document.getElementById('guess').value==='zzzzzzzqwqwq'")
    show("u=v12-people-1j")
    size(375,405)
    typeIn("#guess","LBJ"+chr(0xe007))
    until("!document.querySelector('#clarify-guess').hidden")
    check("keys-choices")
    size(360,348)
    check("keys-small-choices")
    tap("#clarify-guess button")
    until("document.getElementById('log-count').textContent==='1'")
    check("keys-chosen")
    size(375,435)
    js("document.documentElement.classList.add('large-clues');BWPerformance.keepVisible()")
    check("keys-large",False)
    js("document.documentElement.classList.remove('large-clues')")
    size(320,568)
    show("u=v12-movies-6")
    time.sleep(.2)
    js("scrollTo(0,0)")
    if measure("short-movie")["submitEnd"]>568:failures.append("short movie")
    typeIn("#guess","Action")
    size(320,322)
    check("keys-compact")
    typeIn("#guess",chr(0xe00c))
    until("!document.getElementById('normal-game').classList.contains('typing')")
    assert js("return document.querySelector('#guess').value==='Action'")
    size(375,667)
    show("u=v12-states-3k")
    click("#guess")
    size(375,375)
    names=js("return BoardwipeEngine.bestSolution(BoardwipeEngine.roundForCode('v12-states-3k',BWThemes))")
    for i,name in enumerate(names):
        if i==len(names)-1:
            typeIn("#guess",name[:-2]+name[-1]+name[-2]+chr(0xe007))
            until("!document.getElementById('confirm-finish').hidden")
            check("keys-finish-confirmation")
            assert js("return document.querySelector('#finish-card').hidden && document.querySelector('#log-count').textContent===arguments[0]",str(i))
            tap("#confirm-finish")
        else:
            typeIn("#guess",name+chr(0xe007))
            check("keys-combo"+str(i))
        until("document.querySelector('#log-count').textContent==='"+str(i+1)+"'")
    size(375,667)
    until("!document.getElementById('normal-game').classList.contains('typing') && !document.getElementById('finish-card').hidden")
    assert js("return document.activeElement.id==='win-title'")
    shot("keys-finish",False)
    for w,h in [(1024,580),(1280,620),(1366,650)]:
        size(w,h);show("u=v12-games-1j")
        js("scrollTo(0,0);document.getElementById('guess').focus()")
        time.sleep(.15)
        result=measure("laptop-"+str(w))
        assert js("return !document.getElementById('normal-game').classList.contains('typing')")
        if max(result["gridEnd"],result["submitEnd"])>h or result["scroll"]>1:failures.append("laptop "+str(w))
        if w==1024:shot("short-chromebook",False)
    assert not failures,failures
    print("PASS phone keyboards, touch submission, drafts, undo, choices, combo, win and short laptops",flush=True)

def smart_hint_checks():
    size(390,844)
    show("u=v12-games-3")
    until("document.querySelector('#log-count').textContent==='0'")
    assert js("return document.querySelector('#clue-help').hidden")
    for word in ("qzxqqqqqxxpp","zzqzxqwzqzzx"):
        typeIn("#guess",word+chr(0xe007))
    until("!document.querySelector('#clue-help').hidden")
    draft=js("return document.getElementById('guess').value")
    assert js("return document.getElementById('log-count').textContent==='0'")
    shot("hint-trigger",False)
    size(390,415)
    time.sleep(.4)
    shot("hint-keyboard",False)
    assert js("""const b=document.getElementById('clue-help').getBoundingClientRect(),input=document.getElementById('guess').getBoundingClientRect();
        return b.width>=40 && b.height>=40 && b.bottom<=visualViewport.height && b.left>input.right &&
            document.querySelector('#tiles').getBoundingClientRect().top>=0""")
    tap("#clue-help")
    size(390,844)
    until("document.getElementById('smart-hints')")
    measure('hint-offer')
    shot("hint-offer",False)
    assert js("""return document.getElementById('hint-steps').children.length===0 &&
        !localStorage.getItem('boardwipe.hints.v1.u-v12-games-3')""")
    click("#guide-next");click("#guide-prev")
    click("#reveal-hint")
    assert js("return document.querySelectorAll('.hint-step').length===1")
    first=js("return document.getElementById('hint-steps').innerText")
    shot("hint-first",False)
    click("#guide-next")
    assert js("return document.querySelectorAll('.hint-step').length===0")
    click("#guide-prev")
    assert first==js("return document.getElementById('hint-steps').innerText")
    click("#reveal-hint")
    assert js("return document.querySelectorAll('.hint-step').length===2")
    for w,h in [(320,568),(390,844),(1280,620)]:
        size(w,h)
        measure("hint-two-"+str(w))
        shot("hint-two-"+str(w),False)
    size(320,568)
    click("#reveal-hint")
    measure("hint-final")
    shot("hint-final",False)
    assert js("""return document.querySelectorAll('.hint-step').length===3 && document.querySelector('#reveal-hint').hidden &&
       document.querySelector('#guide-resume').getBoundingClientRect().bottom<=innerHeight+1""")
    click("#guide-resume")
    until("document.activeElement.id==='guess'")
    assert js("return document.getElementById('guess').value===arguments[0] && document.querySelector('#log-count').textContent==='0'",draft)
    size(390,844)
    show("u=v12-states-47")
    show("u=v12-games-3")
    click("#clue-help")
    assert js("return document.querySelectorAll('.hint-step').length===3")
    click("#guide-resume")
    js("document.getElementById('guess').value=''")
    for name in js("return BoardwipeEngine.bestSolution(BoardwipeEngine.roundForCode('v12-games-3',[BWGames,...BWThemes]))"):
        typeIn("#guess",name+chr(0xe007))
    until("!document.querySelector('#finish-card').hidden")
    assert js("""return document.querySelector('#win-summary').innerText.includes('Assisted') &&
       !document.getElementById('finish-card').classList.contains('is-perfect') &&
       document.querySelector('#perfect-progress').hidden && document.querySelector('#personal-best').hidden &&
       document.querySelector('#daily-comparison').hidden && document.querySelector('#share-label').innerText==='Board link'""")
    js("document.querySelector('#finish-card').scrollIntoView()")
    measure("hint-clear");shot("hint-clear",False)
    click("#score-card")
    until("document.querySelector('#score-preview')")
    assert js("return document.getElementById('score-preview').getAttribute('aria-label').includes('Assisted')")
    shot("hint-score",False)
    click("#close-panel")
    click("#best-possible")
    until("document.querySelector('#review-summary')?.innerText.includes('Assisted')")
    measure("hint-review");click("#close-panel")
    show("u=v12-movies-95")
    for word in ("qzxqqqqqxxpp","zzqzxqwzqzzx"):
        typeIn("#guess",word+chr(0xe007))
    click("#clue-help")
    click("#reveal-hint");click("#reveal-hint")
    shot("hint-movie",False)
    print("PASS smart hints, no guesses spent, free explanations, saved steps, assisted score and review",flush=True)

def insights_checks():
    size(390,844)
    if js("return document.getElementById('panel').open"):click("#close-panel")
    show("daily=2026-12-18")
    assert js("return !document.querySelector('#community-insights') && document.querySelector('#daily-comparison').hidden")
    solution=js("""const E=BoardwipeEngine;
        const themes=[BWAnimals,...BWThemes,BWSports,BWGames,BWMovies,BWCountries,BWInstruments,...BWVariety.themes];
        const board=E.boardFor('2026-12-18',themes), answers=E.bestSolution(board);
        const best=answers.length, minePeak=Math.max(...E.summarize(board,answers).rows.map(r=>r.gained.length));
        const record=Math.max(5,minePeak), prior=window.fetch;
        window.insightRequests=0;
        window.fetch=(url,opts)=>{
          if(!String(url).endsWith('/v1/daily'))return prior(url,opts);
          const p=JSON.parse(opts.body);
          if(p.day!==board.id || !p.proof || !p.key)throw Error("Test needs a matching Daily");
          const n=++insightRequests;
          const results={best,perfect:5,closeCount:11,tracked:20,minePeak,record,peakSum:minePeak+62,
             last:[1,2,3,1,8,2,2,3,1]};
          if(n===2)results.last[1]=8;
          const first={best,perfect:1,closeCount:1,tracked:1,minePeak,record:minePeak,peakSum:minePeak,last:[1,0,0,0,0,0,0,0,0]};
          return Promise.resolve(Response.json({day:board.id,moves:best,rank:1,tied:n>2?1:5,total:n>2?1:20,
             average:n>2?best:best+1.7,insights:n>2?first:results}));
        };
        return answers;""")
    for answer in solution:
        assert js("return !window.insightRequests && !document.querySelector('#community-insights')")
        typeIn("#guess",answer+chr(0xe007))
    until("document.querySelector('#community-insights:not([hidden])')")
    time.sleep(.95)
    assert js("return !document.querySelector('#community-insights').open && window.insightRequests===1")
    js("document.querySelector('#daily-comparison').scrollIntoView({block:'center'})")
    shot("insights-closed",False)
    click("#community-insights summary")
    until("document.querySelector('#community-insights').open")
    assert js("""return window.insightRequests===1 && document.querySelectorAll('.insight').length===4 &&
       document.querySelector('.insight-perfect strong').innerText==='25%' &&
       document.querySelector('.insight-level strong').innerText==='Moderate' &&
       document.querySelector('.insight-clue strong').innerText===document.querySelectorAll('#tiles .tile-name')[4].innerText &&
       document.querySelector('.insight-combo').textContent.includes('Others averaged 3.3')""")
    for w,h in [(390,844),(320,568),(1024,640),(1366,768)]:
        size(w,h)
        time.sleep(.2)
        js("document.querySelector('#community-insights').scrollIntoView({block:'center'})")
        measure("insights-"+str(w))
        assert js("return [...document.querySelectorAll('.daily-insights,.insight,.insight strong')].every(x=>x.scrollWidth<=x.clientWidth+1)")
        shot("insights-"+str(w),False)
    size(320,568)
    click('#daily-refresh')
    until("document.querySelector('.insight-clue').textContent.includes('tie')")
    assert js("return document.querySelector('#community-insights').open && window.insightRequests===2")
    js("document.querySelector('.insight-clue').scrollIntoView({block:'center'})")
    measure("insights-tie")
    shot("insights-tie",False)
    size(390,844)
    click('#daily-refresh')
    until("document.querySelector('.daily-note').innerText.includes('first to finish')")
    assert js("return document.querySelectorAll('.insight').length===1 && !document.querySelector('.insight-clue')")
    js("document.querySelector('#daily-comparison').scrollIntoView({block:'center'})")
    shot("insights-first",False)
    click('#unlimited-mode')
    until("document.querySelector('#daily-comparison').hidden && !document.querySelector('#community-insights')")
    print("PASS Community Insights, no spoilers, refresh, ties, small groups and narrow screens",flush=True)

def fan_checks():
    size(390,844)
    show("u=v12-states-72i")
    click("#choose-category")
    assert js("return document.querySelector('#pick-onepiece') && !!document.querySelector('#pick-pokemon')")
    measure("fan-picker")
    shot("fan-picker",False)
    click("#pick-onepiece")
    until("location.hash.startsWith('#u=v12-opcrew-') && document.querySelector('#theme-title').textContent.includes('One Piece') && !document.querySelector('#pack-status').open")
    for w,h in [(320,568),(390,844),(1366,768)]:
        size(w,h)
        time.sleep(.25)
        measure("onepiece-"+str(w));shot("onepiece-"+str(w))
        assert js("return document.querySelectorAll('#tiles .tile-name').length===9 && document.querySelectorAll('#tiles .clue-info').length===9")
    size(390,844)
    click("#tiles .clue-info")
    until("document.getElementById('panel').open")
    measure("onepiece-info")
    shot("onepiece-info",False)
    click("#close-panel")
    typeIn("#guess","Lufy"+chr(0xe007))
    until("document.querySelector('#history').textContent.includes('Monkey D. Luffy')")
    measure("onepiece-correction");shot("onepiece-correction",False)
    typeIn("#guess","Zolo"+chr(0xe007))
    until("document.querySelector('#history').textContent.includes('Roronoa Zoro')")
    show("u=v12-onepiece-1")
    until("document.querySelector('#log-count').textContent==='0'")
    typeIn("#guess","Thosand Sunny"+chr(0xe007))
    until("document.querySelector('#history').textContent.includes('Thousand Sunny')")
    typeIn("#guess","Mera Mera no Mi"+chr(0xe007))
    until("document.querySelector('#history').textContent.includes('Flame-Flame Fruit')")
    show("category=onepiece")
    until("location.hash.startsWith('#u=v12-opcrew-') && document.querySelector('#log-count').textContent==='0'")
    answer=js("return BoardwipeEngine.bestSolution(BoardwipeEngine.roundForCode(location.hash.slice(3),BWVariety.themes))")
    for a in answer:typeIn("#guess",a+chr(0xe007))
    until("!document.querySelector('#finish-card').hidden")
    js("document.querySelector('#finish-card').scrollIntoView()")
    measure("onepiece-win");shot("onepiece-win",False)
    click("#play-more")
    until("location.hash.startsWith('#u=v12-opcrew-') && document.querySelector('#log-count').textContent==='0'")
    show("category=pokemon")
    until("location.hash.startsWith('#u=v12-pokemon-') && !document.querySelector('#pack-status').open")
    assert js("""const E=BoardwipeEngine,S=BWSurvival,restricted=['onepiece','pokemon'];
      for(let i=0;i<120;i++){
        for(let slot=0;slot<5;slot++)if(restricted.includes(E.scheduledCategory(E.fairDay+i,slot)))return false;
        if(restricted.includes(E.categoryForCode(S.code(1264,i))))return false;
      }return true;""")
    print("PASS One Piece category, info, guesses, next board, Pokémon shortcut, Daily and Survival exclusions",flush=True)

def break_checks():
    # This origin is distinct from both the ordinary and PWA test profiles.
    # Simulated dates and response bodies never leave this loopback fixture.
    server=ThreadingHTTPServer(("127.0.0.1",0),Quiet)
    Thread(target=server.serve_forever,daemon=True).start()
    root=f"http://127.0.0.1:{server.server_port}/"
    def cdp(cmd,**args):return call("/goog/cdp/execute",{"cmd":cmd,"params":args})
    def visit(route):
        call("/url",{"url":root+route})
        until("!document.body.classList.contains('opening-game') && !document.querySelector('#pack-status').open && document.querySelectorAll('#tiles .tile').length===9")
    clock=cdp("Page.addScriptToEvaluateOnNewDocument",source="""
      if(location.origin===new URL("""+json.dumps(root)+""").origin){
        const Real=Date;
        const start=Real.parse("2026-12-21T15:00:00Z");
        if(localStorage.testInstalled==="yes")Object.defineProperty(navigator,'standalone',{get:()=>true});
        globalThis.Date=class extends Real{
          constructor(...args){super(...(args.length?args:[Date.now()]))}
          static now(){return start+Number(localStorage.shiftDay||0)*86400000}
        };
        const realFetch=window.fetch;
        window.fetch=async (url,opts)=>{
          if(!String(url).endsWith("/v1/play-counts"))return realFetch(url,opts);
          const event=JSON.parse(opts.body);
          if(event.type==="break"){
            if(opts.credentials!=="omit"||opts.referrerPolicy!=="no-referrer")throw Error();
            const got=JSON.parse(localStorage.fixture||"[]");got.push(event);localStorage.fixture=JSON.stringify(got);
          }
          return Response.json({received:true})
        };
      }""")
    try:
        cdp("Emulation.setEmulatedMedia",features=[])
        size(390,844);visit("#break")
        until("document.querySelector('#break-join')")
        for w,h in [(390,844),(320,568),(1280,800)]:
            size(w,h);measure("break-"+str(w));shot("break-"+str(w))
            assert js("return document.querySelector('#break-join').getBoundingClientRect().bottom<=document.querySelector('#panel').getBoundingClientRect().bottom")
        size(390,844)
        click("#break-skip")
        assert js("return !localStorage.fixture && !document.querySelector('#panel').open")
        visit("#break")
        until("document.querySelector('#break-join')")
        click("#break-install")
        until("document.querySelector('#app-platform')")
        click("#close-panel")
        js("localStorage.testInstalled='yes'")
        visit("index.html")
        click("#more-button");click("#play-options")
        click("#break-options")
        until("document.querySelector('#break-join')")
        shot("break-join-app")
        assert js("return !document.querySelector('#break-install')")
        click("#break-join")
        until("JSON.parse(localStorage.fixture||'[]').some(x=>x.event==='joined')")
        visit("#u=v12-states-3")
        until("document.getElementById('choose-category')")
        for name in ["Louisiana","Massachusetts","North Dakota"]:typeIn("#guess",name+chr(0xe007))
        until("!document.querySelector('#break-rate').hidden")
        click("#break-rate")
        size(320,568);measure("break-feedback");shot("break-feedback")
        click("#break-maybe");measure("break-reasons");shot("break-reasons")
        click("#break-answers")
        until("document.querySelector('#break-poll').textContent.includes('Thanks')")
        click("#break-continue")
        until("JSON.parse(localStorage.fixture).some(x=>x.event==='answers')")
        assert js("return document.querySelector('#break-rate').hidden")
        for day in [1,2,3]:
            js("localStorage.shiftDay=arguments[0]",day)
            visit(("index.html" if day%2 else "")+"#u=v12-states-"+str(day+3))
            until("document.getElementById('choose-category')")
            typeIn("#guess","California"+chr(0xe007))
            time.sleep(.45)
        rows=js("return JSON.parse(localStorage.fixture)")
        events=[r["event"] for r in rows]
        assert sorted(events)==sorted(["joined","app","played1","played2","played3","clear1","returned","allthree","maybe","answers"]),events
        assert len({r["receipt"] for r in rows})==len(rows) and all(len(r)==4 for r in rows)
        visit("#break");until("document.querySelector('#break-done')")
        shot("break-done")
        print("PASS three local days, browser and installed entries, optional joining, feedback, one return, independent receipts, no fourth-day counts",flush=True)
    finally:
        cdp("Page.removeScriptToEvaluateOnNewDocument",identifier=clock["identifier"])
        cdp("Emulation.setEmulatedMedia",features=[])
        server.shutdown();server.server_close()

def pwa_checks():
    # Serve the real project subpath on a fresh loopback origin. Chromium
    # considers loopback secure so this exercises a real controlling worker.
    class Publish(Quiet):
        def translate_path(self,path):
            if path.startswith("/boardwipe/"):path=path[len("/boardwipe"):]
            return super().translate_path(path)
        def send_head(self):
            if self.server.upgrade and self.path in ("/boardwipe/index.html","/boardwipe/","/boardwipe/sw.js"):
                # Simulate the following deployment using the very same test code.
                import io
                from pathlib import Path
                script=self.path.endswith("sw.js")
                data=Path("sw.js" if script else "index.html").read_bytes().replace(self.server.upgrade,b"0123456789abcdef")
                self.send_response(200)
                self.send_header("Content-Type","application/javascript" if script else "text/html; charset=utf-8")
                self.send_header("Content-Length",str(len(data)))
                self.send_header("Cache-Control","no-store")
                self.end_headers()
                return io.BytesIO(data)
            if self.path.endswith(".js") and self.server.preview:
                self.send_error(503)
                return None
            return super().send_head()
        def guess_type(self,path):
            if str(path).endswith(".webmanifest"):return "application/manifest+json"
            return super().guess_type(path)
    test_server=ThreadingHTTPServer(("127.0.0.1",0),Publish)
    test_server.upgrade=None
    Thread(target=test_server.serve_forever,daemon=True).start()
    root=f"http://127.0.0.1:{test_server.server_port}/boardwipe/"
    def cdp(cmd,**args):return call("/goog/cdp/execute",{"cmd":cmd,"params":args})
    def visit(route):
        call("/url",{"url":root+route})
        until("!document.body.classList.contains('opening-game') && !document.querySelector('#pack-status').open && document.querySelectorAll('#tiles .tile').length===9")
    def ua(s,platform):
        cdp("Network.setUserAgentOverride",userAgent=s,platform=platform)
    try:
        size(390,844)
        cdp("Network.enable")
        ua("Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 Version/18.0 Mobile/15E148 Safari/604.1","iPhone")
        cdp("Emulation.setEmulatedMedia",features=[])
        # Inspect the immediately available shell without its deferred JS.
        # WebDriver normally waits until all scripts have finished.
        test_server.preview=True
        call("/url",{"url":root+"index.html?launch-check"})
        until("location.href.startsWith("+json.dumps(root)+") && document.body?.classList.contains('opening-game') && document.getElementById('launch-status')?.getClientRects().length")
        assert js("return getComputedStyle(document.querySelector('#launch-status i')).animationName==='launch-tile'")
        time.sleep(.52)
        shot("app-opening")
        test_server.preview=False
        visit("#app")
        until("navigator.serviceWorker.controller && document.querySelector('#app-storage')?.textContent.includes('categories saved')")
        until("document.querySelector('#panel').open && document.querySelector('#app-platform').textContent.includes('Home Screen')")
        assert js("return location.href===arguments[0]",root)
        manifest=cdp("Page.getAppManifest")
        assert manifest["url"]==root+"manifest.webmanifest" and not any(x.get("critical") for x in manifest["errors"]),manifest["errors"]
        info=json.loads(manifest["data"])
        assert info["scope"]=="./" and info["start_url"]=="./" and info["display"]=="standalone"
        errors=cdp("Page.getInstallabilityErrors")["installabilityErrors"]
        print("PWA installation diagnostics",errors,flush=True)
        assert not errors,errors
        for w,h in [(390,844),(320,568)]:
            size(w,h);measure("app-guide-"+str(w));shot("app-guide-"+str(w))
        size(390,844)
        click("#app-reminder")
        js("const t=document.querySelector('#app-time');t.value='07:25';t.dispatchEvent(new Event('input'));fetch(document.querySelector('#app-ics').href).then(r=>r.text()).then(s=>window.calendarData=s)")
        until("window.calendarData")
        data=js("return window.calendarData")
        assert "RRULE:FREQ=DAILY" in data and "BEGIN:VALARM" in data and "T072500" in data and "URL:"+root in data
        assert js("return new URL(document.getElementById('app-google').href).searchParams.get('recur')==='RRULE:FREQ=DAILY'")
        measure("app-remind");shot("app-remind",False)
        click("#close-panel")
        visit("#u=v12-states-3")
        until("location.hash==='#u=v12-states-3' && document.getElementById('choose-category')")
        click("#choose-category")
        until("document.querySelector('#pick-states')?.dataset.offline==='saved'")
        assert js("return document.querySelectorAll('.category-option[data-offline=online]').length>=11 && document.querySelector('#pick-mix').dataset.offline==='online'")
        for w,h in [(390,844),(320,568)]:
            size(w,h);measure("app-picker-"+str(w));shot("app-picker-"+str(w))
        size(390,844)
        click("#close-panel")
        # No device feedback or external shares. The test records the exact
        # requests in memory and confirms that the player initiated them.
        js("""window.pulses=[];window.shares=[];
          Object.defineProperties(navigator,{
            vibrate:{configurable:true,value:p=>{pulses.push(p);return true}},
            canShare:{configurable:true,value:p=>!!p.text&&!!p.url},
            share:{configurable:true,value:async p=>{shares.push({...p,gesture:navigator.userActivation.isActive})}}
          });""")
        click("#more-button");click("#play-options")
        assert js("return !document.querySelector('#option-haptics').checked && !document.querySelector('#option-sound').checked")
        click("#option-haptics")
        measure("app-controls");shot("app-controls")
        click("#close-panel")
        assert js("return pulses.length===1")
        typeIn("#guess","Lou")
        old_build=js("return document.querySelector('#boardwipe-release').content")
        test_server.upgrade=old_build.encode("ascii")
        js("""navigator.serviceWorker.addEventListener('controllerchange',()=>{window.changed=true},{once:true});
            navigator.serviceWorker.getRegistration().then(r=>r.update())""")
        until("window.changed")
        time.sleep(.4)
        assert js("return document.querySelector('#guess').value==='Lou' && document.querySelector('#boardwipe-release').content===arguments[0]",old_build)
        for answer in ["isiana","Massachusetts","North Dakota"]:
            typeIn("#guess",answer+chr(0xe007))
        until("!document.querySelector('#finish-card').hidden")
        assert js("return pulses.length===4 && pulses.at(-1).length===3 && document.querySelector('#result-label').textContent==='Share result'")
        shot("app-share",False)
        click("#copy-result")
        assert js("return shares.length===1 && shares[0].gesture && shares[0].url===location.href && !/Louisiana|https?:/.test(shares[0].text)")
        click("#play-more")
        until("document.querySelector('#boardwipe-release')?.content==='0123456789abcdef' && location.hash!=='#u=v12-states-3' && document.querySelectorAll('#tiles .tile').length===9")
        assert js("return JSON.parse(localStorage.getItem('boardwipe.v1.u-v12-states-3')).length===3 && !window.pulses")
        print("PASS new worker activated during a draft, kept all moves, loaded at next board",flush=True)
        cdp("Emulation.setEmulatedMedia",features=[{"name":"prefers-reduced-motion","value":"reduce"}])
        click("#choose-category")
        until("document.querySelector('#pick-states')?.dataset.offline==='saved'")
        assert js("return !document.getElementById('panel-content').getAnimations().length")
        click("#offline-manage")
        until("document.querySelector('#app-storage')?.textContent.includes('categories saved')")
        cdp("Emulation.setEmulatedMedia",features=[])
        print("PASS offline markers, preferences, combo vibrations, spoiler-free native share, reduced motion and storage shortcuts",flush=True)
        click("#app-save")
        until("document.getElementById('app-storage').textContent.includes('All 14')")
        assert js("return BWPacks.all.filter(id=>BWPacks.missing(id)).length>=11")
        measure("app-saved");shot("app-saved",False)
        click("#app-protection");measure("save-safety");shot("save-safety",False)
        click("#app-protection")
        js("""window.testReports=[];const real=window.fetch;
            window.fetch=async function(url,opts) {
              if(!String(url).endsWith('/v1/play-counts'))return real.call(window,url,opts);
              const event=JSON.parse(opts.body);
              if(event.type==='app-issue')testReports.push(event);
              return Response.json({received:true})
            }""")
        click("#app-report")
        js("""const s=document.querySelector('#app-issue');s.value='typing';s.dispatchEvent(new Event('change'))""")
        size(320,568)
        js("document.querySelector('#app-submit').scrollIntoView({block:'end',behavior:'instant'})")
        measure("mobile-report");shot("mobile-report",False)
        click("#app-submit")
        until("document.querySelector('#app-report-status').textContent.includes('received')")
        assert js("return testReports.length===1 && testReports[0].issue==='typing' && Object.keys(testReports[0]).length===4")
        size(390,844)
        click("#close-panel")
        click("#daily-mode")
        until("document.querySelector('#daily-mode').getAttribute('aria-pressed')==='true' && !document.querySelector('#pack-status').open")
        answers=js("""const now=new Date(),d=[now.getFullYear(),String(now.getMonth()+1).padStart(2,'0'),String(now.getDate()).padStart(2,'0')].join('-');
            const themes=[BWAnimals,...BWThemes,BWSports,BWGames,BWMovies,BWCountries,BWInstruments,...BWVariety.themes];
            return BoardwipeEngine.bestSolution(BoardwipeEngine.boardFor(d,themes));""")
        for answer in answers:typeIn("#guess",answer+chr(0xe007))
        until("!document.querySelector('#daily-remind').hidden")
        js("document.getElementById('daily-preview').scrollIntoView({block:'center'})")
        time.sleep(.3)
        measure("daily-reminder");shot("daily-reminder",False)
        click("#daily-remind")
        until("document.querySelector('#app-ics')?.href && document.querySelector('#app-google')?.href")
        size(320,568);measure("quick-reminder");shot("quick-reminder",False)
        click("#close-panel");size(390,844)
        print("PASS app issue report control and post-game calendar actions",flush=True)
        click("#more-button");measure("app-menu");shot("app-menu")
        click("#app-tools");until("document.querySelector('#app-storage')?.textContent.includes('All 14')")
        click("#close-panel")
        ua("Mozilla/5.0 (Linux; Android 14; Pixel) AppleWebKit/537.36 Chrome/140.0.0.0 Mobile Safari/537.36","Linux armv8l")
        visit("index.html#app")
        until("document.querySelector('#app-platform')")
        js("""const event=new Event('beforeinstallprompt',{cancelable:true});
            event.prompt=()=>{window.installCalled=true;return Promise.resolve({outcome:'dismissed'})};
            window.dispatchEvent(event);""")
        until("document.getElementById('app-install')")
        measure("app-android");shot("app-android")
        click("#app-install")
        until("window.installCalled && document.querySelector('#app-platform').textContent.includes('install later')")
        js("window.dispatchEvent(new Event('appinstalled'))")
        until("document.getElementById('app-label').textContent==='App settings'")
        click("#close-panel")
        ua("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/140.0.0.0 Safari/537.36","Linux x86_64")
        size(1366,768);visit("#app")
        until("document.querySelector('.app-scan img')?.naturalWidth>0")
        measure("app-qr");shot("app-qr")
        click("#close-panel")
        size(390,844)
        visit("#u=v12-games-1j")
        answer=js("return BoardwipeEngine.bestSolution(BoardwipeEngine.roundForCode('v12-games-1j',[BWGames]))[0]")
        typeIn("#guess",answer+chr(0xe007))
        until("document.querySelector('#log-count').textContent==='1'")
        # Simulate the iOS standalone signal in the isolated test profile.
        cdp("Page.addScriptToEvaluateOnNewDocument",source="Object.defineProperty(navigator,'standalone',{get:()=>true})")
        cdp("Emulation.setEmulatedMedia",features=[{"name":"display-mode","value":"standalone"}])
        cdp("Network.setCacheDisabled",cacheDisabled=True)
        cdp("Network.emulateNetworkConditions",offline=True,latency=0,downloadThroughput=0,uploadThroughput=0)
        # Shut down the loopback origin, too, so the worker cannot fetch
        # anything from the server during the offline reload and new deal.
        test_server.shutdown();test_server.server_close()
        def diagnostic(label):
            print("PWA",label,js("""return [location.href,document.title,
              navigator.serviceWorker?.controller?.scriptURL||'no controller',navigator.onLine,
              document.querySelector('#log-count')?.textContent,document.body.innerText.slice(0,195),
              performance.getEntriesByType('navigation')[0]?.workerStart]"""),flush=True)
        diagnostic("before-offline")
        call("/refresh",{})
        time.sleep(.7);diagnostic("after-offline")
        shot("app-restart")
        until("document.querySelector('#log-count')?.textContent==='1' && !document.querySelector('#pack-status').open")
        assert js("return document.getElementById('history').textContent.includes(arguments[0])",answer)
        # A cold start from the installed icon gets the actual unfinished board,
        # without its hash. Explicit board links still take priority.
        call("/url",{"url":root+"index.html#app"})
        until("document.querySelector('#app-resume')?.checked")
        click("#close-panel")
        visit("")
        until("location.hash==='#u=v12-games-1j' && document.querySelector('#log-count').textContent==='1'")
        assert js("return document.getElementById('history').textContent.includes(arguments[0])",answer)
        shot("app-resumed")
        click("#choose-category")
        until("document.querySelectorAll('.category-option[data-offline=saved]').length===15")
        assert js("return document.querySelector('.offline-key').textContent.includes('All 14')")
        measure("app-picker-offline");shot("app-picker-offline")
        click("#close-panel")
        call("/url",{"url":root+"index.html#category=animals"})
        time.sleep(.8);diagnostic("after-animal")
        until("document.querySelector('#theme-title').textContent.includes('Animal')")
        measure("app-offline");shot("app-offline")
        click("#more-button");click("#app-tools")
        until("document.querySelector('#app-storage')?.textContent.includes('All 14')")
        assert js("return document.getElementById('app-label').textContent==='App settings' && !document.querySelector('#app-install,.app-scan,.app-steps')")
        measure("app-settings");shot("app-settings")
        click("#close-panel")
        visit("")
        until("document.querySelector('#daily-mode').getAttribute('aria-pressed')==='true'")
        measure("app-daily")
        print("PASS project subpath, app manifest, mobile install controls, calendar reminder, all category downloads, offline cold restart and saved guess",flush=True)
    finally:
        test_server.shutdown();test_server.server_close()

def test():
    first_steps()
    js("""window.samples=[];const real=window.fetch;
    window.fetch=async function(url,opts) {
        if(!String(url).endsWith('/v1/play-counts'))return real.call(window,url,opts);
        if(opts.credentials!=='omit'||opts.referrerPolicy!=='no-referrer')throw Error();
        samples.push(JSON.parse(opts.body));return Response.json({received:true})
    };""")
    size(1366,768)
    show("u=v12-states-3")
    shot("unlimited")
    typeIn("#unlimited-mode","\ue012")
    assert js("return document.activeElement.id==='daily-mode' && location.hash==='#u=v12-states-3'")
    click("#more-button")
    shot("more")
    for w,h in [(390,844),(320,568)]:
        size(w,h)
        measure("more-"+str(w))
        shot("more-"+str(w))
    click("#more-close")
    size(1366,768)
    click("#together-mode")
    shot("together")
    for w,h in [(390,844),(320,568)]:
        size(w,h)
        measure("together-"+str(w))
        shot("together-"+str(w))
    typeIn("#show-quick","\ue014")
    assert js("return document.activeElement.id==='show-teams' && !document.getElementById('list-teams').hidden")
    measure("invite-teams")
    click("#show-compete")
    measure("invite-compete")
    click("#together-close")
    click("#profile-button")
    until("document.querySelector('.profile-competition')")
    measure("profile-320")
    shot("profile-320")
    size(390,844)
    shot("profile")
    assert js("return !document.querySelector('.profile-competition').open")
    click(".profile-competition summary")
    measure("competition")
    assert js("return document.getElementById('profile-tournaments').offsetWidth>0")
    click("#close-panel")
    for w,h in [(1366,768),(1280,720),(1024,640),(768,1024),(390,844),(360,740),(320,568)]:
        size(w,h)
        js("scrollTo(0,0)")
        time.sleep(.14)
        dimensions=measure(str(w))
        if w in (320,390,768,1024):shot("narrow-"+str(w))
        assert dimensions["gridEnd"]<=h
        assert dimensions["info"]>=32
        assert dimensions["submitEnd"]<=h
    size(360,640)
    click("#tiles .clue-info")
    until("document.querySelector('#panel').open")
    measure("definition")
    click("#close-panel")
    assert js("return document.activeElement.matches('#tiles .clue-info')")
    js("""const el=document.getElementById("guess");
    el.value="California";
    el.focus();el.dispatchEvent(new CompositionEvent("compositionstart",{bubbles:true}));
    el.form.requestSubmit();el.dispatchEvent(new CompositionEvent("compositionend",{bubbles:true}));
    el.value="";""")
    assert js("return document.querySelector('#log-count').textContent")=="0"
    assert js("""return !document.querySelector('#guess').dispatchEvent(new KeyboardEvent('keydown',
      {key:'Enter',repeat:true,bubbles:true,cancelable:true}))""")
    for w,h in [(360,740),(1280,720)]:
        size(w,h)
        click("#more-button");measure("more");click("#more-close")
        click("#together-mode");measure("together")
        for tab in ["teams","compete","quick"]:
            click("#show-"+tab);measure(tab)
        click("#together-close")
        click("#help-button");measure("help");click("#close-panel")
    size(375,667)
    typeIn("#guess","Califronia");click("#guess-form button")
    until("!document.querySelector('#undo-correction').hidden")
    measure("correction")
    shot("played")
    size(375,384)
    js("document.getElementById('guess').focus()")
    time.sleep(.25)
    assert js("""return document.getElementById("guess").getBoundingClientRect().top>=0 &&
      document.getElementById("undo-correction").getBoundingClientRect().bottom<=visualViewport.height+visualViewport.offsetTop+1""")
    typeIn("#guess","zzzzz"+chr(0xe007))
    until("document.querySelector('#undo-correction').textContent.includes('last')")
    assert js("return document.querySelector('#log-count').textContent")=="1"
    size(375,667)
    click("#undo-correction")
    assert js("return document.querySelector('#log-count').textContent")=="0"
    js("document.querySelector('#guess').value=''")
    js("""window.toneCount=0;window.contours=[];
        const orig=AudioContext.prototype.createOscillator;
        AudioContext.prototype.createOscillator=function(...args){
          window.toneCount++;return orig.apply(this,args);
        };
        window.addEventListener('error',e=>window.contours.push(e.message));
        window.seenAnimations=[];
        document.addEventListener('animationstart',e=>seenAnimations.push(e.animationName));""")
    solution=js("return BoardwipeEngine.bestSolution(BoardwipeEngine.roundForCode('v12-states-3',BWThemes))")
    typeIn("#guess",solution[0]+"\ue007")
    until("document.querySelector('#feedback .combo-badge')?.textContent==='Double!'")
    assert js("return !toneCount && document.querySelectorAll('#tiles .combo-pop').length===2")
    size(320,568);measure("combo-compact")
    click("#more-button");click("#play-options")
    assert js("return !document.querySelector('#option-sound').checked")
    measure("options-compact")
    click("#option-sound")
    until("window.toneCount>0 && localStorage.getItem('boardwipe.sound.v1')==='on'")
    click("#close-panel")
    typeIn("#guess",solution[1]+"\ue007")
    until("document.querySelector('#feedback .combo-badge')?.textContent==='Triple!'")
    assert js("return toneCount>4 && document.querySelectorAll('#tiles .pop').length===3 && document.querySelectorAll('#meter .fill').length===3")
    for w,h in [(320,568),(390,844),(1366,850)]:
        size(w,h);measure("triple-combo-"+str(w))
        shot("combo-"+str(w))
        assert js("return [...document.querySelectorAll('#tiles .tile-credit')].every(c=>c.offsetHeight<=Math.ceil(parseFloat(getComputedStyle(c).lineHeight))+1)")
    click("#more-button");click("#play-options")
    assert js("return document.querySelector('#option-sound').checked")
    shot('sound-option')
    click("#option-sound");click("#close-panel")
    tone_count=js("return toneCount")
    size(375,667)
    typeIn("#guess",solution[2]+"\ue007")
    until("document.querySelector('#finish-card.is-perfect.just-won .win-burst')")
    assert js("return toneCount===arguments[0] && localStorage.getItem('boardwipe.sound.v1')==='off'",tone_count)
    until("seenAnimations.includes('medal-stamp') && seenAnimations.includes('tile-wipe')")
    assert js("return !contours.length")
    print("PASS muted by default, optional audio, combo meter, perfect medal and mute",flush=True)
    measure("finish")
    until("samples.some(x=>x.type==='finish')")
    assert js("""return samples.length===2 && samples.map(x=>x.type).join(',')==='start,finish' &&
         samples.every(x=>x.board==='u3' && x.category==='states' && Object.keys(x).length===4)""")
    size(1366,850)
    shot("finished")
    size(390,844)
    shot("won-mobile")
    until("!document.querySelector('.win-burst') && !document.querySelector('.just-won')")
    assert js("return document.querySelector('#finish-card.is-perfect .perfect-medal').getBoundingClientRect().width>35")
    click("#score-card")
    until("document.getElementById('save-card')")
    shot("card")
    assert js("""const e=document.getElementById("score-preview"), desc=e.getAttribute("aria-label");
    return e.width===1080 && e.height===1080 && desc.includes("3 guesses") && !/Dakota|Louisiana|Massachusetts/.test(desc) &&
        document.getElementById("save-card").download.endsWith(".png")""")
    import base64
    from pathlib import Path
    js("""const a=document.getElementById("save-card");
       fetch(a.href).then(r=>r.blob()).then(b=>{const file=new FileReader();
          file.onload=()=>window.scorePNG=file.result;file.readAsDataURL(b)})""")
    until("window.scorePNG && window.scorePNG.startsWith('data:image/png;base64,')")
    Path("snapshots/card-png.png").write_bytes(base64.b64decode(js("return window.scorePNG.split(',')[1]")))
    size(320,568)
    measure("scorecard-small")
    shot("card-small")
    click("#close-panel")
    until("!document.getElementById('score-preview')")
    assert js("return document.activeElement.id==='score-card'")
    click("#more-button");click("#play-options")
    measure("testing-choice")
    assert js("return document.querySelector('#option-play-testing').checked && !document.querySelector('#option-extra-counts').checked")
    click("#option-extra-counts");click("#close-panel")
    assert js("return document.getElementById('testing-invite').hidden && samples.length===2")
    assert js("return !document.getElementById('copy-result').hidden")
    for w,h in [(320,568),(768,1024),(1024,640)]:
        size(w,h)
        time.sleep(.12)
        measure("score-"+str(w))
    size(375,667)
    js("""Object.defineProperty(navigator,'clipboard',{configurable:true,value:{writeText:async text=>{window.copied=text;}}})""")
    click("#copy-result")
    until("window.copied && window.copied.includes('#u=v12-states-3')")
    assert js("return window.copied.includes('Boardwipe') && !window.copied.includes('#c=') && !window.copied.includes('California')")
    click("#best-possible");measure("best");click("#close-panel")
    click("#play-more");until("!document.querySelector('#guess-card').hidden")
    click("#choose-category");measure("categories");shot("categories")
    size(320,568);measure("tiny-categories");shot("categories-small")
    click("#close-panel")
    size(375,667)
    for cat in ["games","movies","artists","countries","animals","elements","instruments","foods","tv","people","pokemon","sports"]:
        show("u=v12-"+cat+"-5")
        until("document.title.includes('Unlimited')")
        measure(cat)
        if cat=="games":
            typeIn("#guess","a horror game"+chr(0xe007))
            until("document.querySelector('#feedback').textContent.includes('not recognized')")
            assert js("return document.querySelector('#log-count').textContent")=="0"
            js("document.getElementById('guess').value=''")
            typeIn("#guess","Recoil Foundry"+chr(0xe007))
            until("document.querySelector('#history').textContent.includes('Recoil Foundry')")
        if cat=="pokemon":
            size(320,568)
            js("document.documentElement.classList.add('large-clues')")
            measure("large")
            js("document.documentElement.classList.remove('large-clues')")
            size(375,667)
    show("u=v12-states-6")
    typeIn("#guess","California"+chr(0xe007))
    until("document.getElementById('log-count').textContent==='1'")
    click("#daily-mode")
    until("document.getElementById('daily-mode').getAttribute('aria-pressed')==='true' && !document.getElementById('pack-status').open")
    answers=js("""const now=new Date(),d=[now.getFullYear(),String(now.getMonth()+1).padStart(2,'0'),String(now.getDate()).padStart(2,'0')].join('-');
    const themes=[BWAnimals,...BWThemes,BWSports,BWGames,BWMovies,BWCountries,BWInstruments,...BWVariety.themes];
    return BoardwipeEngine.bestSolution(BoardwipeEngine.boardFor(d,themes));""")
    for answer in answers:typeIn("#guess",answer+chr(0xe007))
    until("!document.getElementById('finish-card').hidden && !document.getElementById('week-goal').hidden")
    assert js("return document.getElementById('week-title').textContent.includes('streak')")
    assert js("return document.getElementById('daily-next').textContent.startsWith('Tomorrow')")
    assert js("return document.getElementById('play-more').textContent.includes('Resume Unlimited')")
    size(1366,900)
    shot("daily-finish")
    click("#best-possible")
    until("document.getElementById('review-ways') && !document.getElementById('review-ways').textContent.startsWith('Counting')")
    assert js("return document.getElementById('review-trend').textContent.includes('Daily') && !document.getElementById('review-trend').textContent.includes('Unlimited')")
    measure("review-daily")
    shot("review-daily")
    click("#close-panel")
    click("#score-card")
    until("document.getElementById('save-card')")
    shot("card-daily")
    click("#close-panel")
    # Exercise the mobile sharing branch with a stub. No real share target.
    js("""window.sharedFiles=[];
      Object.defineProperty(navigator,'canShare',{configurable:true,value:opts=>opts.files[0].type==='image/png'});
      Object.defineProperty(navigator,'share',{configurable:true,value:async opts=>{window.sharedFiles.push(...opts.files)}});
      const host=document.createElement("div");
      window.cardHost=host;
      window.releaseCard=BWScoreCard.preview(host,{mode:"Daily Triple",title:"2026-12-20",triple:true,
        moves:11,cells:[4,3,4],url:"https://caleb-guyer.github.io/boardwipe/#triple=20261220"})""")
    until("window.cardHost.querySelector('#share-card')")
    assert js("""if (window.sharedFiles.length) return false;
       window.cardHost.querySelector('#share-card').click();
       const file=window.sharedFiles[0];
       if (!file || file.type!=='image/png') return false;
       const r=new FileReader(); r.onload=()=>window.shared=r.result; r.readAsDataURL(file);return true;""")
    until("window.shared && window.shared.startsWith('data:image/png;base64,')")
    Path("snapshots/triple-png.png").write_bytes(base64.b64decode(js("return window.shared.split(',')[1]")))
    js("window.releaseCard();delete navigator.share;delete navigator.canShare")
    click("#week-toggle")
    until("document.getElementById('week-goal').open")
    assert js("return document.querySelectorAll('#week-stamps .played').length===1")
    for w,h in [(320,568),(375,667),(768,1024),(1024,640),(1366,768)]:
        size(w,h)
        time.sleep(.1)
        measure("weekly-"+str(w))
        assert js("""return ['#week-toggle','#week-stamps','#week-stamps .play-days','#daily-preview'].every(s=>{
           const el=document.querySelector(s);return el.scrollWidth<=el.clientWidth+2})""")
    size(360,740)
    click("#week-toggle")
    click("#play-more")
    until("location.hash==='#u=v12-states-6' && document.getElementById('log-count').textContent==='1'")
    assert js("return document.querySelector('#history').textContent.includes('California')")
    click("#more-button");click("#stats-button")
    until("document.querySelectorAll('.days-in-stats .play-days li').length===7")
    measure("calendar")
    click("#close-panel")
    print("PASS weekly calendar, streak, Daily preview and Unlimited resume",flush=True)
    until("samples.filter(x=>x.type==='finish').length===2")
    assert js("""return samples.filter(t=>t.type==='active').length===1 &&
       samples.filter(t=>t.type==='unknown').length===1 && samples.some(t=>t.type==='finish') &&
       !JSON.stringify(samples).includes('California') && !JSON.stringify(samples).includes('horror')""")
    show("u=v12-states-11")
    typeIn("#guess","Texas"+chr(0xe007))
    until("samples.filter(t=>t.type==='next').length===1")
    click("#more-button");click("#play-options")
    measure("sharing-options")
    assert js("return document.getElementById('option-play-testing').checked")
    click("#option-play-testing");click("#close-panel")
    count=js("return samples.length")
    show("u=v12-states-13")
    typeIn("#guess","Ohio"+chr(0xe007))
    time.sleep(.4)
    assert js("return samples.length") == count
    print("PASS basic counts, extra opt-in, mobile settings, payload privacy, follow-on play and opt-out",flush=True)
    size(320,568)
    show("u=v12-games-2v")
    typeIn("#guess","Super Mario"+chr(0xe007))
    until("document.getElementById('feedback').textContent.includes('full title')")
    assert js("return document.getElementById('log-count').textContent==='0'")
    js("document.getElementById('guess').value=''")
    typeIn("#guess","Super Sonic Racers"+chr(0xe007))
    until("document.querySelectorAll('#clarify-guess button').length===2")
    measure("choose-title")
    click("#clarify-guess button:nth-child(2)")
    until("document.getElementById('feedback').textContent.includes('one word')")
    typeIn("#guess","Super Sonic Racer"+chr(0xe007))
    until("document.getElementById('log-count').textContent==='2'")
    click("#history .replay-move")
    click("#check-clue")
    until("document.getElementById('check-result').textContent.includes('one word')")
    for w,h in [(320,568),(375,667),(1024,640)]:
        size(w,h)
        time.sleep(.11)
        measure("check-clue-"+str(w))
    assert js("return document.getElementById('check-tag').value==='gSonic'")
    size(320,568)
    click("#check-report")
    until("document.getElementById('report-clue').value==='gSonic'")
    assert js("return document.getElementById('report-kind').value==='missed' && document.getElementById('report-answer').value==='Supersonic Racers'")
    measure("report-prefill")
    click("#close-panel")
    until("document.activeElement.id==='check-clue'")
    click("#close-match")
    click("#history li:nth-child(2) .replay-move")
    click("#check-clue")
    until("document.getElementById('check-result').textContent.includes('Already cleared')")
    assert js("return document.getElementById('check-result').textContent.includes('Supersonic Racers')")
    click("#close-panel")
    show("u=v12-movies-6")
    typeIn("#guess","Interstellar"+chr(0xe007))
    until("document.getElementById('feedback').textContent.includes('Original Score')")
    measure("award-explanation")
    assert js("return samples.length")==count
    print("PASS title guard, ambiguity, clue details, prior credit, report selection and movie feedback",flush=True)
    # First verify the updated guess and clue-help flow on an unseen board.
    size(320,568)
    show("u=v12-games-a8")
    assert js("return document.querySelector('#clue-help').hidden")
    typeIn("#guess","Nintendo"+chr(0xe007))
    until("document.querySelector('#feedback').textContent.includes('full title')")
    js("document.querySelector('#guess').value=''")
    typeIn("#guess","zzzzznoanswer"+chr(0xe007))
    until("!document.querySelector('#clue-help').hidden")
    assert js("return document.querySelector('#log-count').textContent==='0'")
    measure("feedback-help")
    click("#clue-help")
    until("document.querySelector('#panel').open && document.querySelector('#guide-heading')")
    heading=js("return document.querySelector('#guide-heading').textContent")
    click("#guide-next")
    assert js("return document.querySelector('#guide-heading').textContent!==arguments[0]",heading)
    click("#guide-prev")
    assert js("return document.querySelector('#guide-heading').textContent===arguments[0]",heading)
    for w,h in [(320,568),(390,844),(1280,720)]:
        size(w,h)
        time.sleep(.12)
        measure("feedback-guide-"+str(w))
    click("#guide-resume")
    until("document.activeElement.id==='guess' && document.querySelector('#guess').value==='zzzzznoanswer'")
    js("document.querySelector('#guess').value=''")
    click("#guess")
    typeIn("#guess","Elden Elden Ring"+chr(0xe007))
    until("document.querySelector('#feedback').textContent.includes('Elden Ring') && !document.querySelector('#undo-correction').hidden")
    click("#undo-correction")
    assert js("return document.querySelector('#guess').value==='Elden Elden Ring' && document.querySelector('#log-count').textContent==='0'")
    js("document.querySelector('#guess').value=''")
    typeIn("#guess","ER")
    assert js("return document.querySelector('#clarify-guess').hidden")
    typeIn("#guess",chr(0xe007))
    until("!document.querySelector('#clarify-guess').hidden")
    assert js("return [...document.querySelectorAll('#clarify-guess button')].map(x=>x.textContent)") == ["Elden Ring","Eternal Return: Black Survival"]
    assert js("return document.querySelector('#log-count').textContent==='0'")
    measure("intelligence-choice")
    click("#clarify-guess button")
    until("document.querySelector('#log-count').textContent==='1' && document.querySelector('#history').textContent.includes('Elden Ring')")
    show("u=v12-elements-4d")
    typeIn("#guess","Iron (Zn)"+chr(0xe007))
    until("document.querySelector('#log-count').textContent==='0' && document.querySelector('#guess').value==='Iron (Zn)'")
    js("document.querySelector('#guess').value=''")
    typeIn("#guess","Fe 26"+chr(0xe007))
    until("document.querySelector('#history').textContent.includes('Iron') && !document.querySelector('#undo-correction').hidden")
    click("#undo-correction")
    assert js("return document.querySelector('#guess').value==='Fe 26' && document.querySelector('#log-count').textContent==='0'")
    show("u=v12-people-y5")
    typeIn("#guess","Michael B Jordan"+chr(0xe007))
    until("document.querySelector('#history').textContent.includes('Michael B. Jordan')")
    print("PASS submitted shorthand choices, conflicting symbols, number confirmation, undo and distinct actors",flush=True)
    for category,typed,canonical in [
        ("foods","pita chips","Pita chips"),("tv","SAO","Sword Art Online"),
        ("people","Wemby","Victor Wembanyama"),("artists","Childish Gambino","Donald Glover"),
        ("games","PVZ2","Plants vs. Zombies 2"),("sports","sim racing","Sim racing"),
        ("animals","potoo","Potoo"),("pokemon","#025 Pikachu","Pikachu")]:
        show("u=v12-"+category+"-h3")
        until("document.querySelector('#log-count').textContent==='0'")
        typeIn("#guess",typed)
        assert js("return document.querySelector('#clarify-guess').hidden && document.querySelector('#log-count').textContent==='0'")
        typeIn("#guess",chr(0xe007))
        until("document.querySelector('#log-count').textContent==='1'")
        assert js("return document.querySelector('#history').textContent.includes(arguments[0])",canonical),category
    show("u=v12-people-h4")
    typeIn("#guess","LBJ"+chr(0xe007))
    until("!document.querySelector('#clarify-guess').hidden")
    assert js("return document.querySelector('#log-count').textContent==='0' && document.querySelectorAll('#clarify-guess button').length===2")
    click("#clarify-guess button")
    until("document.querySelector('#history').textContent.includes('LeBron James')")
    print("PASS coverage pack loads, aliases, distinct answers and no-turn initials",flush=True)
    for code,typed,earned,kept in [
        ("games-n","The Lego Movie Videogame","A LEGO game","A first-person shooter"),
        ("games-4","3D PUZZLE - Modern House","A puzzle game","A shooter"),
        ("movies-a","Venom","An action film","A comedy"),
        ("tv-0","Monk","Mystery","Reality or game show"),
        ("people-0","Larry Bird","Basketball player","Soccer player"),
        ("animals-1u","Purple Shore Crab","Has pincers","Uses freshwater habitat"),
        ("foods-2","wild rice","Made with rice","Meat or meat dish")]:
        show("u=v12-"+code)
        until("document.querySelector('#log-count').textContent==='0'")
        typeIn("#guess",typed+chr(0xe007))
        until("document.querySelector('#log-count').textContent==='1'")
        state=js("return Object.fromEntries([...document.querySelectorAll('#tiles .tile')].map(t=>[t.querySelector('.tile-name').textContent,t.classList.contains('cleared')]))")
        assert state.get(earned) is True and state.get(kept) is False,(code,typed,state)
    show("u=v12-instruments-79")
    typeIn("#guess","dulcimer"+chr(0xe007))
    until("!document.querySelector('#clarify-guess').hidden")
    assert js("return document.querySelector('#log-count').textContent==='0' && document.querySelectorAll('#clarify-guess button').length===2")
    click("#clarify-guess button")
    until("document.querySelector('#history').textContent.includes('Hammered dulcimer')")
    print("PASS clue accuracy earned and unearned tiles, ambiguous instruments",flush=True)
    show("u=v12-foods-m")
    typeIn("#guess","Cereal"+chr(0xe007))
    until("!document.querySelector('#clue-help').hidden && document.querySelector('#feedback').textContent.includes('No matching')")
    click("#clue-help")
    until("document.querySelector('#guide-report')")
    click("#guide-report")
    until("document.querySelector('#report-kind')?.value==='missed' && document.querySelector('#report-clue').value")
    measure("feedback-report")
    click("#close-panel")
    assert js("return samples.length")==count
    print("PASS feedback guide, profile-free help, report prefill, rejection guard and correction undo",flush=True)
    # Input stays in this isolated browser. All count requests use the mock above.
    size(320,568)
    show("playtest")
    until("document.querySelector('#panel').open && document.querySelector('#school-skip')")
    assert js("return samples.length")==count
    measure("school-invitation")
    assert js("const d=document.getElementById('panel');return d.clientHeight+2>=d.scrollHeight")
    assert js("return location.hash.startsWith('#u=v12-') && document.querySelector('.school-topic canvas')!=null")
    first=js("return Array.from(document.querySelectorAll('.tile-name'),x=>x.textContent).sort()")
    click("#school-skip")
    until("!document.querySelector('#panel').open")
    click("#guess")
    typeIn("#guess","zzzzzbadguess"+chr(0xe007))
    until("document.getElementById('feedback').textContent.includes('not recognized')")
    assert js("return !document.getElementById('school-strip') && samples.length===arguments[0]",count)
    show("playtest")
    until("document.querySelector('#panel').open && document.querySelector('#school-join')")
    assert js("return Array.from(document.querySelectorAll('.tile-name'),x=>x.textContent).sort()")==first
    click("#school-join")
    until("samples.at(-1).action==='join' && !document.getElementById('panel').open")
    for w,h in [(320,568),(390,844),(768,1024),(1280,720)]:
        size(w,h)
        time.sleep(.12)
        measure("school-rate-"+str(w))
    size(360,740)
    click("#guess")
    typeIn("#guess","zzzzzbadguess"+chr(0xe007))
    until("samples.at(-1).action==='start'")
    click("#school-confusing")
    until("document.getElementById('school-status').textContent.includes('Thanks')")
    assert js("return document.querySelector('#school-clue').options.length===10 && document.querySelector('#school-send-clue').disabled")
    slot=js("""const f=document.querySelector('#school-clue'); f.selectedIndex=4;
      f.dispatchEvent(new Event('change',{bubbles:true}));return BWSchoolPlan.plan(samples.at(-1).day).tags.indexOf(f.value)""")
    size(320,568)
    measure("feedback-specific-clue")
    click("#school-send-clue")
    until("document.getElementById('school-status').textContent.includes('flagged')")
    assert js("const u=samples.at(-1);return u.action==='unclear' && u.slot===arguments[0] && Object.keys(u).length===4",slot)
    js("document.getElementById('guess').value=''")
    solution=js("""const themes=[BWAnimals,...BWThemes,BWSports,BWGames,BWMovies,BWCountries,BWInstruments,...BWVariety.themes];
    return BoardwipeEngine.bestSolution(BoardwipeEngine.roundForCode(location.hash.slice(3),themes));""")
    for answer in solution:typeIn("#guess",answer+chr(0xe007))
    until("samples.at(-1).action==='finish' && document.querySelector('#finish-card #school-strip')")
    measure("school-finish")
    assert js("""const a=samples.slice(arguments[0]);return a.every(x=>x.type==='school') &&
      a.filter(x=>x.action==='start').length===1 && a.filter(x=>x.action==='confusing').length===1 &&
      a.filter(x=>x.action==='finish').length===1 && a.reduce((m,x)=>m|(x.mask||0),0)===511 &&
      document.querySelector('#testing-invite').hidden && !JSON.stringify(a).includes('zzzzzbadguess');""",count)
    show("playtest")
    until("document.querySelector('#panel').open && document.querySelector('#school-join')")
    click("#school-join")
    click("#school-stop")
    count=js("return samples.length")
    click("#guess")
    typeIn("#guess","zzzzzbadguess"+chr(0xe007))
    show("u=v12-states-13")
    assert js("return !document.getElementById('school-strip') && samples.length===arguments[0]",count)
    print("PASS school invitation, skip, timing, rating, finish, opt-out and cleanup",flush=True)
    # Also exercise a cold link and a physical keyboard with no tap on the guess field.
    # Chrome can suppress immediate text after a touchscreen dialog. Wait for focus
    # and send real W3C keyboard actions to the active field on a desktop viewport.
    size(1366,768)
    call("/url",{"url":site+"?school-check#playtest"})
    until("document.querySelector('#panel')?.open && document.querySelector('#school-join')")
    measure("school-direct")
    js("""window.samples=[];const real=window.fetch;
    window.fetch=async function(url,opts){
        if(!String(url).endsWith('/v1/play-counts'))return real.call(window,url,opts);
        samples.push(JSON.parse(opts.body));return Response.json({received:true});
    }""")
    click("#school-join")
    until("document.activeElement.id==='guess' && document.hasFocus() && !document.querySelector('#panel').open")
    keys=[{"type":act,"value":k} for k in "zzzzzzz"+chr(0xe007) for act in ("keyDown","keyUp")]
    call("/actions",{"actions":[{"type":"key","id":"kbd","actions":keys}]})
    print("SCREEN school-keys",js("return [document.activeElement.id, document.getElementById('guess').value.length, samples.map(x=>x.action)]"),flush=True)
    until("samples.map(x=>x.action).join(',')==='join,start'")
    click("#school-fun")
    until("document.getElementById('school-status').textContent.includes('Thanks')")
    print("PASS school cold link, keyboard-only first submission and early rating",flush=True)
    call("/url",{"url":site+"?effects#u=v12-states-3"})
    until("document.querySelector('#finish-card.is-perfect:not([hidden])')")
    assert js("return !document.querySelector('#finish-card.just-won,.win-burst,#tiles .pop,#tiles .deal-in')")
    js("window.arrivals=[];document.addEventListener('animationstart',e=>arrivals.push(e.animationName));")
    click("#play-more")
    until("document.querySelector('#finish-card').hidden && arrivals.includes('deal-tile')")
    assert js("return !document.querySelector('#finish-card.is-perfect')")
    call("/goog/cdp/execute",{"cmd":"Emulation.setEmulatedMedia","params":{"features":[{"name":"prefers-reduced-motion","value":"reduce"}]}})
    show("u=v12-states-2s2")
    assert js("return !document.querySelector('#tiles .deal-in')")
    for name in js("return BoardwipeEngine.bestSolution(BoardwipeEngine.roundForCode('v12-states-2s2',BWThemes))"):
        typeIn("#guess",name+"\ue007")
    until("document.querySelector('#finish-card.is-perfect:not([hidden])')")
    assert js("return !document.querySelector('.win-burst,.just-won') && !document.querySelector('#normal-game').getAnimations({subtree:true}).length")
    print("PASS no replay on reload, new board transition and motion-free win",flush=True)
    click("#best-possible")
    until("document.querySelector('#review-ways').textContent.includes('40 different')")
    assert js("return document.querySelector('#review-summary').textContent.includes('Perfect in 3')")
    for w,h in [(1366,850),(390,844),(320,568)]:
        size(w,h)
        measure('perfect-review-'+str(w))
        shot('review-perfect-'+str(w))
    click('#close-panel')
    show('u=v12-states-3q')
    assert js("return document.getElementById('best-possible').hidden && !document.querySelector('#review-grid')")
    for name in ["Florida","Alaska","Massachusetts","New Mexico"]:
        typeIn("#guess",name+"\ue007")
    until("!document.getElementById('finish-card').hidden")
    before=js("return localStorage.getItem('boardwipe.v1.u-v12-states-3q')")
    click('#best-possible')
    until("document.querySelector('#review-answer')?.textContent==='New Mexico'")
    assert js("""return document.querySelector('#review-summary').textContent.includes('guess 2, Alaska') &&
         document.querySelectorAll('.review-new').length>=2 && document.querySelector('#review-trend') &&
         document.querySelectorAll('#review-grid > li').length===9 && document.querySelector('.review-position').textContent.includes('2 of 3')""")
    for w,h in [(320,568),(375,667),(390,844),(768,900),(1366,850)]:
        size(w,h)
        measure("review-"+str(w))
        assert js("""return ['.review-answers summary','#replay-best'].every(s=>{
            const e=document.querySelector(s);
            const r=document.createRange(); r.selectNodeContents(e);
            return r.getBoundingClientRect().height<22;
        })""")
        shot('review-'+str(w))
    click('#review-original')
    assert js("return document.querySelector('#review-answer').textContent==='Alaska' && document.querySelector('#review-original').ariaPressed==='true'")
    shot('review-actual')
    click('#review-optimal')
    click('#review-next')
    assert js("return document.querySelectorAll('.review-new,.review-old,.review-also').length===9 && document.querySelector('#review-next').ariaDisabled==='true'")
    click('#review-prev')
    typeIn('#review-prev','\ue012')
    until("document.querySelector('#review-answer').textContent==='Florida'")
    click('.review-answers summary')
    assert js("return document.querySelectorAll('.solution-list>li').length===3 && document.querySelector('#review-ways').textContent.includes('6 different')")
    size(320,568)
    measure('review-expanded')
    js("document.querySelector('#panel').scrollTop=9999")
    shot('review-list')
    click('#replay-best')
    until("document.getElementById('replay-tiles')")
    click('#replay-back')
    until("document.getElementById('review-grid')")
    click('#close-panel')
    until("!document.getElementById('review-grid') && document.activeElement.id==='best-possible'")
    assert js("return localStorage.getItem('boardwipe.v1.u-v12-states-3q')") == before
    print('PASS exact counts, turning point, keyboard steps, mobile comparisons, progress, replay and cleanup',flush=True)
    size(390,844)
    js("window.kept={hash:location.hash,tiles:document.getElementById('tiles').textContent}")
    click('#more-button')
    click('#play-options')
    assert js("return document.getElementById('difficulty-standard').checked")
    measure("difficulty-390")
    shot('difficulty-390')
    click('#difficulty-expert')
    until("JSON.parse(localStorage.getItem('boardwipe.options.v1')).difficulty==='expert'")
    size(320,568)
    measure('expert-320')
    shot('expert-320')
    click('#close-panel')
    assert js("return location.hash===kept.hash && document.getElementById('tiles').textContent===kept.tiles")
    click('#play-more')
    until("document.getElementById('mode-label').textContent==='Unlimited · Expert'")
    for w,h in [(320,568),(390,844),(1366,800)]:
        size(w,h)
        measure("expert-board-"+str(w))
        shot('expert-board-'+str(w))
    js("window.expert={hash:location.hash,tiles:document.getElementById('tiles').textContent}")
    typeIn('#guess','West')
    click('#more-button')
    click('#play-options')
    assert js("return document.getElementById('difficulty-expert').checked")
    click('#difficulty-casual')
    measure("difficulty-1366")
    shot("difficulty-1366")
    click('#close-panel')
    assert js("""return location.hash===expert.hash && document.getElementById('tiles').textContent===expert.tiles &&
        document.getElementById('guess').value==='West' && document.getElementById('mode-label').textContent==='Unlimited · Expert'""")
    click('#new-board')
    until("document.getElementById('mode-label').textContent==='Unlimited · Casual'")
    call('/refresh',{})
    until("!document.body.classList.contains('opening-game') && document.getElementById('mode-label').textContent==='Unlimited · Casual'")
    click('#more-button')
    click('#play-options')
    assert js("return document.getElementById('difficulty-casual').checked")
    typeIn('#difficulty-casual',chr(0xe014))
    until("document.getElementById('difficulty-standard').checked")
    click('#close-panel')
    click('#new-board')
    until("document.getElementById('mode-label').textContent==='Unlimited · Standard'")
    size(320,568)
    measure('standard-320')
    shot('standard-320')
    print("PASS difficulty settings, rating, keyboard, resume, draft isolation, saved choice and mobile widths",flush=True)
    size(390,844)
    click("#choose-category");click("#shuffle-edit")
    until("document.querySelectorAll('.shuffle-row.included').length===14")
    measure("shuffle-all");shot("shuffle-all")
    click("#shuffle-none")
    assert js("return ['play','save','copy'].every(k=>document.querySelector('#shuffle-'+k).disabled)")
    for key in ['games','movies','sports']:
        click("#shuffle-include-"+key)
    click("#shuffle-star-games")
    click("#shuffle-star-animals")
    click("#difficulty-expert")
    js("""Object.defineProperty(navigator,'clipboard',{configurable:true,value:{writeText:async text=>window.mixLink=text}})""")
    click("#shuffle-copy")
    until("window.mixLink && document.querySelector('#shuffle-status').innerText.includes('copied')")
    link=js("return mixLink")
    assert link==site+"#shuffle=1.expert.sports.movies.games",link
    for w,h in [(1366,768),(390,844),(360,640),(320,568)]:
        size(w,h);measure('shuffle-'+str(w));shot('shuffle-'+str(w))
        assert js("""return [...document.querySelectorAll('.shuffle-name')].every(label=>{
            const range=document.createRange();range.selectNodeContents(label);
            return range.getClientRects().length<=2 && label.scrollWidth<=label.clientWidth+1
        })""")
    size(390,844)
    click("#shuffle-save")
    until("document.querySelector('#pick-mix')?.textContent.includes('3')")
    assert js("return [...document.querySelectorAll('.category-option')].slice(1,3).map(b=>b.id).join(',')==='pick-games,pick-animals'")
    shot("pinned")
    size(320,568);measure("pins");shot("pinned-small")
    size(390,844)
    cats=[]
    for step in range(6):
        previous=js("return location.hash")
        click("#new-board" if step else "#pick-mix")
        until("location.hash!="+json.dumps(previous)+" && !document.querySelector('#pack-status').open && document.querySelector('#mode-label').textContent==='Unlimited · Expert'")
        cat=js("return BoardwipeEngine.mixedCategory(BoardwipeEngine.parseRoundCode(location.hash.slice(3)).seed)")
        assert not cats or cat!=cats[-1]
        cats.append(cat)
        if step==1:
            call("/refresh",{})
            until("document.querySelector('#mode-label')?.textContent==='Unlimited · Expert'")
    assert sorted(cats[:3])==sorted(cats[3:])==["games","movies","sports"],cats
    pref=js("return localStorage.getItem('boardwipe.options.v1')")
    show("shuffle=1.casual.foods.countries")
    until("document.querySelector('#panel').open && document.querySelector('#difficulty-casual')?.checked")
    assert js("return document.querySelectorAll('.shuffle-row.included').length===2 && document.querySelector('#shuffle-star-games').ariaPressed==='true'")
    shot('shared-shuffle')
    click('#close-panel')
    assert js("return localStorage.getItem('boardwipe.options.v1')")==pref
    show("shuffle=1.casual.foods.countries");click("#shuffle-play")
    until("location.hash.startsWith('#u=v12-mix-') && document.querySelector('#mode-label').textContent==='Unlimited · Casual'")
    assert js("return ['foods','countries'].includes(BoardwipeEngine.mixedCategory(BoardwipeEngine.parseRoundCode(location.hash.slice(3)).seed))")
    print("PASS shuffle editor, pinned favorites, copy, cross-cycle rotation and refresh, cancel, shared link and play",flush=True)
    # Make the counter network promise never settle and check both the
    # immediate feedback and the ability to play another board.
    size(1280,720)
    show('u=v12-states-2vx')
    js("""window.pausedPosts=[];const prior=window.fetch;
        window.fetch=(url,opts)=>{
          if(!String(url).endsWith('/v1/play-counts'))return prior.call(window,url,opts);
          pausedPosts.push(JSON.parse(opts.body));
          return new Promise(()=>{});
        }""")
    click("#more-button");click("#play-options")
    assert js("return !document.querySelector('#option-play-testing').checked")
    click("#option-play-testing");click("#close-panel")
    assert js("""const input=document.querySelector('#guess');input.value='Ohio';
        input.form.requestSubmit();
        return document.querySelector('#log-count').textContent==='1' && !pausedPosts.length""")
    until("pausedPosts.length===1")
    typeIn("#guess","Texas"+chr(0xe007))
    until("document.getElementById('log-count').textContent==='2'")
    click("#new-board")
    until("location.hash!=='#u=v12-states-2vx' && document.getElementById('log-count').textContent==='0'")
    assert js("return pausedPosts.length===1 && pausedPosts[0].type==='start'")
    print("PASS live input and new board while analytics fetch remains unresolved",flush=True)
    size(390,844)
    show("shuffle=1.casual.sports.movies.games")
    click("#shuffle-play")
    until("location.hash.startsWith('#u=v12-mix-') && !document.querySelector('#pack-status').open && document.querySelector('#mode-label').textContent==='Unlimited · Casual'")
    for step in range(6):
        assert js("""const seed=BoardwipeEngine.parseRoundCode(location.hash.slice(3)).seed;
            const id=BoardwipeEngine.mixedCategory(seed);
            return BWDifficulty.level(id,seed)==='casual' && BWDifficulty.canDeal(id,BWBoardSets.index(id,seed))""")
        last=js("return location.hash")
        click('#new-board')
        until("location.hash!="+json.dumps(last)+" && !document.querySelector('#pack-status').open")
    show("u=v12-games-1j")
    assert js("return document.querySelector('#tiles').textContent.includes('Whole word')")
    for w,h in [(320,568),(390,844),(1366,768)]:
        size(w,h);measure('balance-word-'+str(w))
    size(320,568)
    click("#clue-info-gStealth")
    until("document.querySelector('#panel').open")
    measure("balance-glossary");click("#close-panel")
    show("u=v12-sports-6d8")
    measure("balance-sports")
    click("#clue-info-target")
    assert js("return document.getElementById('panel-content').textContent.includes('circular target')")
    click("#close-panel")
    show("u=v12-movies-6")
    assert js("return document.querySelector('#tiles').textContent.includes('Won Original Song Oscar')")
    measure('balance-oscar');shot('balance-oscar')
    typeIn("#guess","Interstellar movie"+chr(0xe007))
    until("document.querySelector('#history').textContent.includes('Interstellar')")
    show("u=v12-foods-10")
    typeIn("#guess","CFA sauce packet"+chr(0xe007))
    until("document.querySelector('#history').textContent.includes('Chick-fil-A Sauce')")
    assert js("return document.querySelector('#log-count').textContent==='1'")
    size(390,844)
    click("#more-button");click("#play-options")
    measure('balance-options');shot('balance-options');click('#close-panel')
    print("PASS balanced fresh deals, mobile labels, info, movie and sauce aliases",flush=True)
    mobile_checks()
    smart_hint_checks()
    insights_checks()
    fan_checks()
    break_checks()
    pwa_checks()
    print("Browser checks passed.",flush=True)
if os.getenv("GITHUB_ACTIONS")!="true" or not sys.platform.startswith("linux"):
    raise SystemExit("Run on the isolated Linux CI runner only.")
with TemporaryDirectory() as tmp:
    driver=subprocess.Popen(["chromedriver","--port=9515"],stdout=subprocess.DEVNULL)
    try:
        for _ in range(60):
            try:request("/status");break
            except OSError:time.sleep(.1)
        opts={"binary":shutil.which("google-chrome"),"args":["--headless=new","--disable-background-networking","--disable-extensions","--disable-sync","--disable-dev-shm-usage","--no-first-run","--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1, EXCLUDE localhost","--user-data-dir="+tmp]}
        session=request("/session",{"capabilities":{"alwaysMatch":{"browserName":"chrome","goog:chromeOptions":opts}}})
        prefix="/session/"+session["sessionId"]
        try:test()
        finally:urlopen(Request("http://127.0.0.1:9515"+prefix,method="DELETE"),timeout=10).close()
    finally:
        driver.terminate();driver.wait(timeout=10);server.shutdown()
