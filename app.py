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
        return json.loads(base64.b64decode(j['content']).decode('utf-8')), j['sha']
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
*{box-sizing:border-box}body{margin:0;font-family:system-ui,-apple-system,sans-serif;background:#1e1e2e;color:#f8f8f2;display:flex;height:100dvh;padding:env(safe-area-inset-top) 0 env(safe-area-inset-bottom)}
#login{margin:auto;background:#282a36;padding:22px;border-radius:16px;width:90%;max-width:320px;display:flex;flex-direction:column;gap:10px}
input,button{padding:12px;border-radius:10px;border:none;font-size:16px}input{background:#44475a;color:#fff;outline:none}button{background:#50fa7b;color:#1e1e2e;font-weight:bold;cursor:pointer}
.acc-row{display:flex;gap:6px}.acc-btn{flex:1;background:#44475a;color:#fff;text-align:left}.del-btn{background:#ff5555;color:#fff;padding:12px 14px}
#app{display:none;width:100%;height:100%;flex-direction:row}#side{width:220px;background:#282a36;padding:10px;display:flex;flex-direction:column;gap:8px;border-right:1px solid #44475a}
#clist{display:flex;flex-direction:column;gap:6px;overflow-y:auto}#main{flex:1;display:flex;flex-direction:column;min-width:0}
#hdr{background:#282a36;padding:12px;font-weight:bold;text-align:center;border-bottom:1px solid #44475a}#chat{flex:1;padding:12px;overflow-y:auto;display:flex;flex-direction:column;gap:8px}
.date-sep{align-self:center;color:#a6adc8;font-size:13px;margin:8px 0 4px}.msg{background:#44475a;padding:8px 12px;border-radius:14px;max-width:82%;word-wrap:break-word;font-size:15px;align-self:flex-start}
.me{background:#bd93f9;color:#1e1e2e;align-self:flex-end}.msg img,.msg video{max-width:100%;max-height:260px;border-radius:10px;display:block;margin-top:4px}
.tm{font-size:11px;opacity:0.7;margin-left:8px;white-space:nowrap;float:right;margin-top:4px}#bar{display:flex;padding:8px 10px;background:#282a36;gap:8px;align-items:center}#bar input[type=text]{flex:1;min-width:0}
.cbtn{background:#44475a;color:#fff;text-align:left;padding:10px 12px;white-space:nowrap}.cbtn.act{background:#bd93f9;color:#1e1e2e}
@media(max-width:650px){#app{flex-direction:column}#side{width:100%;border-right:none;border-bottom:1px solid #44475a}#clist{flex-direction:row;overflow-x:auto}}
</style></head><body>
<div id="login"><h2 style="margin:0;text-align:center">🚙 Мой Мессенджер</h2><div id="saved" style="display:flex;flex-direction:column;gap:6px"></div>
<div id="form" style="display:flex;flex-direction:column;gap:10px"><input id="u" placeholder="Ник или номер"><input id="p" type="password" placeholder="Пароль" onkeydown="if(event.key==='Enter')auth()"><button id="lbtn" onclick="auth()">Войти / Создать</button></div>
<button id="show_form_btn" style="display:none;background:#6272a4;color:#fff" onclick="toggleForm(true)">+ Добавить аккаунт</button></div>
<div id="app"><div id="side"><div style="display:flex;justify-content:space-between;align-items:center;gap:4px"><span id="me_lbl" style="color:#50fa7b;font-weight:bold;overflow:hidden;text-overflow:ellipsis"></span>
<div style="display:flex;gap:4px"><button style="background:#6272a4;color:#fff;padding:6px 10px" onclick="addC()">+</button><button style="background:#ff5555;color:#fff;padding:6px 10px" onclick="logout()">Выйти</button></div></div>
<div id="clist"></div></div><div id="main"><div id="hdr">Выбери контакт</div><div id="chat"></div>
<div id="bar"><input type="file" id="med" accept="image/*,video/*" style="display:none" onchange="sendMedia(this)"><button style="background:#6272a4;color:#fff;padding:10px 12px" onclick="if(!peer)return alert('Выбери контакт');document.getElementById('med').click()">📎</button>
<input type="text" id="txt" placeholder="Сообщение..." onkeydown="if(event.key==='Enter')send()"><button onclick="send()">➤</button></div></div></div>
<script>
let u='',p='',peer='',contacts=[],lastLen=-1,timer=null,accs=JSON.parse(localStorage.getItem('saved_accs')||'[]');
const saveAccs=()=>localStorage.setItem('saved_accs',JSON.stringify(accs)),key=()=>'contacts_'+u.toLowerCase(),saveC=()=>localStorage.setItem(key(),JSON.stringify(contacts));
const months=['января','февраля','марта','апреля','мая','июня','июля','августа','сентября','октября','ноября','декабря'];
async function api(d){
  let r=await fetch('/api',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(d)});
  let txt=await r.text();
  try{return JSON.parse(txt)}catch(e){throw new Error('Ошибка сервера ('+r.status+'): '+txt.slice(0,120))}
}
function fmtDate(dt){let y=dt.getFullYear(),cy=(new Date()).getFullYear();return '- '+dt.getDate()+' '+months[dt.getMonth()]+(y!==cy?' '+y:'')+' -'}
function fmtTime(dt){return String(dt.getHours()).padStart(2,'0')+':'+String(dt.getMinutes()).padStart(2,'0')}
function toggleForm(s){document.getElementById('form').style.display=s?'flex':'none';document.getElementById('show_form_btn').style.display=s?'none':'block'}
function renderLogin(auto){
  let box=document.getElementById('saved');box.innerHTML='';if(auto&&accs.length===1)return loginWith(accs[0].u,accs[0].p,true);
  if(accs.length>0){accs.forEach((a,i)=>{let row=document.createElement('div');row.className='acc-row';let b=document.createElement('button');b.className='acc-btn';b.textContent='👤 '+a.u;b.onclick=()=>loginWith(a.u,a.p,false);let del=document.createElement('button');del.className='del-btn';del.textContent='✕';del.onclick=()=>{accs.splice(i,1);saveAccs();renderLogin(false)};row.append(b,del);box.appendChild(row)});toggleForm(false)}else toggleForm(true)
}
async function auth(){let un=document.getElementById('u').value.trim(),pw=document.getElementById('p').value.trim();if(!un||!pw)return alert('Введи ник и пароль');await loginWith(un,pw,false)}
async function loginWith(un,pw,silent){
  let btn=document.getElementById('lbtn');if(btn)btn.textContent='Вход...';
  try{
    let payload={a:'auth',u:un,p:pw};
    let res=await api(payload);
    if(btn)btn.textContent='Войти / Создать';
    if(!res.ok){if(!silent)alert(res.info||'Ошибка входа');renderLogin(false);return}
    u=un;p=pw;peer='';lastLen=-1;let idx=accs.findIndex(x=>x.u===un);if(idx>=0)accs[idx].p=pw;else accs.push({u:un,p:pw});saveAccs();
    contacts=JSON.parse(localStorage.getItem(key())||'[]');document.getElementById('login').style.display='none';document.getElementById('app').style.display='flex';
    document.getElementById('me_lbl').textContent='👤 '+u;document.getElementById('hdr').textContent='Выбери контакт';document.getElementById('chat').innerHTML='';drawC();load();if(timer)clearInterval(timer);timer=setInterval(load,2000);
  }catch(err){if(btn)btn.textContent='Войти / Создать';alert(err.message);renderLogin(false)}
}
function logout(){if(timer)clearInterval(timer);u='';p='';peer='';document.getElementById('app').style.display='none';document.getElementById('login').style.display='flex';renderLogin(false)}
function drawC(){let box=document.getElementById('clist');box.innerHTML='';contacts.forEach(c=>{let b=document.createElement('button');b.className='cbtn'+(c===peer?' act':'');b.textContent=c;b.onclick=()=>openC(c);box.appendChild(b)})}
function addC(){let c=prompt('Ник или номер собеседника:');if(!c||!c.trim())return;c=c.trim();if(c===u)return alert('Нельзя добавить самого себя');if(!contacts.includes(c)){contacts.push(c);saveC();drawC()}openC(c)}
function openC(c){peer=c;lastLen=-1;document.getElementById('hdr').textContent='Чат с: '+c;drawC();load()}
function sendMedia(inp){
  let f=inp.files[0];inp.value='';if(!f||!peer)return;
  if(f.type.startsWith('image/')){
    document.getElementById('hdr').textContent='Отправка фото...';
    let rd=new FileReader();rd.onload=e=>{let img=new Image();img.onload=()=>{let c=document.createElement('canvas'),max=800,sc=Math.min(1,max/img.width);c.width=img.width*sc;c.height=img.height*sc;c.getContext('2d').drawImage(img,0,0,c.width,c.height);let d={a:'send',u:u,p:p,peer:peer,txt:c.toDataURL('image/jpeg',0.75)};api(d).then(()=>{document.getElementById('hdr').textContent='Чат с: '+peer;load()}).catch(err=>alert(err.message))};img.src=e.target.result};rd.readAsDataURL(f);
  }else if(f.type.startsWith('video/')){
    if(f.size>12*1024*1024)return alert('Видео слишком большое (макс. 12 МБ)');
    document.getElementById('hdr').textContent='Отправка видео...';
    let rd=new FileReader();rd.onload=e=>{let d={a:'send',u:u,p:p,peer:peer,txt:e.target.result};api(d).then(()=>{document.getElementById('hdr').textContent='Чат с: '+peer;load()}).catch(err=>alert(err.message))};rd.readAsDataURL(f);
  }
}
async function load(){
  if(!u)return;let q={a:'sync',u:u,p:p,peer:peer};let res=await api(q);let ch=false;res.peers.forEach(s=>{if(s!==u&&!contacts.includes(s)){contacts.push(s);ch=true}});if(ch){saveC();drawC()}
  if(!peer||res.msgs.length===lastLen)return;lastLen=res.msgs.length;let box=document.getElementById('chat');box.innerHTML='';let prev='';
  res.msgs.forEach(m=>{
    if(m[2]){let dt=new Date(m[2]*1000),dk=dt.getFullYear()+'-'+dt.getMonth()+'-'+dt.getDate();if(dk!==prev){prev=dk;let sep=document.createElement('div');sep.className='date-sep';sep.textContent=fmtDate(dt);box.appendChild(sep)}}
    let d=document.createElement('div');d.className='msg'+(m[0]===u?' me':'');
    if(m[1].startsWith('data:image/')){let nm=document.createElement('div');nm.textContent=m[0]+':';let im=document.createElement('img');im.src=m[1];d.append(nm,im)}
    else if(m[1].startsWith('data:video/')){let nm=document.createElement('div');nm.textContent=m[0]+':';let vd=document.createElement('video');vd.src=m[1];vd.controls=true;vd.playsInline=true;d.append(nm,vd)}
    else{let ts=document.createElement('span');ts.textContent=m[0]+': '+m[1];d.appendChild(ts)}
    if(m[2]){let tm=document.createElement('span');tm.className='tm';tm.textContent=fmtTime(new Date(m[2]*1000));d.appendChild(tm)}
    box.appendChild(d);
  });box.scrollTop=box.scrollHeight;
}
async function send(){let inp=document.getElementById('txt'),txt=inp.value.trim();if(!peer||!txt)return;inp.value='';let d={a:'send',u:u,p:p,peer:peer,txt:txt};await api(d);load()}
renderLogin(true);
</script></body></html>"""

@app.route('/')
def index():
    return HTML

@app.route('/api', methods=['POST'])
def api():
    try:
        m = request.get_json(force=True)
        db, sha = load_db()
        act = m.get('a')
        u = m.get('u', '')
        out = {'ok': False}
        if act == 'auth':
            pw = h_pwd(m['p'])
            if u not in db['users']:
                db['users'][u] = pw
                save_db(db, sha)
                out = {'ok': True}
            elif db['users'][u] == pw:
                out = {'ok': True}
            else:
                out = {'ok': False, 'info': 'Неверный пароль!'}
        elif u in db['users'] and db['users'][u] == h_pwd(m.get('p', '')):
            if act == 'send' and m.get('txt', '').strip():
                db['msgs'].append([u, m['peer'], m['txt'].strip(), int(time.time())])
                save_db(db, sha)
                out = {'ok': True}
            elif act == 'sync':
                p = m.get('peer')
                msgs = [[x[0], x[2], x[3] if len(x)>3 else 0] for x in db['msgs'] if (x[0]==u and x[1]==p) or (x[0]==p and x[1]==u)] if p else []
                peers = list({x[0] for x in db['msgs'] if x[1]==u} | {x[1] for x in db['msgs'] if x[0]==u})
                out = {'ok': True, 'msgs': msgs, 'peers': peers}
        return jsonify(out)
    except Exception as e:
        return jsonify({'ok': False, 'info': str(e)})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 10000)))
