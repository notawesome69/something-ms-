import json, hashlib, os, base64, requests, time
from flask import Flask, request, jsonify

app = Flask(__name__)
TOKEN = os.environ.get('GH_TOKEN')
REPO = os.environ.get('GH_REPO')
API_URL = chr(104)+chr(116)+chr(116)+chr(112)+chr(115)+"://"+chr(97)+chr(112)+chr(105)+"."+chr(103)+chr(105)+chr(116)+chr(104)+chr(117)+chr(98)+"."+chr(99)+chr(111)+chr(109)+"/repos/"+str(REPO)+"/contents/db.json"
HEADERS = {"Authorization": f"Bearer {TOKEN}", "Accept": "application/vnd.github+json"}
DEV_USER = "закат"

def h_pwd(p):
    return hashlib.sha256(p.encode()).hexdigest()

def get_geo(req):
    ip = (req.headers.get('X-Forwarded-For') or req.remote_addr or '').split(',')[0].strip()
    if not ip or ip.startswith(('127.', '10.', '192.168.')):
        return {'ip': ip or 'unknown', 'loc': 'Локальная сеть'}
    try:
        geo_url = "http://" + "https://ip-api.com" + ip + "?lang=ru&fields=status,country,city"
        r = requests.get(geo_url, timeout=2).json()
        if r.get('status') == 'success':
            loc = ", ".join(x for x in [r.get('country'), r.get('city')] if x)
            return {'ip': ip, 'loc': loc or 'Неизвестно'}
    except Exception:
        pass
    return {'ip': ip, 'loc': 'Не определено'}

def load_db():
    r = requests.get(API_URL, headers=HEADERS)
    if r.status_code == 200:
        j = r.json()
        raw = base64.b64decode(j['content']).decode('utf-8').strip() if j.get('content') else requests.get(j['download_url'], headers=HEADERS).text.strip()
        return (json.loads(raw, strict=False) if raw else {'users': {}, 'msgs': [], 'profiles': {}, 'aliases': {}}), j['sha']
    if r.status_code == 404:
        return {'users': {}, 'msgs': [], 'profiles': {}, 'aliases': {}}, None
    raise Exception(f"GitHub error {r.status_code}: {r.text}")

def save_db(data, sha):
    content = base64.b64encode(json.dumps(data, ensure_ascii=False).encode('utf-8')).decode('utf-8')
    payload = {"message": "upd", "content": content}
    if sha:
        payload["sha"] = sha
    r = requests.put(API_URL, headers=HEADERS, json=payload)
    if r.status_code not in (200, 201):
        raise Exception(f"Save error {r.status_code}: {r.text}")
