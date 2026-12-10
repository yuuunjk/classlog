import json
from playwright.sync_api import sync_playwright

T = "/workspace/work/classlog-repo/work/r9/archive.html"
with sync_playwright() as pw:
    b = pw.chromium.launch()
    pg = b.new_page(viewport={"width": 1368, "height": 855})
    errs = []
    pg.on("console", lambda m: errs.append((m.type, m.text)))
    pg.on("pageerror", lambda e: errs.append(("pageerror", str(e))))
    pg.goto("file://" + T, wait_until="load")
    pg.wait_for_timeout(300)
    print(pg.evaluate("""() => {
      var t = document.getElementById('att-json');
      var p = JSON.parse(t.textContent || '{}');
      return {has: !!t, len: (t.textContent||'').length, students: (p.students||[]).length, rows: (p.rows||[]).length};
    }"""))
    pg.click('.tab[data-tab="att"]')
    pg.click('#p-att [data-attf="nodoc"]')
    pg.wait_for_timeout(150)
    print("after nodoc:", pg.evaluate("""() => ({stu: document.querySelectorAll('#p-att [data-attpane="student"] tbody tr').length,
        disp: document.querySelector('#p-att [data-attpane="student"]').style.display,
        cnt: document.getElementById('attCount').textContent})"""))
    pg.click('#p-att [data-attview="student"]')
    pg.wait_for_timeout(200)
    print("after student:", pg.evaluate("""() => ({stu: document.querySelectorAll('#p-att [data-attpane="student"] tbody tr').length,
        vis: [...document.querySelectorAll('#p-att [data-attpane="student"] tbody tr')].filter(e=>e.style.display!=='none').length,
        cnt: document.getElementById('attCount').textContent})"""))
    print("errors:", errs)
    b.close()
