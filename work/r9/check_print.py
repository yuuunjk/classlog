from playwright.sync_api import sync_playwright
T="/workspace/work/classlog-repo/work/r9/archive.html"
with sync_playwright() as pw:
    b=pw.chromium.launch(); pg=b.new_page(viewport={"width":1368,"height":855})
    errs=[]; pg.on("console", lambda m: errs.append((m.type,m.text)) if m.type=="error" else None)
    pg.on("pageerror", lambda e: errs.append(("pageerror",str(e))))
    pg.goto("file://"+T, wait_until="load"); pg.wait_for_timeout(300)
    pg.click('.tab[data-tab="att"]'); pg.click('#p-att [data-attf="abs"]'); pg.click('#p-att [data-attview="student"]')
    pg.wait_for_timeout(100)
    pg.click("#pNow"); pg.wait_for_timeout(200)
    pg.click("#pAll"); pg.wait_for_timeout(400)
    print("printall class:", pg.eval_on_selector("body","e=>e.className"))
    pg.screenshot(path="work/r9/shot_printall.png", full_page=False)
    print("errors:", errs)
    b.close()