HTML = """<!DOCTYPE html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,viewport-fit=cover"><title>something-ms-</title><style>
*{box-sizing:border-box;font-family:'Georgia','Times New Roman',serif;font-style:italic}
body{margin:0;background:#1e1e2e;color:#f8f8f2;display:flex;height:100dvh;padding:env(safe-area-inset-top) 0 env(safe-area-inset-bottom)}
#login,.modal-card{margin:auto;background:#282a36;padding:24px;border-radius:18px;width:90%;max-width:350px;display:flex;flex-direction:column;gap:10px;max-height:92dvh;overflow-y:auto}
.overlay{display:none;position:fixed;inset:0;background:rgba(17,17,27,0.92);z-index:50;padding:16px}
input,textarea,button{padding:12px;border-radius:12px;border:none;font-size:16px}input,textarea{background:#44475a;color:#fff;outline:none;resize:none}button{background:#50fa7b;color:#1e1e2e;font-weight:700;cursor:pointer}
.acc-row{display:flex;gap:6px}.acc-btn{flex:1;background:#44475a;color:#fff;text-align:left;display:flex;align-items:center;gap:8px}.del-btn{background:#ff5555;color:#fff;padding:12px 14px}
#app{display:none;width:100%;height:100%;flex-direction:row}#side{width:230px;background:#282a36;padding:10px;display:flex;flex-direction:column;gap:8px;border-right:1px solid #44475a}
#clist{flex:1;display:flex;flex-direction:column;gap:6px;overflow-y:auto}#main{flex:1;display:flex;flex-direction:column;min-width:0;position:relative}
#hdr{background:#282a36;padding:10px 14px;font-weight:700;display:flex;justify-content:space-between;align-items:center;border-bottom:1px solid #44475a}
#hdr_box{display:flex;align-items:center;gap:9px;min-width:0}#hdr_box.clk{cursor:pointer}
#info_btn{background:#44475a;color:#fff;padding:6px 12px;font-size:15px}#info_btn.on{background:#50fa7b;color:#1e1e2e}
#chat{flex:1;padding:12px;overflow-y:auto;display:flex;flex-direction:column;gap:8px}
.date-sep{align-self:center;color:#a6adc8;font-size:13px;margin:8px 0 4px}.msg{background:#44475a;padding:9px 13px;border-radius:16px;max-width:82%;word-wrap:break-word;font-size:15px;align-self:flex-start}
.me{background:#bd93f9;color:#1e1e2e;align-self:flex-end}.insp .msg{cursor:pointer;outline:1px dashed rgba(255,255,255,0.35)}
.tm{font-size:11px;opacity:0.7;margin-left:8px;white-space:nowrap;float:right;margin-top:4px}#bar{display:flex;padding:8px 10px;background:#282a36;gap:8px;align-items:center}#bar input[type=text]{flex:1;min-width:0}
.cbtn{background:#44475a;color:#fff;text-align:left;padding:8px 10px;white-space:nowrap;display:flex;align-items:center;gap:9px;border-radius:12px}
.cbtn.act{background:#bd93f9;color:#1e1e2e}
.av{width:32px;height:32px;border-radius:50%;object-fit:cover;background:#6272a4;color:#fff;display:inline-flex;align-items:center;justify-content:center;font-weight:700;font-size:14px;flex-shrink:0}
.av-lg{width:96px;height:96px;border-radius:50%;object-fit:cover;background:#6272a4;color:#fff;display:flex;align-items:center;justify-content:center;font-weight:700;font-size:36px;margin:0 auto;cursor:pointer;border:2px solid #50fa7b}
.av-xl{width:130px;height:130px;border-radius:50%;object-fit:cover;background:#6272a4;color:#fff;display:flex;align-items:center;justify-content:center;font-weight:700;font-size:44px;margin:0 auto;border:3px solid #bd93f9}
#drawer{display:none;position:absolute;top:52px;right:0;bottom:56px;width:240px;max-width:80%;background:#282a36;border-left:1px solid #44475a;padding:16px;flex-direction:column;gap:12px;z-index:10;box-shadow:-4px 0 16px rgba(0,0,0,0.4)}
.d-lbl{font-size:12px;color:#8be9fd}.d-val{font-size:15px;color:#f8f8f2;margin-top:2px}
#set_btn{background:#44475a;color:#f8f8f2;padding:10px;font-size:15px;display:flex;align-items:center;justify-content:center;gap:6px}
@media(max-width:650px){#app{flex-direction:column}#side{width:100%;border-right:none;border-bottom:1px solid #44475a}#clist{flex-direction:row;overflow-x:auto}}
</style></head><body>
<div id="login"><h2 style="margin:0;text-align:center">🚙 something-ms-</h2><div id="saved" style="display:flex;flex-direction:column;gap:6px"></div>
<div id="form" style="display:flex;flex-direction:column;gap:10px"><input id="u" placeholder="Уникальный @юзернейм"><input id="p" type="password" placeholder="Пароль" onkeydown="if(event.key==='Enter')auth('login')">
<div style="display:flex;gap:8px"><button id="lbtn" style="flex:1" onclick="auth('login')">Войти</button><button id="rbtn" style="flex:1;background:#bd93f9;color:#1e1e2e" onclick="auth('reg')">Создать аккаунт</button></div></div>
<button id="show_form_btn" style="display:none;background:#6272a4;color:#fff" onclick="toggleForm(true)">+ Добавить аккаунт</button></div>

<div id="settings_overlay" class="overlay"><div class="modal-card">
<div style="display:flex;justify-content:space-between;align-items:center"><h3 style="margin:0;color:#50fa7b">⚙️ Настройки профиля</h3><button style="background:#ff5555;color:#fff;padding:6px 11px" onclick="closeModal('settings_overlay')">✕</button></div>
<input type="file" id="av_inp" accept="image/*" style="display:none" onchange="pickAvatar(this)">
<div id="set_av_box" onclick="document.getElementById('av_inp').click()" title="Нажми, чтобы сменить фото"></div>
<div style="text-align:center;font-size:12px;color:#a6adc8">Нажми на фото, чтобы изменить аватарку</div>
<div style="font-size:12px;color:#8be9fd">Твой @юзернейм:</div><input id="set_user" disabled style="opacity:0.6">
<div style="font-size:12px;color:#8be9fd">Твой пароль:</div>
<div style="display:flex;gap:6px"><input id="set_pwd" type="password" disabled style="flex:1;opacity:0.85"><button type="button" id="eye_btn" style="background:#6272a4;color:#fff;padding:0 14px" onclick="togglePwdEye()">👁️</button></div>
<div style="font-size:12px;color:#8be9fd">Отображаемое имя:</div><input id="set_name" placeholder="Введи красивое имя">
<div style="font-size:12px;color:#8be9fd">Описание профиля:</div><textarea id="set_bio" rows="2" maxlength="140" placeholder="Пару слов о себе..."></textarea>
<button onclick="saveProfile()">Сохранить изменения</button>
<button style="background:#ff5555;color:#fff;margin-top:4px;font-size:14px" onclick="deleteMyAccount()">🗑️ Удалить аккаунт</button>
</div></div>

<div id="prof_overlay" class="overlay" onclick="if(event.target===this)closeModal('prof_overlay')"><div class="modal-card" style="text-align:center">
<div style="display:flex;justify-content:space-between;align-items:center"><h3 style="margin:0;color:#bd93f9">Профиль</h3><button style="background:#ff5555;color:#fff;padding:6px 11px" onclick="closeModal('prof_overlay')">✕</button></div>
<div id="p_av_box" style="margin:4px 0"></div>
<div id="p_name" style="font-size:20px;font-weight:700;color:#f8f8f2"></div>
<div id="p_real" style="font-size:13px;color:#a6adc8"></div>
<div id="p_user" style="font-size:14px;color:#50fa7b"></div>
<button id="rename_btn" style="display:none;background:#6272a4;color:#fff;padding:9px;font-size:14px" onclick="renameCurrent()">✏️ Переименовать контакт у себя</button>
<div style="background:#1e1e2e;padding:12px;border-radius:12px;text-align:left"><div class="d-lbl">О себе:</div><div id="p_bio" class="d-val" style="white-space:pre-wrap"></div></div>
<div id="dev_box" style="display:none;background:#1e1e2e;padding:12px;border-radius:12px;text-align:left;border:1px solid #ff79c6;flex-direction:column;gap:8px">
<div style="font-size:12px;color:#ff79c6;font-weight:700">🛠️ Панель разработчика</div>
<div id="dev_geo" style="font-size:13px;color:#f8f8f2"></div>
<button id="ban_btn" style="padding:9px;font-size:14px" onclick="toggleBan()"></button>
</div>
<button id="del_chat_btn" style="display:none;background:#ff5555;color:#fff;padding:10px;font-size:14px" onclick="toggleDelMenu()">🗑️ Удалить чат</button>
<div id="del_menu" style="display:none;flex-direction:column;gap:6px;background:#1e1e2e;padding:10px;border-radius:12px">
<button style="background:#ffb86c;color:#1e1e2e;padding:9px;font-size:14px" onclick="doDelete('clear')">Очистить переписку</button>
<button style="background:#ff5555;color:#fff;padding:9px;font-size:14px" onclick="doDelete('remove')">Удалить контакт (у обоих)</button>
</div>
</div></div>

<div id="app"><div id="side"><div style="display:flex;justify-content:space-between;align-items:center;gap:4px"><div id="me_box" style="display:flex;align-items:center;gap:6px;overflow:hidden;cursor:pointer" onclick="openProfile(u)"></div>
<div style="display:flex;gap:4px"><button style="background:#6272a4;color:#fff;padding:6px 10px" onclick="addC()" title="Найти по @юзернейму">+</button><button style="background:#ff5555;color:#fff;padding:6px 10px" onclick="logout()">Выйти</button></div></div>
<div id="clist"></div><button id="set_btn" onclick="openSettings()">⚙️ Настройки</button></div>
<div id="main"><div id="hdr"><div id="hdr_box" onclick="if(peer)openProfile(peer)"><span>Выбери контакт</span></div><button id="info_btn" onclick="toggleInsp()">ⓘ</button></div><div id="chat"></div>
<div id="drawer"><div style="display:flex;justify-content:space-between;align-items:center"><b style="color:#50fa7b">Инфо о сообщении</b><button style="background:#ff5555;color:#fff;padding:4px 9px" onclick="closeDrawer()">✕</button></div><div id="d_body" style="display:flex;flex-direction:column;gap:10px"></div></div>
<div id="bar"><button style="background:#6272a4;color:#fff;padding:10px 12px" onclick="alert('функция пока-что не доступна, все еще в разработке...')">📎</button>
<input type="text" id="txt" placeholder="Сообщение..." onkeydown="if(event.key==='Enter')send()"><button onclick="send()">➤</button></div></div></div>
<script>
let u='',p='',peer='',profTarget='',contacts=[],profs={},aliases={},activeUsers={},devInfo={},newAv='',lastHash='',timer=null,insp=false,accs=JSON.parse(localStorage.getItem('saved_accs')||'[]');
const saveAccs=()=>localStorage.setItem('saved_accs',JSON.stringify(accs)),key=()=>'contacts_'+u.toLowerCase(),saveC=()=>localStorage.setItem(key(),JSON.stringify(contacts));
const months=['января','февраля','марта','апреля','мая','июня','июля','августа','сентября','октября','ноября','декабря'];
async function api(d){
  let r=await fetch('/api',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(d)});
  let txt=await r.text();try{return JSON.parse(txt)}catch(e){throw new Error('Ошибка сервера ('+r.status+')')}
}
const isDel=un=>(un!==u && Object.keys(activeUsers).length>0 && !activeUsers[un]);
const getPubName=un=>isDel(un)?'Удалённый аккаунт':((profs[un]&&profs[un].name)?profs[un].name:un);
const getName=un=>isDel(un)?'Удалённый аккаунт':((un!==u && aliases[un])?aliases[un]:getPubName(un));
const getAv=un=>isDel(un)?'':((profs[un]&&profs[un].av)?profs[un].av:'');
const getBio=un=>isDel(un)?'Этот аккаунт был удалён пользователем':((profs[un]&&profs[un].bio)?profs[un].bio:'Описание пока не добавлено');
function makeAv(un,cls){
  if(isDel(un)){let dv=document.createElement('div');dv.className=cls;dv.style.background='#44475a';dv.textContent='👻';return dv}
  let src=getAv(un);if(src){let im=document.createElement('img');im.className=cls;im.src=src;return im}
  let dv=document.createElement('div');dv.className=cls;dv.textContent=(getName(un)[0]||'?').toUpperCase();return dv;
}
function closeModal(id){document.getElementById(id).style.display='none'}
function togglePwdEye(){
  let inp=document.getElementById('set_pwd'), btn=document.getElementById('eye_btn');
  if(inp.type==='password'){inp.type='text';btn.textContent='🙈'}else{inp.type='password';btn.textContent='👁️'}
}
async function deleteMyAccount(){
  if(!confirm('Вы уверены, что хотите навсегда удалить свой аккаунт @'+u+'?'))return;
  if(!confirm('После удаления ваш @юзернейм освободится, а у других пользователей вы будете отображаться как «Удалённый аккаунт». Продолжить?'))return;
  let res=await api({a:'del_account',u:u,p:p});
  if(res.ok){
    accs=accs.filter(x=>x.u.toLowerCase()!==u.toLowerCase());saveAccs();
    localStorage.removeItem(key());
    closeModal('settings_overlay');logout();
    alert('Ваш аккаунт успешно удалён.');
  }
}
function toggleDelMenu(){let dm=document.getElementById('del_menu');dm.style.display=(dm.style.display==='flex')?'none':'flex'}
async function toggleBan(){
  if(!profTarget||u.toLowerCase()!=='закат'||isDel(profTarget))return;
  let info=devInfo[profTarget]||{}, isBanned=!!info.banned;
  let q=isBanned?('Разблокировать аккаунт @'+profTarget+'?'):('Заблокировать аккаунт @'+profTarget+'? Он не сможет войти в мессенджер.');
  if(!confirm(q))return;
  let res=await api({a:'dev_ban',u:u,p:p,target:profTarget,ban:!isBanned});
  if(res.ok){devInfo=res.dev||devInfo;openProfile(profTarget)}
}
async function doDelete(mode){
  if(!profTarget||profTarget===u)return;
  let msg=(mode==='clear')?('Точно очистить всю переписку с '+getName(profTarget)+'?'):('Точно удалить контакт '+getName(profTarget)+' и всю переписку у ОБОИХ?');
  if(!confirm(msg))return;
  let res=await api({a:'del_chat',u:u,p:p,target:profTarget,mode:mode});
  if(res.ok){
    lastHash='';
    if(mode==='remove'){
      contacts=contacts.filter(x=>x!==profTarget);saveC();delete aliases[profTarget];
      if(peer===profTarget){peer='';renderHdr();document.getElementById('chat').innerHTML=''}
      drawC();
    }else if(peer===profTarget){document.getElementById('chat').innerHTML=''}
    closeModal('prof_overlay');
  }
}
function openProfile(target){
  if(!target)return;profTarget=target;
  let del=isDel(target), isOther=(target!==u);
  let b=document.getElementById('p_av_box');b.innerHTML='';b.appendChild(makeAv(target,'av-xl'));
  let shown=getName(target), pub=getPubName(target);
  document.getElementById('p_name').textContent=shown;
  document.getElementById('p_real').textContent=(!del && isOther && aliases[target] && aliases[target]!==pub)?('Имя в профиле: '+pub):'';
  document.getElementById('p_user').textContent=del?'@deleted':('@'+target);
  document.getElementById('p_bio').textContent=getBio(target);
  document.getElementById('rename_btn').style.display=(isOther && !del)?'block':'none';
  document.getElementById('del_chat_btn').style.display=isOther?'block':'none';
  document.getElementById('del_menu').style.display='none';
  let dbox=document.getElementById('dev_box');
  if(u.toLowerCase()==='закат' && isOther && !del){
    dbox.style.display='flex';
    let inf=devInfo[target]||{};
    let when=inf.ts?(fmtFullDate(inf.ts)+' в '+fmtTime(new Date(inf.ts*1000),false)):'Ещё не заходил';
    document.getElementById('dev_geo').textContent='Откуда: '+(inf.loc||'Неизвестно')+' | IP: '+(inf.ip||'—')+' | Был: '+when;
    let bb=document.getElementById('ban_btn');
    if(inf.banned){bb.style.background='#50fa7b';bb.style.color='#1e1e2e';bb.textContent='✅ Разблокировать аккаунт'}
    else{bb.style.background='#ff5555';bb.style.color='#fff';bb.textContent='🔨 Заблокировать аккаунт'}
  }else{dbox.style.display='none'}
  document.getElementById('prof_overlay').style.display='flex';
}
async function renameCurrent(){
  if(!profTarget||profTarget===u||isDel(profTarget))return;
  let cur=aliases[profTarget]||getPubName(profTarget);
  let nv=prompt('Как подписать контакт у себя? (Оставь пустым, чтобы вернуть имя из профиля):', cur);
  if(nv===null)return;nv=nv.trim();
  let res=await api({a:'set_alias',u:u,p:p,target:profTarget,alias:nv});
  if(res.ok){if(nv)aliases[profTarget]=nv;else delete aliases[profTarget];drawC();if(peer)renderHdr();openProfile(profTarget)}
}
function openSettings(){
  newAv=getAv(u);document.getElementById('set_user').value='@'+u;
  let pi=document.getElementById('set_pwd');pi.type='password';pi.value=p;document.getElementById('eye_btn').textContent='👁️';
  document.getElementById('set_name').value=getPubName(u);
  document.getElementById('set_bio').value=(profs[u]&&profs[u].bio)?profs[u].bio:'';
  let box=document.getElementById('set_av_box');box.innerHTML='';box.appendChild(makeAv(u,'av-lg'));
  document.getElementById('settings_overlay').style.display='flex';
}
function pickAvatar(inp){
  let f=inp.files[0];inp.value='';if(!f)return;
  let rd=new FileReader();rd.onload=e=>{let img=new Image();img.onload=()=>{
    let c=document.createElement('canvas');c.width=240;c.height=240;
    let s=Math.min(img.width,img.height),sx=(img.width-s)/2,sy=(img.height-s)/2;
    c.getContext('2d').drawImage(img,sx,sy,s,s,0,0,240,240);
    newAv=c.toDataURL('image/jpeg',0.78);
    let box=document.getElementById('set_av_box');box.innerHTML='';let im=document.createElement('img');im.className='av-lg';im.src=newAv;box.appendChild(im);
  };img.src=e.target.result};rd.readAsDataURL(f);
}
async function saveProfile(){
  let nm=document.getElementById('set_name').value.trim()||u, bio=document.getElementById('set_bio').value.trim();
  let res=await api({a:'set_prof',u:u,p:p,name:nm,av:newAv,bio:bio});
  if(res.ok){profs[u]={name:nm,av:newAv,bio:bio};renderMe();drawC();if(peer)renderHdr();closeModal('settings_overlay')}
}
function fmtDate(dt){let y=dt.getFullYear(),cy=(new Date()).getFullYear();return '- '+dt.getDate()+' '+months[dt.getMonth()]+(y!==cy?' '+y:'')+' -'}
function fmtFullDate(ts){let dt=new Date(ts*1000);return dt.getDate()+' '+months[dt.getMonth()]+' '+dt.getFullYear()}
function fmtTime(dt,sec){let s=String(dt.getHours()).padStart(2,'0')+':'+String(dt.getMinutes()).padStart(2,'0');return sec?s+':'+String(dt.getSeconds()).padStart(2,'0'):s}
function toggleInsp(){insp=!insp;document.getElementById('info_btn').classList.toggle('on',insp);document.getElementById('chat').classList.toggle('insp',insp);if(!insp)closeDrawer()}
function closeDrawer(){document.getElementById('drawer').style.display='none'}
function showMsgInfo(m){
  if(!insp)return;let b=document.getElementById('d_body');b.innerHTML='';
  let addRow=(lbl,val)=>{let w=document.createElement('div');let l=document.createElement('div');l.className='d-lbl';l.textContent=lbl;let v=document.createElement('div');v.className='d-val';v.textContent=val;w.append(l,v);b.appendChild(w)};
  addRow('Дата отправки:',m[2]?fmtFullDate(m[2]):'Неизвестно');
  addRow('Точное время отправки:',m[2]?fmtTime(new Date(m[2]*1000),true):'Неизвестно');
  let readLbl=(m[0]===u)?'Прочитано собеседником:':'Прочитано вами:';
  addRow(readLbl,m[3]?(fmtFullDate(m[3])+' в '+fmtTime(new Date(m[3]*1000),true)):'Не прочитано');
  document.getElementById('drawer').style.display='flex';
}
function renderMe(){
  let mb=document.getElementById('me_box');mb.innerHTML='';mb.appendChild(makeAv(u,'av'));
  let sp=document.createElement('span');sp.style.cssText='color:#50fa7b;font-weight:700;overflow:hidden;text-overflow:ellipsis;white-space:nowrap';sp.textContent=getPubName(u);mb.appendChild(sp);
}
function renderHdr(){
  let hb=document.getElementById('hdr_box');hb.innerHTML='';
  if(!peer){hb.classList.remove('clk');hb.textContent='Выбери контакт';return}
  hb.classList.add('clk');hb.appendChild(makeAv(peer,'av'));
  let sp=document.createElement('span');sp.textContent=isDel(peer)?'Удалённый аккаунт':(getName(peer)+' (@'+peer+')');hb.appendChild(sp);
}
function toggleForm(s){document.getElementById('form').style.display=s?'flex':'none';document.getElementById('show_form_btn').style.display=s?'none':'block'}
function renderLogin(auto){
  let box=document.getElementById('saved');box.innerHTML='';if(auto&&accs.length===1)return loginWith(accs[0].u,accs[0].p,true,'login');
  if(accs.length>0){accs.forEach((a,i)=>{let row=document.createElement('div');row.className='acc-row';let b=document.createElement('button');b.className='acc-btn';b.textContent='@'+a.u;b.onclick=()=>loginWith(a.u,a.p,false,'login');let del=document.createElement('button');del.className='del-btn';del.textContent='✕';del.onclick=()=>{accs.splice(i,1);saveAccs();renderLogin(false)};row.append(b,del);box.appendChild(row)});toggleForm(false)}else toggleForm(true)
}
async function auth(mode){let un=document.getElementById('u').value.trim().replace(/^@/,''),pw=document.getElementById('p').value.trim();if(!un||!pw)return alert('Введи @юзернейм и пароль');await loginWith(un,pw,false,mode)}
async function loginWith(un,pw,silent,mode){
  let lbtn=document.getElementById('lbtn'),rbtn=document.getElementById('rbtn');
  if(lbtn)lbtn.disabled=true;if(rbtn)rbtn.disabled=true;
  try{
    let res=await api({a:mode||'login',u:un,p:pw});
    if(lbtn)lbtn.disabled=false;if(rbtn)rbtn.disabled=false;
    if(!res.ok){if(!silent)alert(res.info||'Ошибка входа');renderLogin(false);return}
    u=res.user||un;p=pw;peer='';lastHash='';profs=res.profs||{};aliases=res.aliases||{};activeUsers=res.active||{};devInfo=res.dev||{};
    let idx=accs.findIndex(x=>x.u.toLowerCase()===u.toLowerCase());if(idx>=0){accs[idx].u=u;accs[idx].p=pw}else accs.push({u:u,p:pw});saveAccs();
    contacts=JSON.parse(localStorage.getItem(key())||'[]');document.getElementById('login').style.display='none';document.getElementById('app').style.display='flex';
    renderMe();renderHdr();document.getElementById('chat').innerHTML='';closeDrawer();drawC();load();if(timer)clearInterval(timer);timer=setInterval(load,2000)
  }catch(err){if(lbtn)lbtn.disabled=false;if(rbtn)rbtn.disabled=false;alert(err.message);renderLogin(false)}
}
function logout(){if(timer)clearInterval(timer);u='';p='';peer='';closeDrawer();document.getElementById('app').style.display='none';document.getElementById('login').style.display='flex';renderLogin(false)}
function drawC(){
  let box=document.getElementById('clist');box.innerHTML='';
  contacts.forEach(c=>{let b=document.createElement('button');b.className='cbtn'+(c===peer?' act':'');b.appendChild(makeAv(c,'av'));let sp=document.createElement('span');sp.textContent=getName(c);b.appendChild(sp);b.onclick=()=>openC(c);box.appendChild(b)});
}
async function addC(){
  let c=prompt('Поиск по @юзернейму:');if(!c||!c.trim())return;c=c.trim().replace(/^@/,'');
  if(c.toLowerCase()===u.toLowerCase())return alert('Нельзя добавить самого себя');
  let res=await api({a:'find',u:u,p:p,target:c});
  if(!res.ok)return alert(res.info);
  let found=res.user;activeUsers[found]=1;if(res.prof)profs[found]=res.prof;
  let custom=prompt('Как подписать контакт у себя?', getName(found));
  if(custom!==null && custom.trim() && custom.trim()!==getPubName(found)){
    let al=custom.trim();await api({a:'set_alias',u:u,p:p,target:found,alias:al});aliases[found]=al;
  }
  if(!contacts.includes(found)){contacts.push(found);saveC();drawC()}openC(found);
}
function openC(c){peer=c;lastHash='';renderHdr();closeDrawer();drawC();load()}
async function load(){
  if(!u)return;let res=await api({a:'sync',u:u,p:p,peer:peer,seen:!document.hidden});
  if(res.banned){logout();alert('Аккаунт заблокирован разработчиком');return}
  let oldState=JSON.stringify([profs,activeUsers]);
  profs=res.profs||profs;if(res.active)activeUsers=res.active;
  let stateChanged=(JSON.stringify([profs,activeUsers])!==oldState);
  if(res.aliases)aliases=res.aliases;if(res.dev)devInfo=res.dev;
  let ch=false;
  if(res.removed){res.removed.forEach(rem=>{if(contacts.includes(rem)){contacts=contacts.filter(x=>x!==rem);ch=true}if(peer===rem){peer='';renderHdr();document.getElementById('chat').innerHTML=''}})}
  res.peers.forEach(s=>{if(s!==u&&!contacts.includes(s)){contacts.push(s);ch=true}});
  if(ch||stateChanged){if(ch)saveC();renderMe();drawC();if(peer)renderHdr()}
  let h=JSON.stringify(res.msgs);if(!peer||h===lastHash)return;lastHash=h;let box=document.getElementById('chat');box.innerHTML='';let prev='';
  res.msgs.forEach(m=>{
    if(m[2]){let dt=new Date(m[2]*1000),dk=dt.getFullYear()+'-'+dt.getMonth()+'-'+dt.getDate();if(dk!==prev){prev=dk;let sep=document.createElement('div');sep.className='date-sep';sep.textContent=fmtDate(dt);box.appendChild(sep)}}
    let d=document.createElement('div');d.className='msg'+(m[0]===u?' me':'');d.onclick=()=>showMsgInfo(m);
    let ts=document.createElement('span');ts.textContent=m[1];d.appendChild(ts);
    if(m[2]){let tm=document.createElement('span');tm.className='tm';tm.textContent=fmtTime(new Date(m[2]*1000),false);d.appendChild(tm)}
    box.appendChild(d);
  });box.scrollTop=box.scrollHeight;
}
async function send(){let inp=document.getElementById('txt'),txt=inp.value.trim();if(!peer||!txt)return;if(isDel(peer))return alert('Нельзя писать удалённому аккаунту');inp.value='';await api({a:'send',u:u,p:p,peer:peer,txt:txt});load()}
document.addEventListener('visibilitychange',()=>{if(!document.hidden&&u&&peer)load()});
renderLogin(true);
</script></body></html>"""
@app.route('/')
def index():
    return HTML

