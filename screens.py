import sys,os
from playwright.sync_api import sync_playwright
what,part,parts=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); FPS=24; N=28*FPS
U='file:///'+os.path.abspath('.').replace('\\','/')+'/'
os.makedirs('out',exist_ok=True)
with sync_playwright() as p:
    b=p.chromium.launch(channel='msedge')
    if what=='cards':
        g=b.new_page(viewport=dict(width=1000,height=800)); g.goto(U+'cards.html'); q,d=g.evaluate('LEN')
        for i in [f'm{i}' for i in range(9)]+[f'q{i}' for i in range(q+1)]+[f's{i}' for i in range(4)]+['c0','b0']+[f'd{i}' for i in range(0,d+3,3)]:
            g.evaluate('i=>show(i)',i); g.locator('.k').screenshot(path=f'out/{i}.png')
    else:
        t=what=='tour'; g=b.new_page(viewport=dict(width=1280,height=720 if t else 800)); g.on('pageerror',lambda e:print('ERR',e)); g.goto(U+'app.html'+('?tour' if t else ''))
        for f in range(part,N,parts): g.evaluate(f'seek({f/FPS})'); g.screenshot(path=f'out/{f:04d}.jpg',type='jpeg',quality=93)
