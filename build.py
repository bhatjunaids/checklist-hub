#!/usr/bin/env python3
"""Build index.html = Gunvatta + Balvatika (src/upspmu-base.html, maintained here) +
the Inspection tab (inspection.py). After editing either, run:  python3 build.py
"""
import re, pathlib
import inspection as I

ROOT = pathlib.Path(__file__).parent
BASE = (ROOT / "src" / "upspmu-base.html").read_text(encoding="utf-8")

ROUTER_OLD = re.search(r"<script>\n\(function\(\)\{\n  function show\(a, keepScroll\).*?</script>", BASE, re.S).group(0)
ROUTER_NEW = """<script>
(function(){
  var APPS={g:'gunvatta',b:'balvatika',i:'inspection'};
  function show(a, keepScroll){
    Object.keys(APPS).forEach(function(k){ document.getElementById('app-'+k).hidden = a!==k; });
    document.querySelectorAll('.switch button').forEach(function(b){ b.classList.toggle('on', b.dataset.app===a); });
    if(!keepScroll) window.scrollTo(0,0);
  }
  document.querySelectorAll('.switch button').forEach(function(b){ b.addEventListener('click', function(){ show(b.dataset.app); history.replaceState(null,'', '#'+APPS[b.dataset.app]); }); });
  function route(){
    var h = location.hash.slice(1);
    for (var k in APPS) if (APPS[k]===h) { show(k); return; }
    var el = h && document.getElementById(h);
    if (el) { for (var k2 in APPS) if (document.getElementById('app-'+k2).contains(el)) { show(k2, true); el.scrollIntoView(); return; } }
  }
  window.addEventListener('hashchange', route); route();
})();
</script>"""

out = BASE
out = out.replace("<title>NBMC Checklist Logic</title>", "<title>SPMU Checklist Hub</title>")
out = out.replace("family=Cabin:wght@400;600;700&family=Gelasio:wght@400;600&display=swap",
                  "family=Cabin:wght@400;600;700&family=Gelasio:wght@400;600&family=Noto+Sans+Devanagari:wght@400;600&display=swap")
out = out.replace("</style></head>", I.CSS + "</style></head>", 1)
out = out.replace('<span class="lbl">NBMC checklist logic</span>', '<span class="lbl">SPMU checklist hub</span>')
out = out.replace('<button data-app="b">Balvatika · FFB and operational</button>',
                  '<button data-app="b">Balvatika · FFB and operational</button><button data-app="i">Inspection · school nirikshan</button>')
out = out.replace(ROUTER_OLD, I.JS + ROUTER_NEW)
# insert app-i after app-b (just before the first <script> that follows the apps)
idx = out.index("<script>\n(function(){\n  var f=document.getElementById('filters')")
out = out[:idx] + I.APP + out[idx:]
for must in ['data-app="i"', 'id="app-i"', "APPS={g:"]:
    assert must in out, must
(ROOT / "index.html").write_text(out, encoding="utf-8")
print(f"index.html written · {I.N_NUM} questions · {I.N_COND} conditional · {I.N_PHOTO} photo · {I.N_HL} highlighted · {I.N_IND} indicators")
