# -*- coding: utf-8 -*-
"""v3.1.0 r11 — ① ☀️ 낮 / 🌙 밤 원터치 전환 (설정의 화면 톤은 '낮 기본 톤'으로)
   work/classlog-night-mock/build_night.py 의 차분한 나이트 CSS(v2)를 그대로 가져옵니다."""
import pathlib, re

REPO = pathlib.Path(__file__).resolve().parent.parent
SRC = REPO / "index.html"
MOCK = REPO.parent / "classlog-night-mock" / "build_night.py"

html = SRC.read_text(encoding="utf-8")
mock = MOCK.read_text(encoding="utf-8")


def block(name, prefix=""):
    quote = '"""'
    i = mock.index(name + " = " + prefix + quote)
    i = mock.index(quote, i) + len(quote)
    j = mock.index(quote, i)
    return mock[i:j]


NIGHT_JS = block("NIGHT_JS", "r")
NIGHT_ENTRY = block("NIGHT_ENTRY")

# NIGHT_ENTRY 는 THEMES 배열에 들어가던 '    {k:"night", ...},\n' 한 줄 — 그대로 정의로 씁니다
_night_entry = NIGHT_ENTRY[NIGHT_ENTRY.index('{k:"night"'):]
assert _night_entry.strip().startswith('{k:"night"')
night_def = "  var NIGHT_DEF = " + _night_entry.strip().rstrip(",") + ";\n"

# ---------------------------------------------------------------- 1) 나이트 정의
anchor = '  var BASE_CSS = null, THEME_RULE = "#EFE3C6";\n'
assert anchor in html
html = html.replace(anchor, anchor + """
  /* v3.1.0 r11 — 🌙 밤(나이트) 모드. 화면 톤 목록(6색)에는 넣지 않고, 사이드바의 🌙/☀️ 버튼으로
     켜고 끕니다. 설정 › 화면 톤에서 고른 톤은 '낮에 쓸 기본 톤'(DB.settings.theme)으로 남아
     ☀️ 를 누르면 그 톤으로 바로 돌아옵니다. (DB.settings.nightMode) */
""" + night_def, 1)

# ---------------------------------------------------------------- 2) 나이트 변환기 + 덧입히는 CSS
anchor2 = "  function themeOverrides(def){\n"
assert anchor2 in html
html = html.replace(anchor2, NIGHT_JS + anchor2, 1)

# ---------------------------------------------------------------- 3) applyTheme — 밤이면 나이트 CSS
old_apply = """    DB.settings.theme = def.k;
    document.documentElement.setAttribute("data-theme", def.k);
    var old = document.getElementById("themeCss");
    if(def.k === "yellow"){
      if(old && old.parentNode) old.parentNode.removeChild(old);
    } else if(BASE_CSS){
      var css = themeShiftCss(BASE_CSS, def) + "\\n" + themeOverrides(def);
      var el = old;
      if(!el){ el = document.createElement("style"); el.id = "themeCss"; document.head.appendChild(el); }
      if(el.textContent !== css) el.textContent = css;
    }
    THEME_RULE = def.rule;"""
new_apply = """    DB.settings.theme = def.k;
    var night = !!DB.settings.nightMode;
    document.documentElement.setAttribute("data-theme", night ? "night" : def.k);
    var old = document.getElementById("themeCss");
    if(!night && def.k === "yellow"){
      if(old && old.parentNode) old.parentNode.removeChild(old);
    } else if(BASE_CSS){
      /* v3.1.0 r11 — 밤 모드: 어느 낮 톤을 골라 두었든 같은 차분한 나이트 CSS 한 벌을 씁니다 */
      var css = night
        ? nightShiftCss(BASE_CSS) + "\\n" + themeOverrides(NIGHT_DEF) + "\\n" + NIGHT_EXTRA
        : themeShiftCss(BASE_CSS, def) + "\\n" + themeOverrides(def);
      var el = old;
      if(!el){ el = document.createElement("style"); el.id = "themeCss"; document.head.appendChild(el); }
      if(el.textContent !== css) el.textContent = css;
    }
    THEME_RULE = night ? NIGHT_DEF.rule : def.rule;"""
