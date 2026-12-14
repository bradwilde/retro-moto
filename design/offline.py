"""Package the official GB Studio web export as a single, network-free player."""
from base64 import b64encode
import json
from pathlib import Path
import sys

root = Path(__file__).resolve().parents[1]
web = Path(sys.argv[1]) if len(sys.argv)>1 else root/'build/web-sound'
out = Path(sys.argv[2]) if len(sys.argv)>2 else root/'build/RetroMoto.html'
config = json.loads((web/'gbstudio.json').read_text())
assert config['project']['name']=='Retro Moto'
html = (web/'index.html').read_text()
js = (web/'js/script.js').read_text()

def patch(source, old, new):
    assert source.count(old)==1, f'Unexpected GB Studio export near {old[:50]}'
    return source.replace(old,new)

def bytes_js(path):
    return "Uint8Array.from(atob('"+b64encode((web/path).read_bytes()).decode()+"'), c => c.charCodeAt(0))"

html = patch(html, '<link rel="stylesheet" href="css/style.css" />',
             '<style>\n'+(web/'css/style.css').read_text()+'\n</style>')
html = patch(html,'<body>', '''<body>
    <div id="storage" role="status" hidden>Saving is unavailable in this browser. Progress lasts for this session.</div>
    <footer><span><b>Enter</b> Start / Pause</span><span><b>Z</b> Ride / OK</span><span><b>X</b> Turbo / Back</span><span><b>↑ ↓</b> Lanes</span><span><b>← →</b> Pitch</span><span><b>Shift</b> Select</span></footer>''')
html = patch(html, '</head>', '''<style>
  body {background:#090d20}
  footer {display:none}
  #storage {position:fixed;top:0;left:0;right:0;padding:5px;text-align:center;background:#ffce2e;color:#090d20;font-size:13px;z-index:10}
  @media (min-width:790px) and (min-height:480px) and (hover:hover) and (pointer:fine) {
    #game {top:14px;height:calc(100% - 68px);align-items:center}
    #game canvas {height:100%;width:100%;min-height:0}
    footer {display:flex;justify-content:center;gap:clamp(14px,2.3vw,38px);position:fixed;bottom:17px;width:100%;color:#e2e5ef;font-size:14px}
    footer b {color:#ffce2e;margin-right:4px}
  }
  </style></head>''')
js = patch(js, '''fetch("gbstudio.json")
  .then((response) => response.json())
  .catch(() => DEFAULT_WEB_CONFIG)''', 'Promise.resolve('+json.dumps(config)+')')
js = patch(js, 'const binjgbPromise = Binjgb();',
           'const binjgbPromise = Binjgb({wasmBinary: '+bytes_js('js/binjgb.wasm')+'});')
js = patch(js, '''let response = await fetch(webConfig.rom);
  let romBuffer = await response.arrayBuffer();''',
           'const romBuffer = '+bytes_js(config['rom'])+'.buffer;')
js = patch(js, 'localStorage.setItem("extram", JSON.stringify(Array.from(extram)));', '''
    try {
      localStorage.setItem("motoretro.sram.v1", JSON.stringify(Array.from(extram)));
    } catch { document.getElementById("storage").hidden = false; }''')
js = patch(js, 'const extRam = new Uint8Array(JSON.parse(localStorage.getItem("extram")));', '''
  let extRam = null;
  try {
    const data = JSON.parse(localStorage.getItem("motoretro.sram.v1"));
    if (Array.isArray(data) && data.length===32768) extRam = new Uint8Array(data);
  } catch { document.getElementById("storage").hidden = false; }
  window.addEventListener("pagehide", () => { if (vm.extRamUpdated) vm.updateExtRam(); });''')
js = patch(js, 'let gamepads = navigator.getGamepads();',
    'let gamepads; try { gamepads = navigator.getGamepads?.() || []; } catch { return; }')
for name in ['binjgb','script','debugger']:
    script = js if name=='script' else (web/('js/'+name+'.js')).read_text()
    assert '</script' not in script.lower()
    html = patch(html,'<script src="js/'+name+'.js"></script>','<script>\n'+script+'\n</script>')
if not html.rstrip().endswith('</html>'):
    html += '\n</html>'
html = patch(html,'</html>', '<!--\n'+(web/'js/README.md').read_text()+'\n-->\n</html>')
assert '<script src=' not in html and 'fetch(webConfig.' not in html and 'url(' not in html
out.write_text(html)
print('Offline package', out.name, out.stat().st_size, 'bytes')
