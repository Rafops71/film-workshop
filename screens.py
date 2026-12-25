import sys,os
from playwright.sync_api import sync_playwright
what,part,parts=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); FPS=24; N=int(os.environ.get('FRAMES','2832'))
U='file:///'+os.path.abspath('.').replace('\\','/')+'/'
os.makedirs('out',exist_ok=True)
with sync_playwright() as p:
    b=p.chromium.launch(channel='msedge')
    if what=='cards':
        g=b.new_page(viewport=dict(width=1280,height=800)); g.goto(U+'app.html'); g.evaluate('seek(8)'); g.screenshot(path='scr8.jpg',type='jpeg',quality=94)
        g=b.new_page(viewport=dict(width=1000,height=800)); g.goto(U+'cards.html'); q,d=g.evaluate('LEN')
        for i in [f'm{i}' for i in range(9)]+[f'q{i}' for i in range(q+1)]+[f's{i}' for i in range(4)]+['c0','b0','f0','f1','i0','u0','e0']+[f'r{i}' for i in range(4)]+[f'g{i}' for i in range(6)]+[f'a{i}' for i in range(7)]+[f'l{i}' for i in range(4)]+[f'w{i}' for i in range(3)]+[f'd{i}' for i in range(0,d+3,3)]:
            g.evaluate('i=>show(i)',i); g.locator('.k').screenshot(path=f'out/{i}.png')
    else:
        t=what=='tour'; g=b.new_page(viewport=dict(width=1280,height=720 if t else 800)); g.on('pageerror',lambda e:print('ERR',e)); g.goto(U+'tour.html')
        fr=range(part,N,parts) if not os.environ.get('LIST') else list(map(int,os.environ['LIST'].split()))
        for f in fr: g.evaluate(f'seek({f/FPS})'); g.screenshot(path=f'out/{f:04d}.jpg',type='jpeg',quality=93)
