import json, hashlib, os, base64, requests, time
from flask import Flask, request, jsonify

app = Flask(__name__)
TOKEN = os.environ.get('GH_TOKEN')
REPO = os.environ.get('GH_REPO')
API_URL = chr(104)+chr(116)+chr(116)+chr(112)+chr(115)+"://"+chr(97)+chr(112)+chr(105)+"."+chr(103)+chr(105)+chr(116)+chr(104)+chr(117)+chr(98)+"."+chr(99)+chr(111)+chr(109)+"/repos/"+str(REPO)+"/contents/db.json"
HEADERS = {"Authorization": f"Bearer {TOKEN}", "Accept": "application/vnd.github+json"}

def h_pwd(p):
    return hashlib.sha256(p.encode()).hexdigest()

def load_db():
    r = requests.get(API_URL, headers=HEADERS)
    if r.status_code == 200:
        j = r.json()
        raw = base64.b64decode(j['content']).decode('utf-8').strip() if j.get('content') else requests.get(j['download_url'], headers=HEADERS).text.strip()
        return (json.loads(raw, strict=False) if raw else {'users': {}, 'msgs': []}), j['sha']
    if r.status_code == 404:
        return {'users': {}, 'msgs': []}, None
    raise Exception(f"GitHub error {r.status_code}: {r.text}")

def save_db(data, sha):
    content = base64.b64encode(json.dumps(data, ensure_ascii=False).encode('utf-8')).decode('utf-8')
    payload = {"message": "upd", "content": content}
    if sha:
        payload["sha"] = sha
    r = requests.put(API_URL, headers=HEADERS, json=payload)
    if r.status_code not in (200, 201):
        raise Exception(f"Save error {r.status_code}: {r.text}")