assert old_apply in html
html = html.replace(old_apply, new_apply, 1)

# 테마 컬러(모바일 브라우저 상단)도 밤이면 어둡게
old_meta = """    try{ document.querySelector('meta[name="theme-color"]') && document.querySelector('meta[name="theme-color"]').setAttribute("content", def.bg || "#FFFCF3"); }catch(e){}
    renderThemeGrid();"""
new_meta = """    try{ document.querySelector('meta[name="theme-color"]') && document.querySelector('meta[name="theme-color"]').setAttribute("content", night ? "#17191E" : (def.bg || "#FFFCF3")); }catch(e){}
    renderThemeGrid();
    renderNightToggle();"""
assert old_meta in html
html = html.replace(old_meta, new_meta, 1)

# ---------------------------------------------------------------- 4) 화면 톤 카드 — 밤일 때는 '낮 톤' 표시
old_grid = """    var cur = DB.settings.theme || "yellow";
    host.innerHTML = THEMES.map(function(t){
      return '<' + 'button class="theme-card' + (t.k === cur ? " on" : "") + '" type="button" data-theme="' + t.k + '">' +
        '<span class="tc-top"><span class="tc-nm">' + t.label + '<small>' + t.hint + '</small></span>' +
        (t.k === cur ? '<span class="tc-on">✓ 사용 중</span>' : '') + '</span>' +"""
new_grid = """    var cur = DB.settings.theme || "yellow";
    var night = !!DB.settings.nightMode;
    host.innerHTML = THEMES.map(function(t){
      return '<' + 'button class="theme-card' + (t.k === cur ? " on" : "") + '" type="button" data-theme="' + t.k + '">' +
        '<span class="tc-top"><span class="tc-nm">' + t.label + '<small>' + t.hint + '</small></span>' +
        (t.k === cur ? '<span class="tc-on">' + (night ? "✓ 낮 톤" : "✓ 사용 중") + '</span>' : '') + '</span>' +"""
assert old_grid in html
html = html.replace(old_grid, new_grid, 1)

# ---------------------------------------------------------------- 5) 🌙/☀️ 토글 — HTML · CSS · 동작
old_tools = """      <button class="rail-tool" id="settingsBtn" type="button" title="설정" aria-label="설정"><span class="rt-ic">⚙️</span><span class="rt-tx">설정</span></button>
    </div>"""
new_tools = """      <button class="rail-tool" id="settingsBtn" type="button" title="설정" aria-label="설정"><span class="rt-ic">⚙️</span><span class="rt-tx">설정</span></button>
      <button class="rail-tool rail-night" id="nightToggle" type="button" title="밤 모드로 바꾸기" aria-label="밤 모드" aria-pressed="false"><span class="rt-ic" id="nightIco">🌙</span><span class="rt-tx" id="nightTx">밤</span></button>
    </div>"""
assert old_tools in html
html = html.replace(old_tools, new_tools, 1)

# CSS — 잠금·설정 옆의 작은 토글 (데스크톱 세로 레일 / 세로 화면은 상단 오른쪽)
old_css = """.rail-div{display:block;flex:0 0 auto;height:1px;background:#EFE3C6;margin:0 3px 7px}"""
new_css = """.rail-div{display:block;flex:0 0 auto;height:1px;background:#EFE3C6;margin:0 3px 7px}
/* v3.1.0 r11 — 🌙 / ☀️ 한 번에 전환: 잠금·설정 옆의 작은 단추(글자 없이 그림만) */
.rail-tools{gap:4px}
.rail-tool.rail-night{flex:0 0 auto;width:30px;padding:6px 0;background:#F2EFE6;border-color:#E4DDCB;color:#4A4338}
.rail-tool.rail-night:hover{background:#E9E4D4;border-color:#D6CDB6}
.rail-tool.rail-night .rt-ic{font-size:15px}
.rail-tool.rail-night .rt-tx{display:none}
body[data-theme="night"] .rail-tool.rail-night{background:#2A2823;border-color:#3A362C;color:#D8CDB4}
body[data-theme="night"] .rail-tool.rail-night:hover{background:#33302A;border-color:#474234}"""
assert old_css in html
html = html.replace(old_css, new_css, 1)

