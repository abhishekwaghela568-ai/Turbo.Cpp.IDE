from flask import Flask, request, jsonify, Response
from flask_cors import CORS
import requests, os

app = Flask(__name__)
CORS(app)

HTML = """<!DOCTYPE html>
<html lang=en><head><meta charset=UTF-8>
<meta name=viewport content='width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no'>
<title>Turbo C++ Cloud</title>
<style>
*{box-sizing:border-box;margin:0;padding:0;font-family:'Courier New',monospace;user-select:none}
body{background:#0000AA;color:#fff;height:100dvh;display:flex;flex-direction:column;overflow:hidden}
.menu-bar{background:#AAA;color:#000;display:flex;flex-wrap:wrap;padding:2px 6px;font-weight:bold;font-size:14px;z-index:100}
.menu-item{padding:2px 8px;cursor:pointer;position:relative}
.menu-item:hover,.menu-item.active{background:#00AA00;color:#000}
.hotkey{color:#AA0000}
.dropdown{display:none;position:absolute;top:100%;left:0;background:#AAA;border:2px solid #000;box-shadow:6px 6px 0 #000;min-width:180px;z-index:200}
.menu-item.active .dropdown{display:block}
.dropdown div{padding:6px 12px;color:#000;display:flex;justify-content:space-between}
.dropdown div:hover{background:#00AA00}
.editor-wrapper{flex:1;padding:4px;display:flex;flex-direction:column;background:#0000AA}
.window-frame{flex:1;border:3px double #fff;display:flex;flex-direction:column;position:relative}
.window-header{display:flex;justify-content:space-between;padding:0 6px;margin-top:-11px;font-size:13px;font-weight:bold}
.window-header span{background:#0000AA;padding:0 6px}
.close-btn{color:#5F5;cursor:pointer}
#code-editor{flex:1;width:100%;background:#0000AA;color:#FFFF55;border:0;outline:0;resize:none;padding:10px;font-size:15px;line-height:1.4;caret-color:#fff;user-select:text;tab-size:4}
.window-footer{display:flex;justify-content:space-between;padding:0 10px;margin-bottom:-10px;font-size:12px;font-weight:bold}
.window-footer span{background:#0000AA;padding:0 6px}
---
---
#fileList{background:#333;color:#fff;padding:5px;font-size:12px;max-height:120px;overflow-y:auto;display:none;border-top:2px solid #AAA}
#fileList div{padding:3px 6px;cursor:pointer;border-bottom:1px solid #555}
#fileList div:hover{background:#00AA00;color:#000}
.status-bar{background:#AAA;color:#000;padding:4px 8px;font-size:13px;font-weight:bold;display:flex;justify-content:space-between;flex-wrap:wrap;gap:8px}
.status-btn{cursor:pointer}.status-btn:active{background:#00AA00}
.maxed{height:calc(100vh - 70px)!important;max-height:none!important}
.modal-overlay{position:fixed;top:0;left:0;width:100%;height:100%;background:rgba(0,0,0,0.6);display:none;justify-content:center;align-items:center;z-index:999}
.tc-dialog{background:#AAA;border:2px solid #fff;box-shadow:6px 6px 0 #000;min-width:280px;max-width:90%;font-family:'Courier New',monospace}
.tc-header{background:#0000AA;color:#fff;padding:2px 6px;font-weight:bold;display:flex;justify-content:space-between}
.tc-body{padding:15px;text-align:center;color:#000}
.tc-btn{background:#AAA;border:2px outset #fff;padding:2px 15px;cursor:pointer;margin-top:10px;color:#000;font-weight:bold}
.tc-btn:active{border:2px inset #fff}
.out-screen{background:#000;color:#fff;width:85%;height:60%;padding:10px;overflow-y:auto;text-align:left;white-space:pre-wrap;font-size:14px;border:2px solid #fff}
.out-header{background:#AAA;color:#000;padding:2px 6px;font-weight:bold;display:flex;justify-content:space-between}
</style></head><body>
<div class=menu-bar>
<div class=menu-item onclick=toggleMenu(this)><span class=hotkey>F</span>ile
<div class=dropdown><div onclick=newFile()>New</div><div onclick=saveCpp()>Save (.cpp)</div><div onclick=saveLocal()>Save (Browser)</div><div onclick=loadFileList()>Open Saved</div></div></div>
<div class=menu-item onclick=toggleMenu(this)><span class=hotkey>E</span>dit
<div class=dropdown><div onclick=copyCode()>Copy All</div><div onclick=clearEd()>Clear</div></div></div>
<div class=menu-item onclick=runCode()><span class=hotkey>R</span>un</div>
<div class=menu-item onclick=compileCode()><span class=hotkey>C</span>ompile</div>
</div>
<div class=editor-wrapper><div class=window-frame>
<div class=window-header><span class=close-btn onclick=clearEd()>[■]</span><span>NONAME00.CPP</span><span>1=[↑]</span></div>
<textarea id=code-editor spellcheck=false autocapitalize=off autocomplete=off>#include &lt;iostream&gt;
using namespace std;
int main() {
    cout &lt;&lt; "Hello from Cloud Turbo C++!" &lt;&lt; endl;
    return 0;
}</textarea>
<div class=window-footer><span id=cur>1:1</span><span id=stat>Ready</span></div>
</div></div>

---

<div id=fileList></div>
<div class=status-bar><span class=status-btn onclick=clearEd()>F1 Help</span><span class=status-btn onclick=saveCpp()>F2 Save</span><span class=status-btn onclick=saveLocal()>💾 Save</span><span class=status-btn onclick=loadFileList()>📂 Files</span><span class=status-btn onclick=compileCode()>Alt-F9 Compile</span><span class=status-btn onclick=runCode()>Ctrl-F9 Run</span><span class=status-btn onclick=copyCode()>[Copy]</span></div>
<script>
const ed=document.getElementById('code-editor'),cur=document.getElementById('cur'),out=document.getElementById('out'),stat=document.getElementById('stat');
function upd(){const t=ed.value.substring(0,ed.selectionStart).split('\\n');cur.textContent=t.length+':'+(t[t.length-1].length+1)}
ed.addEventListener('keyup',upd);ed.addEventListener('click',upd);
ed.addEventListener('input',()=>{localStorage.setItem('currentCode',ed.value)});
ed.addEventListener('keydown',e=>{if(e.key==='Tab'){e.preventDefault();const s=ed.selectionStart,en=ed.selectionEnd;ed.value=ed.value.substring(0,s)+'    '+ed.value.substring(en);ed.selectionStart=ed.selectionEnd=s+4;upd()}if(e.ctrlKey&&e.key==='F9'){e.preventDefault();runCode()}if(e.altKey&&e.key==='F9'){e.preventDefault();compileCode()}if(e.key==='F2'){e.preventDefault();saveCpp()}});
function toggleMenu(el){const a=el.classList.contains('active');document.querySelectorAll('.menu-item').forEach(m=>m.classList.remove('active'));if(!a)el.classList.add('active')}
document.addEventListener('click',e=>{if(!e.target.closest('.menu-item'))document.querySelectorAll('.menu-item').forEach(m=>m.classList.remove('active'))});


async function compileCode(){
    document.getElementById('compileModal').style.display='flex';
    document.getElementById('compMsg').innerHTML='Main file: NONAME00.CPP<br>Compiling...';
    document.getElementById('compStats').style.display='none';
    document.getElementById('compBtn').style.display='none';
    stat.textContent='Compiling...';
    
    try{
        const r=await fetch('/compile',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({code:ed.value})});
        const d=await r.json();
        
        if(d.error){
            document.getElementById('compMsg').innerHTML='<b style="color:red">Error in NONAME00.CPP</b><br>'+d.output;
            document.getElementById('cErr').textContent='1';
            document.getElementById('compStats').style.display='block';
            document.getElementById('compBtn').style.display='inline-block';
            stat.textContent='Error';
        } else {
            closeCompileModal();
            document.getElementById('outText').textContent=d.output || '(No output)';
            document.getElementById('outputModal').style.display='flex';
            stat.textContent='Success';
        }
    }catch(e){
        document.getElementById('compMsg').innerHTML='Server down.';
        document.getElementById('compBtn').style.display='inline-block';
    }
}

function toggleEditor(){ed.classList.toggle('maxed')}
document.addEventListener('DOMContentLoaded',function(){
  const a=[...document.querySelectorAll('*')].find(e=>e.textContent.trim()==='[↑]'&&!e.children.length);
  if(a){a.style.cursor='pointer';a.onclick=toggleEditor}
});

function closeCompileModal(){document.getElementById('compileModal').style.display='none'}
function closeOutputModal(){document.getElementById('outputModal').style.display='none'}a
function runCode(){compileCode()}


async function copyCode(){try{await navigator.clipboard.writeText(ed.value);alert('Copied!')}catch(e){ed.select();document.execCommand('copy');alert('Copied!')}}
function saveCpp(){const b=new Blob([ed.value],{type:'text/plain'});const a=document.createElement('a');a.href=URL.createObjectURL(b);a.download='NONAME00.cpp';a.click()}
function newFile(){if(ed.value&&!confirm('Purana code save nahi hai. Naya file kholna hai?'))return;ed.value='#include <iostream>\\nusing namespace std;\\n\\nint main() {\\n    \\n    return 0;\\n}';localStorage.setItem('currentCode',ed.value);upd()}
function clearEd(){ed.value='';localStorage.setItem('currentCode',ed.value);upd()}
function saveLocal(){const name=prompt('File ka naam:','mycode.cpp');if(!name)return;const files=JSON.parse(localStorage.getItem('savedFiles')||'{}');files[name]=ed.value;localStorage.setItem('savedFiles',JSON.stringify(files));alert('Saved: '+name);loadFileList()}
function loadFileList(){const files=JSON.parse(localStorage.getItem('savedFiles')||'{}');const el=document.getElementById('fileList');const keys=Object.keys(files);el.innerHTML=keys.length?keys.map(f=>'<div onclick=loadFile(\\''+f+'\\')>'+f+'</div>').join(''):'<div>Koi saved file nahi</div>';el.style.display=el.style.display==='block'?'none':'block'}
function loadFile(name){const files=JSON.parse(localStorage.getItem('savedFiles')||'{}');if(files[name]){ed.value=files[name];localStorage.setItem('currentCode',ed.value);upd();document.getElementById('fileList').style.display='none'}}
window.addEventListener('load',()=>{const saved=localStorage.getItem('currentCode');if(saved)ed.value=saved;upd()});
upd();
</script><div id="compileModal" class="modal-overlay">
    <div class="tc-dialog">
        <div class="tc-header"><span>Compiling</span><span style="cursor:pointer" onclick="closeCompileModal()">[x]</span></div>
        <div class="tc-body">
            <div id="compMsg">Main file: NONAME00.CPP<br>Compiling...</div>
            <div id="compStats" style="margin-top:10px;font-size:12px;text-align:left;display:none">
                Lines compiled: <span id="cLines">0</span><br>Warnings: <span id="cWarn">0</span><br>Errors: <span id="cErr">0</span>
            </div>
            <button id="compBtn" class="tc-btn" style="display:none" onclick="closeCompileModal()">Press any key</button>
        </div>
    </div>
</div>
<div id="outputModal" class="modal-overlay">
    <div class="tc-dialog" style="background:#000;border-color:#fff">
        <div class="out-header"><span>Output</span><span style="cursor:pointer" onclick="closeOutputModal()">[x]</span></div>
        <div class="out-screen" id="outText"></div>
        <div style="padding:5px;text-align:right"><button class="tc-btn" onclick="closeOutputModal()">Close</button></div>
    </div>
</div></body></html>"""

@app.route('/')
def home():
    return Response(HTML, mimetype='text/html')

@app.route('/compile', methods=['POST'])
def compile_code():
    code = request.json.get('code', '')
    try:
        r = requests.post('https://wandbox.org/api/compile.json',
            json={'compiler': 'gcc-13.2.0', 'code': code, 'stdin': ''},
            timeout=30)
        d = r.json()
        out = d.get('program_output', '') + d.get('program_error', '')
        if d.get('status', '0') != '0':
            return jsonify({'output': out or 'Compile failed', 'error': True})
        return jsonify({'output': out, 'error': False})
    except Exception as e:
        return jsonify({'output': 'Server Error: ' + str(e), 'error': True})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 5000)))