HTML = """<!DOCTYPE html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,viewport-fit=cover"><title>Мой Мессенджер</title><style>
*{box-sizing:border-box;font-family:'Georgia','Times New Roman',serif;font-style:italic}
body{margin:0;background:#1e1e2e;color:#f8f8f2;display:flex;height:100dvh;padding:env(safe-area-inset-top) 0 env(safe-area-inset-bottom)}
#login{margin:auto;background:#282a36;padding:24px;border-radius:18px;width:90%;max-width:320px;display:flex;flex-direction:column;gap:10px}
input,button{padding:12px;border-radius:12px;border:none;font-size:16px}input{background:#44475a;color:#fff;outline:none}button{background:#50fa7b;color:#1e1e2e;font-weight:700;cursor:pointer}
.acc-row{display:flex;gap:6px}.acc-btn{flex:1;background:#44475a;color:#fff;text-align:left}.del-btn{background:#ff5555;color:#fff;padding:12px 14px}
#app{display:none;width:100%;height:100%;flex-direction:row}#side{width:220px;background:#282a36;padding:10px;display:flex;flex-direction:column;gap:8px;border-right:1px solid #44475a}
#clist{display:flex;flex-direction:column;gap:6px;overflow-y:auto}#main{flex:1;display:flex;flex-direction:column;min-width:0;position:relative}
#hdr{background:#282a36;padding:10px 14px;font-weight:700;display:flex;justify-content:space-between;align-items:center;border-bottom:1px solid #44475a}
#info_btn{background:#44475a;color:#fff;padding:6px 12px;font-size:15px}#info_btn.on{background:#50fa7b;color:#1e1e2e}
#chat{flex:1;padding:12px;overflow-y:auto;display:flex;flex-direction:column;gap:8px}
.date-sep{align-self:center;color:#a6adc8;font-size:13px;margin:8px 0 4px}.msg{background:#44475a;padding:9px 13px;border-radius:16px;max-width:82%;word-wrap:break-word;font-size:15px;align-self:flex-start}
.me{background:#bd93f9;color:#1e1e2e;align-self:flex-end}.insp .msg{cursor:pointer;outline:1px dashed rgba(255,255,255,0.35)}
.tm{font-size:11px;opacity:0.7;margin-left:8px;white-space:nowrap;float:right;margin-top:4px}#bar{display:flex;padding:8px 10px;background:#282a36;gap:8px;align-items:center}#bar input[type=text]{flex:1;min-width:0}
.cbtn{background:#44475a;color:#fff;text-align:left;padding:10px 12px;white-space:nowrap}.cbtn.act{background:#bd93f9;color:#1e1e2e}
#drawer{display:none;position:absolute;top:52px;right:0;bottom:56px;width:240px;max-width:80%;background:#282a36;border-left:1px solid #44475a;padding:16px;flex-direction:column;gap:12px;z-index:10;box-shadow:-4px 0 16px rgba(0,0,0,0.4)}
.d-lbl{font-size:12px;color:#8be9fd}.d-val{font-size:15px;color:#f8f8f2;margin-top:2px}
@media(max-width:650px){#app{flex-direction:column}#side{width:100%;border-right:none;border-bottom:1px solid #44475a}#clist{flex-direction:row;overflow-x:auto}}
</style></head><body>
<div id="login"><h2 style="margin:0;text-align:center">🚙 Мой Мессенджер</h2><div id="saved" style="display:flex;flex-direction:column;gap:6px"></div>
<div id="form" style="display:flex;flex-direction:column;gap:10px"><input id="u" placeholder="Ник или номер"><input id="p" type="password" placeholder="Пароль" onkeydown="if(event.key==='Enter')auth()"><button id="lbtn" onclick="auth()">Войти / Создать</button></div>
<button id="show_form_btn" style="display:none;background:#6272a4;color:#fff" onclick="toggleForm(true)">+ Добавить аккаунт</button></div>
<div id="app"><div id="side"><div style="display:flex;justify-content:space-between;align-items:center;gap:4px"><span id="me_lbl" style="color:#50fa7b;font-weight:700;overflow:hidden;text-overflow:ellipsis"></span>
<div style="display:flex;gap:4px"><button style="background:#6272a4;color:#fff;padding:6px 10px" onclick="addC()">+</button><button style="background:#ff5555;color:#fff;padding:6px 10px" onclick="logout()">Выйти</button></div></div>
<div id="clist"></div></div><div id="main"><div id="hdr"><span id="hdr_txt">Выбери контакт</span><button id="info_btn" onclick="toggleInsp()">ⓘ</button></div><div id="chat"></div>
<div id="drawer"><div style="display:flex;justify-content:space-between;align-items:center"><b style="color:#50fa7b">Инфо о сообщении</b><button style="background:#ff5555;color:#fff;padding:4px 9px" onclick="closeDrawer()">✕</button></div><div id="d_body" style="display:flex;flex-direction:column;gap:10px"></div></div>
<div id="bar"><button style="background:#6272a4;color:#fff;padding:10px 12px" onclick="alert('функция пока-что не доступна, все еще в разработке...')">📎</button>
<input type="text" id="txt" placeholder="Сообщение..." onkeydown="if(event.key==='Enter')send()"><button onclick="send()">➤</button></div></div></div>
<script>
let u='',p='',peer='',contacts=[],lastHash='',timer=null,insp=false,accs=JSON.parse(localStorage.getItem('saved_accs')||'[]');
const saveAccs=()=>localStorage.setItem('saved_accs',JSON.stringify(accs)),key=()=>'contacts_'+u.toLowerCase(),saveC=()=>localStorage.setItem(key(),JSON.stringify(contacts));
const months=['января','февраля','марта','апреля','мая','июня','июля','августа','сентября','октября','ноября','декабря'];
async function api(d){
  let r=await fetch('/api',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(d)});
  let txt=await r.text();try{return JSON.parse(txt)}catch(e){throw new Error('Ошибка сервера ('+r.status+')')}
}
function fmtDate(dt){let y=dt.getFullYear(),cy=(new Date()).getFullYear();return '- '+dt.getDate()+' '+months[dt.getMonth()]+(y!==cy?' '+y:'')+' -'}
function fmtFullDate(ts){let dt=new Date(ts*1000);return dt.getDate()+' '+months[dt.getMonth()]+' '+dt.getFullYear()}
function fmtTime(dt,sec){let s=String(dt.getHours()).padStart(2,'0')+':'+String(dt.getMinutes()).padStart(2,'0');return sec?s+':'+String(dt.getSeconds()).padStart(2,'0'):s}
function toggleInsp(){insp=!insp;document.getElementById('info_btn').classList.toggle('on',insp);document.getElementById('chat').classList.toggle('insp',insp);if(!insp)closeDrawer()}
function closeDrawer(){document.getElementById('drawer').style.display='none'}
function showMsgInfo(m){
  if(!insp)return;
  let b=document.getElementById('d_body');b.innerHTML='';
  let addRow=(lbl,val)=>{let w=document.createElement('div');let l=document.createElement('div');l.className='d-lbl';l.textContent=lbl;let v=document.createElement('div');v.className='d-val';v.textContent=val;w.append(l,v);b.appendChild(w)};
  addRow('Дата отправки:',m[2]?fmtFullDate(m[2]):'Неизвестно');
  addRow('Точное время отправки:',m[2]?fmtTime(new Date(m[2]*1000),true):'Неизвестно');
  let readLbl=(m[0]===u)?'Прочитано собеседником:':'Прочитано вами:';
  let readVal=m[3]?(fmtFullDate(m[3])+' в '+fmtTime(new Date(m[3]*1000),true)):'Не прочитано';
  addRow(readLbl,readVal);
  document.getElementById('drawer').style.display='flex';
}
function toggleForm(s){document.getElementById('form').style.display=s?'flex':'none';document.getElementById('show_form_btn').style.display=s?'none':'block'}
function renderLogin(auto){
  let box=document.getElementById('saved');box.innerHTML='';if(auto&&accs.length===1)return loginWith(accs[0].u,accs[0].p,true);
  if(accs.length>0){accs.forEach((a,i)=>{let row=document.createElement('div');row.className='acc-row';let b=document.createElement('button');b.className='acc-btn';b.textContent='👤 '+a.u;b.onclick=()=>loginWith(a.u,a.p,false);let del=document.createElement('button');del.className='del-btn';del.textContent='✕';del.onclick=()=>{accs.splice(i,1);saveAccs();renderLogin(false)};row.append(b,del);box.appendChild(row)});toggleForm(false)}else toggleForm(true)
}
async function auth(){let un=document.getElementById('u').value.trim(),pw=document.getElementById('p').value.trim();if(!un||!pw)return alert('Введи ник и пароль');await loginWith(un,pw,false)}
async function loginWith(un,pw,silent){
  let btn=document.getElementById('lbtn');if(btn)btn.textContent='Вход...';
  try{
    let res=await api({a:'auth',u:un,p:pw});if(btn)btn.textContent='Войти / Создать';
    if(!res.ok){if(!silent)alert(res.info||'Ошибка входа');renderLogin(false);return}
    u=un;p=pw;peer='';lastHash='';let idx=accs.findIndex(x=>x.u===un);if(idx>=0)accs[idx].p=pw;else accs.push({u:un,p:pw});saveAccs();
    contacts=JSON.parse(localStorage.getItem(key())||'[]');document.getElementById('login').style.display='none';document.getElementById('app').style.display='flex';
    document.getElementById('me_lbl').textContent='👤 '+u;document.getElementById('hdr_txt').textContent='Выбери контакт';document.getElementById('chat').innerHTML='';closeDrawer();drawC();load();if(timer)clearInterval(timer);timer=setInterval(load,2000)
  }catch(err){if(btn)btn.textContent='Войти / Создать';alert(err.message);renderLogin(false)}
}
function logout(){if(timer)clearInterval(timer);u='';p='';peer='';closeDrawer();document.getElementById('app').style.display='none';document.getElementById('login').style.display='flex';renderLogin(false)}
function drawC(){let box=document.getElementById('clist');box.innerHTML='';contacts.forEach(c=>{let b=document.createElement('button');b.className='cbtn'+(c===peer?' act':'');b.textContent=c;b.onclick=()=>openC(c);box.appendChild(b)})}
function addC(){let c=prompt('Ник или номер собеседника:');if(!c||!c.trim())return;c=c.trim();if(c===u)return alert('Нельзя добавить самого себя');if(!contacts.includes(c)){contacts.push(c);saveC();drawC()}openC(c)}
function openC(c){peer=c;lastHash='';document.getElementById('hdr_txt').textContent='Чат с: '+c;closeDrawer();drawC();load()}
async function load(){
  if(!u)return;let res=await api({a:'sync',u:u,p:p,peer:peer,seen:!document.hidden});let ch=false;res.peers.forEach(s=>{if(s!==u&&!contacts.includes(s)){contacts.push(s);ch=true}});if(ch){saveC();drawC()}
  let h=JSON.stringify(res.msgs);if(!peer||h===lastHash)return;lastHash=h;let box=document.getElementById('chat');box.innerHTML='';let prev='';
  res.msgs.forEach(m=>{
    if(m[2]){let dt=new Date(m[2]*1000),dk=dt.getFullYear()+'-'+dt.getMonth()+'-'+dt.getDate();if(dk!==prev){prev=dk;let sep=document.createElement('div');sep.className='date-sep';sep.textContent=fmtDate(dt);box.appendChild(sep)}}
    let d=document.createElement('div');d.className='msg'+(m[0]===u?' me':'');d.onclick=()=>showMsgInfo(m);
    let ts=document.createElement('span');ts.textContent=m[1];d.appendChild(ts);
    if(m[2]){let tm=document.createElement('span');tm.className='tm';tm.textContent=fmtTime(new Date(m[2]*1000),false);d.appendChild(tm)}
    box.appendChild(d);
  });box.scrollTop=box.scrollHeight;
}
async function send(){let inp=document.getElementById('txt'),txt=inp.value.trim();if(!peer||!txt)return;inp.value='';await api({a:'send',u:u,p:p,peer:peer,txt:txt});load()}
document.addEventListener('visibilitychange',()=>{if(!document.hidden&&u&&peer)load()});
renderLogin(true);
</script></body></html>"""