# 세로 화면: 오른쪽 위 고정 단추 세 개 — 머리말 글자가 가리지 않게 오른쪽 여백을 늘림
old_mob = """  .top{padding-right:116px}"""
new_mob = """  .top{padding-right:154px}"""
assert old_mob in html
html = html.replace(old_mob, new_mob, 1)

old_mob2 = """  .rail-tool .rt-ic{font-size:14px}
  .rail-div{display:none}"""
new_mob2 = """  .rail-tool .rt-ic{font-size:14px}
  .rail-tool.rail-night{width:34px;padding:7px 0;justify-content:center}
  .rail-div{display:none}"""
assert old_mob2 in html
html = html.replace(old_mob2, new_mob2, 1)

# 동작 — 토글 함수는 themeDef/renderThemeGrid 옆에
old_fn = """  function renderThemeGrid(){"""
new_fn = """  /* v3.1.0 r11 — 🌙/☀️ 한 번에: 밤 모드만 뒤집고, 낮 톤은 그대로 둡니다 */
  function toggleNight(){
    DB.settings.nightMode = !DB.settings.nightMode;
    applyTheme(DB.settings.theme || "yellow");
    toast(DB.settings.nightMode
      ? "🌙 밤 모드로 바꿨어요 · 차분한 어두운 톤"
      : "☀️ 낮 모드로 돌아왔어요 · " + themeDef(DB.settings.theme || "yellow").label + " 톤");
  }
  function renderNightToggle(){
    var b = document.getElementById("nightToggle");
    if(!b) return;
    var night = !!DB.settings.nightMode;
    b.setAttribute("aria-pressed", night ? "true" : "false");
    b.setAttribute("aria-label", night ? "낮 모드로 바꾸기" : "밤 모드로 바꾸기");
    b.title = night ? "☀️ 낮 모드로 바꾸기" : "🌙 밤 모드로 바꾸기";
    var ic = document.getElementById("nightIco"), tx = document.getElementById("nightTx");
    if(ic) ic.textContent = night ? "☀️" : "🌙";
    if(tx) tx.textContent = night ? "낮" : "밤";
  }
  function renderThemeGrid(){"""
assert old_fn in html
html = html.replace(old_fn, new_fn, 1)

# 초기화·연결 — 버튼 이벤트
old_init = """    /* 화면 톤 */
    if($("#themeGrid")) $("#themeGrid").addEventListener("click", function(e){"""
new_init = """    /* v3.1.0 r11 — 🌙/☀️ 한 번에 전환 */
    if($("#nightToggle")) $("#nightToggle").addEventListener("click", toggleNight);
    DB.settings.nightMode = !!DB.settings.nightMode;
    renderNightToggle();

    /* 화면 톤 */
    if($("#themeGrid")) $("#themeGrid").addEventListener("click", function(e){"""
assert old_init in html
html = html.replace(old_init, new_init, 1)

# 설정 › 화면 톤 설명 — '낮에 쓸 기본 톤'이라는 점을 알려 줌
old_note = """      <p class="set-note" style="margin:-2px 0 9px">밝고 부드러운 파스텔 여섯 가지예요 · 고르면 바로 바뀌고 이 기기에 저장돼요.</p>"""
new_note = """      <p class="set-note" style="margin:-2px 0 9px">낮에 쓸 기본 톤 여섯 가지예요 · 고르면 바로 바뀌고 이 기기에 저장돼요. 🌙 밤 모드는 왼쪽 위(세로 화면은 오른쪽 위) <b>🌙 / ☀️</b> 단추로 한 번에 켜고 꺼요 — ☀️ 를 누르면 여기서 고른 톤으로 돌아옵니다.</p>"""
assert old_note in html
html = html.replace(old_note, new_note, 1)

SRC.write_text(html, encoding="utf-8")
print("night patch ok", len(html))
