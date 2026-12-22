import sqlite3, hashlib, os
from flask import Flask, request, jsonify

app = Flask(__name__)
DB = os.path.join(os.path.dirname(__file__), 'chat_history.db')

def h_pwd(p): return hashlib.sha256(p.encode()).hexdigest()

def get_db():
    con = sqlite3.connect(DB)
    con.execute('CREATE TABLE IF NOT EXISTS users (u TEXT PRIMARY KEY, p TEXT)')
    con.execute('CREATE TABLE IF NOT EXISTS msgs (id INTEGER PRIMARY KEY AUTOINCREMENT, s TEXT, r TEXT, t TEXT)')
    return con

HTML = """<!DOCTYPE html><html><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, maximum-scale=1, viewport-fit=cover">
<title>Мой Мессенджер</title><style>
*{box-sizing:border-box} body{margin:0;font-family:system-ui,-apple-system,sans-serif;background:#1e1e2e;color:#f8f8f2;display:flex;height:100dvh;padding:env(safe-area-inset-top) 0 env(safe-area-inset-bottom)}
#login{margin:auto;background:#282a36;padding:22px;border-radius:16px;width:90%;max-width:320px;display:flex;flex-direction:column;gap:10px}
input,button{padding:12px;border-radius:10px;border:none;font-size:16px}
input{background:#44475a;color:#fff;outline:none} button{background:#50fa7b;color:#1e1e2e;font-weight:bold;cursor:pointer}
#app{display:none;width:100%;height:100%;flex-direction:row}
#side{width:220px;background:#282a36;padding:10px;display:flex;flex-direction:column;gap:8px;border-right:1px solid #44475a}
#clist{display:flex;flex-direction:column;gap:6px;overflow-y:auto}
#main{flex:1;display:flex;flex-direction:column;min-width:0}
#hdr{background:#282a36;padding:12px;font-weight:bold;text-align:center;border-bottom:1px solid #44475a}
#chat{flex:1;padding:12px;overflow-y:auto;display:flex;flex-direction:column;gap:8px}
.msg{background:#44475a;padding:10px 14px;border-radius:14px;max-width:82%;word-wrap:break-word;font-size:15px}
.me{background:#bd93f9;color:#1e1e2e;align-self:flex-end}
#emo{display:flex;gap:6px;padding:6px 10px;background:#282a36;overflow-x:auto}
#emo button{padding:6px 10px;background:#44475a;font-size:18px;border-radius:8px}
#bar{display:flex;padding:8px 10px;background:#282a36;gap:8px} #bar input{flex:1;min-width:0}
.cbtn{background:#44475a;color:#fff;text-align:left;padding:10px 12px;white-space:nowrap}
@media(max-width:650px){#app{flex-direction:column}#side{width:100%;border-right:none;border-bottom:1px solid #44475a}#clist{flex-direction:row;overflow-x:auto}}
</style></head><body>
<div id="login"><h2 style="margin:0;text-align:center">🚙 Мой Мессенджер</h2>
<input id="u" placeholder="Ник или номер"><input id="p" type="password" placeholder="Пароль">
<button onclick="auth()">Войти / Создать</button></div>
<div id="app"><div id="side"><div style="display:flex;justify-content:space-between;align-items:center">
<span id="me_lbl" style="color:#50fa7b;font-weight:bold"></span>
<button style="background:#6272a4;color:#fff;padding:8px 12px" onclick="addC()">+ Контакт</button></div>
<div id="clist"></div></div><div id="main"><div id="hdr">Выбери контакт</div><div id="chat"></div>
<div id="emo"><button onclick="addE('🚙')">🚙</button><button onclick="addE('😂')">😂</button><button onclick="addE('👍')">👍</button><button onclick="addE('🔥')">🔥</button><button onclick="addE('❤️')">❤️</button><button onclick="addE('😎')">😎</button></div>
<div id="bar"><input id="txt" placeholder="Сообщение..."><button onclick="send()">➤</button></div></div></div>
<script>
let u='', p='', peer='', contacts=JSON.parse(localStorage.getItem('contacts')||'[]');
async function api(d){let r=await fetch('/api',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(d)});return r.json()}
async function auth(){
  u=document.getElementById('u').value.trim(); p=document.getElementById('p').value.trim();
  if(!u||!p)return alert('Введи ник и пароль');
  let res=await api({a:'auth',u,p}); if(!res.ok)return alert(res.info);
  document.getElementById('login').style.display='none'; document.getElementById('app').style.display='flex';
  document.getElementById('me_lbl').innerText='👤 '+u; drawC(); setInterval(load, 1500);
}
function drawC(){
  let box=document.getElementById('clist'); box.innerHTML='';
  contacts.forEach(c=>{let b=document.createElement('button');b.className='cbtn';b.innerText=c;b.onclick=()=>openC(c);box.appendChild(b)});
}
function addC(){
  let c=prompt('Ник или номер собеседника:'); if(!c||!c.trim())return; c=c.trim();
  if(!contacts.includes(c)){contacts.push(c);localStorage.setItem('contacts',JSON.stringify(contacts));drawC()} openC(c);
}
function openC(c){peer=c;document.getElementById('hdr').innerText='Чат с: '+c;load()}
function addE(e){document.getElementById('txt').value+=e}
async function load(){
  if(!u)return; let res=await api({a:'sync',u,p,peer});
  res.senders.forEach(s=>{if(!contacts.includes(s)){contacts.push(s);localStorage.setItem('contacts',JSON.stringify(contacts));drawC()}});
  if(!peer)return; let box=document.getElementById('chat');
  let html=res.msgs.map(m=>`<div class="msg${m[0]===u?' me':''}">${m[0]}: ${m[1]}</div>`).join('');
  if(box.innerHTML!==html){box.innerHTML=html;box.scrollTop=box.scrollHeight}
}
async function send(){
  let inp=document.getElementById('txt'), txt=inp.value.trim(); if(!peer||!txt)return;
  inp.value=''; await api({a:'send',u,p,peer,txt}); load();
}
</script></body></html>"""

@app.route('/')
def index(): return HTML

@app.route('/api', methods=['POST'])
def api():
    m = request.get_json(force=True)
    con = get_db(); act = m.get('a'); out = {'ok': False}
    row = con.execute('SELECT p FROM users WHERE u=?', (m.get('u'),)).fetchone()
    if act == 'auth':
        pw = h_pwd(m['p'])
        if not row: con.execute('INSERT INTO users VALUES (?,?)', (m['u'], pw)); con.commit(); out = {'ok': True}
        elif row[0] == pw: out = {'ok': True}
        else: out = {'ok': False, 'info': 'Неверный пароль!'}
    elif row and row[0] == h_pwd(m.get('p', '')):
        if act == 'send':
            con.execute('INSERT INTO msgs (s, r, t) VALUES (?,?,?)', (m['u'], m['peer'], m['txt'])); con.commit(); out = {'ok': True}
        elif act == 'sync':
            msgs = con.execute('SELECT s, t FROM msgs WHERE (s=? AND r=?) OR (s=? AND r=?) ORDER BY id', (m['u'], m['peer'], m['peer'], m['u'])).fetchall() if m.get('peer') else []
            senders = [r[0] for r in con.execute('SELECT DISTINCT s FROM msgs WHERE r=?', (m['u'],)).fetchall()]
            out = {'ok': True, 'msgs': msgs, 'senders': senders}
    con.close()
    return jsonify(out)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 10000)))