@app.route('/')
def index():
    return HTML

@app.route('/api', methods=['POST'])
def api():
    try:
        m = request.get_json(force=True); db, sha = load_db(); act = m.get('a'); u = m.get('u', ''); out = {'ok': False}
        if act == 'auth':
            pw = h_pwd(m['p'])
            if u not in db['users']: db['users'][u] = pw; save_db(db, sha); out = {'ok': True}
            elif db['users'][u] == pw: out = {'ok': True}
            else: out = {'ok': False, 'info': 'Неверный пароль!'}
        elif u in db['users'] and db['users'][u] == h_pwd(m.get('p', '')):
            if act == 'send' and m.get('txt', '').strip():
                db['msgs'].append([u, m['peer'], m['txt'].strip(), int(time.time()), 0]); save_db(db, sha); out = {'ok': True}
            elif act == 'sync':
                p = m.get('peer'); changed = False; now = int(time.time())
                for x in db['msgs']:
                    if p and m.get('seen') and x[0] == p and x[1] == u:
                        if len(x) == 3: x.extend([0, now]); changed = True
                        elif len(x) >= 5 and not x[4]: x[4] = now; changed = True
                if changed: save_db(db, sha)
                msgs = [[x[0], x[2], x[3] if len(x)>3 else 0, x[4] if len(x)>4 else 0] for x in db['msgs'] if (x[0]==u and x[1]==p) or (x[0]==p and x[1]==u)] if p else []
                peers = list({x[0] for x in db['msgs'] if x[1]==u} | {x[1] for x in db['msgs'] if x[0]==u})
                out = {'ok': True, 'msgs': msgs, 'peers': peers}
        return jsonify(out)
    except Exception as e:
        return jsonify({'ok': False, 'info': str(e)})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 10000)))