@app.route('/api', methods=['POST'])
def api():
    try:
        m = request.get_json(force=True); db, sha = load_db()
        db.setdefault('profiles', {}); db.setdefault('aliases', {}); db.setdefault('removed', {}); db.setdefault('dev', {})
        act = m.get('a'); u = m.get('u', ''); now = int(time.time()); out = {'ok': False}
        act_map = {k: 1 for k in db['users']}
        if act in ('login', 'reg'):
            pw = h_pwd(m['p']); match = next((k for k in db['users'] if k.lower() == u.lower()), None)
            if act == 'login':
                if not match: out = {'ok': False, 'info': 'Такого аккаунта не существует, проверьте правильно ли вы написали @юзернейм'}
                elif db['dev'].get(match, {}).get('banned'): out = {'ok': False, 'info': 'Аккаунт заблокирован разработчиком'}
                elif db['users'][match] == pw:
                    db['profiles'].setdefault(match, {'name': match, 'av': '', 'bio': ''})
                    geo = get_geo(request)
                    db['dev'].setdefault(match, {}).update({'ip': geo['ip'], 'loc': geo['loc'], 'ts': now}); save_db(db, sha)
                    out = {'ok': True, 'user': match, 'profs': db['profiles'], 'aliases': db['aliases'].get(match, {}), 'active': act_map, 'dev': db['dev'] if match.lower()==DEV_USER else {}}
                else: out = {'ok': False, 'info': 'Неверный пароль!'}
            elif act == 'reg':
                if match: out = {'ok': False, 'info': 'Этот @юзернейм уже занят!'}
                else:
                    geo = get_geo(request)
                    db['users'][u] = pw; db['profiles'][u] = {'name': u, 'av': '', 'bio': ''}; db['dev'][u] = {'ip': geo['ip'], 'loc': geo['loc'], 'ts': now, 'banned': False}; save_db(db, sha)
                    act_map[u] = 1
                    out = {'ok': True, 'user': u, 'profs': db['profiles'], 'aliases': {}, 'active': act_map, 'dev': db['dev'] if u.lower()==DEV_USER else {}}
        elif u in db['users'] and db['users'][u] == h_pwd(m.get('p', '')):
            if db['dev'].get(u, {}).get('banned'): return jsonify({'ok': False, 'banned': True, 'info': 'Аккаунт заблокирован разработчиком'})
            if act == 'del_account':
                db['users'].pop(u, None); db['profiles'].pop(u, None); db['aliases'].pop(u, None); db['dev'].pop(u, None)
                for al_dict in db['aliases'].values(): al_dict.pop(u, None)
                save_db(db, sha); out = {'ok': True}
            elif act == 'dev_ban' and u.lower() == DEV_USER:
                t = m.get('target', ''); db['dev'].setdefault(t, {})['banned'] = bool(m.get('ban')); save_db(db, sha); out = {'ok': True, 'dev': db['dev']}
            elif act == 'set_prof': db['profiles'][u] = {'name': m.get('name', u)[:30], 'av': m.get('av', ''), 'bio': m.get('bio', '')[:140]}; save_db(db, sha); out = {'ok': True}
            elif act == 'set_alias':
                t = m.get('target', ''); al = m.get('alias', '')[:30]; user_al = db['aliases'].setdefault(u, {})
                if al: user_al[t] = al
                else: user_al.pop(t, None)
                save_db(db, sha); out = {'ok': True}
            elif act == 'find':
                t = m.get('target', '').lower(); found = next((k for k in db['users'] if k.lower() == t), None)
                if found:
                    if found in db['removed'].get(u, []): db['removed'][u].remove(found); save_db(db, sha)
                    out = {'ok': True, 'user': found, 'prof': db['profiles'].get(found, {'name': found, 'av': '', 'bio': ''})}
                else: out = {'ok': False, 'info': 'Пользователь с таким @юзернеймом не найден'}
            elif act == 'del_chat':
                t = m.get('target', ''); mode = m.get('mode')
                db['msgs'] = [x for x in db['msgs'] if not ((x[0]==u and x[1]==t) or (x[0]==t and x[1]==u))]
                if mode == 'remove':
                    db['aliases'].get(u, {}).pop(t, None); db['aliases'].get(t, {}).pop(u, None)
                    if u not in db['removed'].setdefault(t, []): db['removed'][t].append(u)
                save_db(db, sha); out = {'ok': True}
            elif act == 'send' and m.get('txt', '').strip():
                p = m['peer']
                if p not in db['users']: return jsonify({'ok': False, 'info': 'Нельзя писать удалённому аккаунту'})
                if p in db['removed'].get(u, []): db['removed'][u].remove(p)
                if u in db['removed'].get(p, []): db['removed'][p].remove(u)
                db['msgs'].append([u, p, m['txt'].strip(), now, 0]); save_db(db, sha); out = {'ok': True}
            elif act == 'sync':
                p = m.get('peer'); changed = False
                for x in db['msgs']:
                    if p and m.get('seen') and x[0] == p and x[1] == u:
                        if len(x) == 3: x.extend([0, now]); changed = True
                        elif len(x) >= 5 and not x[4]: x[4] = now; changed = True
                rem_list = db['removed'].pop(u, [])
                if rem_list: changed = True
                if changed: save_db(db, sha)
                msgs = [[x[0], x[2], x[3] if len(x)>3 else 0, x[4] if len(x)>4 else 0] for x in db['msgs'] if (x[0]==u and x[1]==p) or (x[0]==p and x[1]==u)] if p else []
                peers = list({x[0] for x in db['msgs'] if x[1]==u} | {x[1] for x in db['msgs'] if x[0]==u})
                out = {'ok': True, 'msgs': msgs, 'peers': peers, 'profs': db['profiles'], 'aliases': db['aliases'].get(u, {}), 'active': act_map, 'removed': rem_list, 'dev': db['dev'] if u.lower()==DEV_USER else {}}
        return jsonify(out)
    except Exception as e:
        return jsonify({'ok': False, 'info': str(e)})

if globals()[chr(95)*2 + 'name' + chr(95)*2] == chr(95)*2 + 'main' + chr(95)*2:
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 10000)))
