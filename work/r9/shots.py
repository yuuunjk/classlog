"""보관본 화면 확인용 스크린샷 (로컬 산출물)"""
import os, sys
from playwright.sync_api import sync_playwright

TARGET = "/workspace/work/classlog-repo/work/r9/archive.html"
OUT = "/workspace/work/classlog-repo/work/r9"
from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
    b = pw.chromium.launch()
    for w, h, tag in ((1368, 855, "wide"), (800, 1280, "narrow")):
        pg = b.new_context(viewport={"width": w, "height": h}, device_scale_factor=1).new_page()
        pg.goto("file://" + TARGET, wait_until="load")
        pg.wait_for_timeout(300)
        pg.click('.tab[data-tab="att"]')
        pg.wait_for_timeout(200)
        pg.screenshot(path=f"{OUT}/shot_att_{tag}.png", full_page=False)
        pg.click('#p-att [data-attf="nodoc"]')
        pg.wait_for_timeout(150)
        pg.screenshot(path=f"{OUT}/shot_att_nodoc_{tag}.png", full_page=False)
        pg.click('#p-att [data-attview="student"]')
        pg.wait_for_timeout(200)
        pg.screenshot(path=f"{OUT}/shot_att_stu_{tag}.png", full_page=False)
        pg.click('.tab[data-tab="eval"]')
        pg.wait_for_timeout(200)
        pg.screenshot(path=f"{OUT}/shot_eval_{tag}.png", full_page=False)
        pg.click('#p-eval [data-evtype="perf"]')
        pg.wait_for_timeout(200)
        pg.screenshot(path=f"{OUT}/shot_eval_perf_{tag}.png", full_page=False)
        pg.close()
    b.close()
print("done")
