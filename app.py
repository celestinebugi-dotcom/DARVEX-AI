import os, re, urllib.parse
from flask import Flask, request, render_template_string, jsonify
import requests, time
from datetime import datetime
import pytz

app = Flask(__name__)
REPLICATE_API_TOKEN = os.environ.get("REPLICATE_API_TOKEN", "")
STATS = {"chats": 0, "videos": 0, "images": 0}

HTML = """
<!DOCTYPE html>
<html><head><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Darvex AI</title>
<script src="https://cdn.jsdelivr.net/npm/tesseract.js@5/dist/tesseract.min.js"></script>
<style>
:root{--bg:#fff;--text:#202123;--chat-bg:#fff;--msg-border:#f0f0f0;--input-bg:#fff;--input-border:#d9d9e3;--card:#f7f7f8;--sidebar-bg:#1a1a2e;--sidebar-text:white;--main:#6C5CE7}
body.dark{--bg:#0f0f1a;--text:#ECECF1;--chat-bg:#0f0f1a;--msg-border:#2d2d2d;--input-bg:#2d2d2d;--input-border:#444;--card:#2d2d2d;--sidebar-bg:#0a0a15;--sidebar-text:#ECECF1}
*{box-sizing:border-box}body{margin:0;font-family:Arial,sans-serif;background:var(--bg);color:var(--text);display:flex;height:100vh}
.sidebar{width:280px;background:var(--sidebar-bg);color:var(--sidebar-text);padding:15px;display:none;flex-direction:column;overflow-y:auto}
@media(min-width:768px){.sidebar{display:flex}}
.newchat{background:transparent;border:1px solid #565869;color:var(--sidebar-text);padding:12px;border-radius:8px;width:100%;text-align:left;cursor:pointer;margin-bottom:12px}
.side-item{padding:10px;border-radius:8px;color:#ECECF1;font-size:14px;cursor:pointer;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.side-item:hover,.side-item.active{background:#343541}
.history-title{font-size:11px;color:#8e8ea0;margin:15px 0 8px;text-transform:uppercase;letter-spacing:1px;display:flex;justify-content:space-between;align-items:center}
.history-item{padding:9px 10px;border-radius:8px;color:#ECECF1;font-size:13px;cursor:pointer;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;display:flex;justify-content:space-between;gap:6px}
.history-item:hover{background:#343541}
.history-item.active{background:#343541;border-left:3px solid #6C5CE7}
.history-item span{flex:1;overflow:hidden;text-overflow:ellipsis}
.del-btn{background:none;border:none;color:#888;cursor:pointer;font-size:12px}
.del-btn:hover{color:#ff5555}
.clear-btn{font-size:11px;background:none;border:none;color:#8e8ea0;cursor:pointer}
.side-foot{margin-top:auto;font-size:12px;color:#8e8ea0;border-top:1px solid #444;padding-top:10px}
.main{flex:1;display:flex;flex-direction:column;overflow:hidden;background:var(--bg)}
.header{padding:14px 20px;border-bottom:1px solid var(--msg-border);display:flex;align-items:center;justify-content:space-between}
.header b{font-size:19px}
.header b span{color:#6C5CE7}
.header-actions{display:flex;gap:8px;align-items:center}
.dark-btn{background:var(--card);color:var(--text);border:1px solid var(--input-border);padding:8px 12px;border-radius:20px;cursor:pointer;font-size:13px}
.premium-btn{background:linear-gradient(45deg,#FFD700,#FFA500)!important;color:#000!important;font-weight:bold;border:none;padding:8px 14px;border-radius:20px;cursor:pointer;font-size:13px}
.chat{flex:1;overflow-y:auto;padding:20px;max-width:800px;width:100%;margin:auto;background:var(--chat-bg)}
.msg{padding:16px 10px;display:flex;gap:15px;border-bottom:1px solid var(--msg-border)}
.avatar{width:36px;height:36px;border-radius:6px;display:flex;align-items:center;justify-content:center;font-size:18px;flex-shrink:0}
.user .avatar{background:#6C5CE7;color:white}
.ai .avatar{background:linear-gradient(135deg,#6C5CE7,#00D2FF);color:white}
.msg-text{flex:1;line-height:1.6;font-size:15px;white-space:pre-wrap;word-break:break-word}
.msg-text video{width:100%;max-width:600px;border-radius:10px;margin-top:10px}
.msg-text img{max-width:100%;max-width:400px;border-radius:12px;margin-top:10px;border:1px solid #ddd}
.msg-text a{display:inline-block;margin-top:10px;background:#6C5CE7;color:white;padding:10px 18px;border-radius:8px;text-decoration:none;font-weight:bold}
.speak-btn{background:var(--card);color:var(--text);border:none;padding:6px 12px;border-radius:20px;cursor:pointer;font-size:12px;margin-top:8px}
.speak-btn:hover{background:#6C5CE7;color:white}
.welcome{text-align:center;padding:20px}
.welcome h1{font-size:32px;margin-bottom:5px}
.welcome h1 span{color:#6C5CE7}
.welcome p{color:#8e8ea0}
.dashboard{display:none;padding:18px;max-width:850px;width:100%;margin:auto;overflow-y:auto}
.dashboard.show{display:block}
.dash-title{display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px}
.dash-title h2{margin:0}
.cards{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin:14px 0}
@media(min-width:600px){.cards{grid-template-columns:1fr 1fr 1fr 1fr}}
.card{background:var(--card);border-radius:14px;padding:16px;text-align:center;cursor:pointer;border:2px solid transparent}
.card:hover{border-color:#6C5CE7}
.card b{font-size:26px;display:block;color:#6C5CE7}
.card span{font-size:12px;color:#888}
.card small{font-size:11px;color:#6C5CE7;font-weight:bold}
.info-box{background:var(--card);border-radius:14px;padding:16px;margin-top:12px;font-size:14px;line-height:1.8}
.section-title{font-size:16px;font-weight:bold;margin:18px 0 8px;display:flex;justify-content:space-between;align-items:center}
.action-grid{display:grid;grid-template-columns:1fr 1fr;gap:10px}
@media(min-width:600px){.action-grid{grid-template-columns:1fr 1fr 1fr 1fr}}
.action-card{background:var(--card);border-radius:14px;padding:16px;text-align:center;cursor:pointer;border:2px solid transparent}
.action-card:hover{border-color:#6C5CE7}
.action-card div{font-size:28px}
.action-card b{font-size:14px;display:block;margin:6px 0 3px}
.action-card p{font-size:11px;color:#888;margin:0;line-height:1.4}
.premium-box{background:linear-gradient(135deg,#6C5CE7,#00D2FF);color:white;border-radius:14px;padding:18px;margin-top:12px;text-align:center}
.premium-box button{padding:12px 22px;border:none;border-radius:25px;font-weight:bold;cursor:pointer;margin:5px;font-size:14px}
.mode{display:flex;gap:8px;justify-content:center;margin:10px}
.mode button{padding:10px 18px;border-radius:20px;border:1px solid var(--input-border);background:var(--input-bg);color:var(--text);cursor:pointer;font-weight:bold}
.mode button.active{background:#6C5CE7;color:white;border-color:#6C5CE7}
.input-area{padding:12px 15px 15px;max-width:800px;width:100%;margin:auto}
.input-box{display:flex;gap:6px;border:1px solid var(--input-border);background:var(--input-bg);border-radius:14px;padding:6px;box-shadow:0 2px 10px rgba(0,0,0,0.08);align-items:center}
.input-box textarea{flex:1;border:none;outline:none;resize:none;font-size:16px;padding:8px;font-family:Arial;background:transparent;color:var(--text)}
.input-box button{background:#6C5CE7;color:white;border:none;padding:10px 13px;border-radius:8px;font-size:16px;cursor:pointer}
.mic-btn{background:#FF3B30!important;font-size:20px!important}
.mic-btn.listening{background:#FF0000!important;animation:pulse 1s infinite}
.upload-btn{background:#00D2FF!important;font-size:20px!important}
@keyframes pulse{0%{transform:scale(1)}50%{transform:scale(1.15)}100%{transform:scale(1)}}
.voice-btn{background:var(--card)!important;color:var(--text)!important;font-size:13px!important;padding:10px 10px!important}
.voice-btn.on{background:#6C5CE7!important;color:white!important}
.loader{width:25px;height:25px;border:3px solid #eee;border-top:3px solid #6C5CE7;border-radius:50%;animation:spin 1s linear infinite;margin:10px 0}
@keyframes spin{to{transform:rotate(360deg)}}
.modal{display:none;position:fixed;top:0;left:0;width:100%;height:100%;background:rgba(0,0,0,0.6);z-index:999;align-items:center;justify-content:center}
.modal.show{display:flex}
.modal-box{background:var(--bg);color:var(--text);border-radius:16px;padding:25px;max-width:400px;width:90%;text-align:center}
.modal-box input{width:100%;padding:12px;border:1px solid var(--input-border);background:var(--input-bg);color:var(--text);border-radius:8px;margin:10px 0;font-size:16px;text-align:center}
.mobile-bar{display:none}
@media(max-width:767px){.mobile-bar{display:flex;gap:8px;padding:10px;overflow-x:auto;background:var(--sidebar-bg)} .mobile-bar button{background:#343541;color:white;border:none;padding:8px 14px;border-radius:20px;white-space:nowrap;cursor:pointer}}
#imgPreview{max-width:200px;border-radius:10px;display:none;margin:10px auto}
.history-grid{display:grid;gap:8px}
.history-card{background:var(--bg);border:1px solid var(--input-border);border-radius:12px;padding:12px;cursor:pointer;display:flex;justify-content:space-between;align-items:center;gap:8px}
.history-card:hover{border-color:#6C5CE7}
.history-card span{flex:1;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;font-size:13px}
.toggle-row{display:flex;gap:8px;flex-wrap:wrap}
.toggle-row button{padding:10px 16px;border-radius:20px;border:1px solid var(--input-border);background:var(--input-bg);color:var(--text);cursor:pointer;font-weight:bold}
.toggle-row button.active{background:#6C5CE7;color:white}
</style></head>
<body>
<input type="file" id="fileInput" accept="image/*" style="display:none" onchange="handleImage(this)">
<div class="sidebar">
<button class="newchat" onclick="newChat()">+ New chat</button>
<div class="side-item active" id="navDash" onclick="showDashboard()">📊 Dashboard - Everything Here</div>
<div class="side-item" id="navChat" onclick="showChat()">💬 Chat</div>
<div class="side-item" onclick="document.getElementById('fileInput').click()">📸 Upload Picture</div>
<div class="side-item" onclick="showChat();setMode('video',this)">🎬 Video</div>
<div class="side-item" onclick="toggleDark()">🌙 Dark / Light Mode</div>
<div class="side-item" onclick="openPremium()" style="background:#FFD700;color:#000;font-weight:bold">💎 Premium - ₦1,000</div>
<div class="history-title">📜 History <button class="clear-btn" onclick="clearHistory()">Clear all</button></div>
<div id="historyList"></div>
<div class="side-foot">DARVEX AI<br>celestinebugi@gmail.com<br>08105552866</div>
</div>
<div class="main">
<div class="header"><div><b>Darvex <span>AI</span></b></div><div class="header-actions"><button class="dark-btn" id="darkBtn" onclick="toggleDark()">🌙 Dark</button><button class="premium-btn" onclick="openPremium()">💎 Premium</button></div></div>
<div class="mobile-bar"><button onclick="showDashboard()">📊 Dashboard</button><button onclick="showChat()">💬 Chat</button><button onclick="document.getElementById('fileInput').click()">📸 Upload</button><button onclick="toggleDark()">🌙 Dark</button></div>

<!-- ============ DARVEX DASHBOARD - EVERYTHING ============ -->
<div class="dashboard show" id="dashboard">
<div class="dash-title"><h2>📊 Dashboard</h2><span style="font-size:12px;color:#888">Everything dey here!</span></div>
<p style="color:#888;margin:5px 0 0">Welcome to Darvex AI — Control everything from here. ⚡</p>

<div class="section-title">📈 Your Stats</div>
<div class="cards">
<div class="card" onclick="showChat()"><b id="statChats">0</b><span>💬 Total Chats</span><br><small>Tap to Chat →</small></div>
<div class="card" onclick="document.getElementById('fileInput').click()"><b id="statImages">0</b><span>📸 Pictures Uploaded</span><br><small>Tap to Upload →</small></div>
<div class="card" onclick="showChat();setMode('video',null)"><b id="statVideos">0</b><span>🎬 Videos Made</span><br><small>Tap to Make Video →</small></div>
<div class="card"><b id="dashClock">--:--</b><span>⏰ Current Time</span><br><small id="dashDate">--</small></div>
</div>

<div class="section-title">⚡ All Features - Tap Any One</div>
<div class="action-grid">
<div class="action-card" onclick="showChat();setMode('chat',null)"><div>💬</div><b>Chat</b><p>Ask anything, get answers</p></div>
<div class="action-card" onclick="document.getElementById('fileInput').click()"><div>📸</div><b>Upload Picture</b><p>Homework, Product, Receipt</p></div>
<div class="action-card" onclick="showChat();setMode('video',null)"><div>🎬</div><b>Make Video</b><p>Describe & generate video</p></div>
<div class="action-card" onclick="startListening();showChat()"><div>🎤</div><b>Talk With Voice</b><p>Tap & talk, AI go answer</p></div>
<div class="action-card" onclick="toggleDark()"><div>🌙</div><b>Dark Mode</b><p>Tap to change theme</p></div>
<div class="action-card" onclick="askQuick('Tell me a story')"><div>📖</div><b>Story</b><p>Get a nice story</p></div>
<div class="action-card" onclick="askQuick('Tell me a joke')"><div>😂</div><b>Joke</b><p>Make me laugh</p></div>
<div class="action-card" onclick="askQuick('Give me business ideas in Nigeria')"><div>💰</div><b>Business Ideas</b><p>Make money ideas</p></div>
</div>

<div class="section-title">⚙️ Settings & Info - Everything Here</div>
<div class="info-box">
<b>🕒 Time & Date</b><br>📅 Date: <span id="infoDate">--</span><br>⏰ Time: <span id="infoTime">--</span> (Lagos, GMT+1)<br>🤖 Status: <span style="color:#6C5CE7;font-weight:bold">● Online</span><br><br>
<b>🗣️ Voice:</b> <span id="voiceStatus">ON</span> <button onclick="toggleVoice()" style="padding:6px 12px;border:none;background:#6C5CE7;color:white;border-radius:20px;cursor:pointer;margin-left:5px">Toggle Voice 🔊 / 🔇</button><br><br>
<b>🌙 Theme:</b> <span id="themeLabel">Light</span> <button onclick="toggleDark()" style="padding:6px 12px;border:none;background:#333;color:white;border-radius:20px;cursor:pointer;margin-left:5px">Change to Dark / Light</button><br><br>
<b>💬 Plan:</b> <span id="dashPlan">FREE</span> • <span id="freeLeft">10 left today</span><br>
<b>📜 Saved Chats:</b> <span id="historyCount">0</span><br>
<b>📞 Contact:</b> celestinebugi@gmail.com • 08105552866<br><br>
<b>💬 Chat Mode:</b><br>
<div class="toggle-row" style="margin-top:8px"><button id="dashBtnChat" class="active" onclick="setMode('chat',null)">💬 Chat Mode</button><button id="dashBtnVideo" onclick="setMode('video',null)">🎬 Video Mode</button></div>
</div>

<div class="premium-box" id="premiumBox"><h3 style="margin:0">💎 Go Premium — ₦1,000 / Month</h3><p>✅ Unlimited Chats • Unlimited Pictures • Unlimited Videos + Voice<br>✅ Faster Replies</p><button onclick="payWhatsApp()" style="background:#25D366;color:white">💬 Pay on WhatsApp</button><button onclick="document.getElementById('codeInput').style.display='block'" style="background:white;color:#000">🔑 I Have a Code</button><input id="codeInput" style="display:none" placeholder="Enter Premium Code" onkeydown="if(event.key==='Enter') unlockPremium()"></div>

<div class="section-title">📜 Chat History <button onclick="newChat()" style="padding:6px 12px;border:none;background:#6C5CE7;color:white;border-radius:20px;cursor:pointer;font-size:12px">+ New Chat</button></div>
<div class="info-box" style="margin-top:0"><span style="color:#888;font-size:13px">Click any old chat to open am again. Delete with ✕.</span><div id="dashHistory" style="margin-top:10px"></div></div>

<div class="section-title">📸 Upload Picture</div>
<div class="info-box" style="text-align:center">
<p style="margin:0">Upload Homework, Product, Receipt, Screenshot — Darvex go READ am!</p>
<button onclick="document.getElementById('fileInput').click()" style="padding:14px 24px;border:none;background:#6C5CE7;color:white;border-radius:25px;font-weight:bold;cursor:pointer;font-size:15px;margin-top:10px">📸 Choose Picture Now</button>
<p style="font-size:12px;color:#888;margin:10px 0 0">Then ask: "Solve am" • "Explain am" • "How much be am?"</p>
</div>

<div class="info-box" style="text-align:center"><b>📞 Need Help?</b><br>📧 celestinebugi@gmail.com<br>📱 08105552866<br><button onclick="payWhatsApp()" style="padding:10px 18px;border:none;background:#25D366;color:white;border-radius:25px;font-weight:bold;cursor:pointer;margin-top:8px">💬 Chat Us on WhatsApp</button></div>
</div>

<div class="chat" id="chat" style="display:none"><div class="welcome" id="welcome"><h1>⚡ Darvex <span>AI</span></h1><p>How can I help you today?</p><p style="font-size:13px;color:#888">Go to Dashboard to see EVERYTHING!</p><button onclick="showDashboard()" style="padding:12px 20px;border:none;background:#6C5CE7;color:white;border-radius:25px;font-weight:bold;cursor:pointer">📊 Go To Dashboard</button></div></div>
<div class="input-area" id="inputArea" style="display:none">
<img id="imgPreview">
<div class="mode"><button id="btnChat" class="active" onclick="setMode('chat',null)">💬 Chat</button><button id="btnVideo" onclick="setMode('video',null)">🎬 Video 🔒</button></div>
<div class="input-box"><textarea id="prompt" rows="1" placeholder="Message Darvex AI..."></textarea><button class="upload-btn" onclick="document.getElementById('fileInput').click()">📸</button><button class="voice-btn on" id="voiceBtn" onclick="toggleVoice()">🔊</button><button class="mic-btn" id="micBtn" onclick="startListening()">🎤</button><button onclick="send()">➤</button></div>
<p style="text-align:center;color:#999;font-size:11px">Tap 📸 to upload • 🎤 to talk • <span id="planLabel">FREE Plan</span> • <button onclick="showDashboard()" style="border:none;background:none;color:#6C5CE7;cursor:pointer;font-weight:bold">📊 Back to Dashboard</button></p>
</div></div>
<div class="modal" id="premiumModal"><div class="modal-box"><h2>💎 Go Premium</h2><p><b>₦1,000 / Month</b><br>✅ Unlimited Chats + Voice<br>✅ Unlimited Pictures + Videos<br>✅ Faster Replies</p><button onclick="payWhatsApp()" style="background:#25D366;color:white;padding:14px 20px;border:none;border-radius:25px;font-weight:bold;width:100%;font-size:16px;cursor:pointer">💬 Pay ₦1,000 on WhatsApp</button><p style="font-size:12px;color:#888;margin:10px 0">Pay for WhatsApp, get Premium Code</p><input id="premiumCodeInput" placeholder="Enter Premium Code"><button onclick="unlockPremium()" style="background:#6C5CE7;color:white;padding:12px;border:none;border-radius:8px;width:100%;font-weight:bold;cursor:pointer">🔓 Unlock Premium</button><button onclick="closePremium()" style="background:none;border:none;margin-top:10px;cursor:pointer;color:#888">Close</button></div></div>
<script>
let mode='chat'; let voiceOn=true; let isListening=false; let lastImageText=''; let lastImageUrl='';
let chatCount=parseInt(localStorage.getItem('darvex_chats')||'0');
let videoCount=parseInt(localStorage.getItem('darvex_videos')||'0');
let imageCount=parseInt(localStorage.getItem('darvex_images')||'0');
let todayCount=parseInt(localStorage.getItem('darvex_today')||'0');
let todayDate=localStorage.getItem('darvex_today_date')||'';
let todayStr=new Date().toDateString();
if(todayDate!==todayStr){todayCount=0;localStorage.setItem('darvex_today','0');localStorage.setItem('darvex_today_date',todayStr);}
let isPremium=localStorage.getItem('darvex_premium')==='yes';
let isDark=localStorage.getItem('darvex_dark')==='yes';
let history=JSON.parse(localStorage.getItem('darvex_history')||'[]');
let currentChatId=null;
function applyDark(){if(isDark){document.body.classList.add('dark');document.getElementById('darkBtn').innerText='☀️ Light';document.getElementById('themeLabel').innerText='Dark';}else{document.body.classList.remove('dark');document.getElementById('darkBtn').innerText='🌙 Dark';document.getElementById('themeLabel').innerText='Light';}}
function toggleDark(){isDark=!isDark;localStorage.setItem('darvex_dark',isDark?'yes':'no');applyDark();}
applyDark();
function renderHistory(){
  let list=document.getElementById('historyList');let dash=document.getElementById('dashHistory');
  document.getElementById('historyCount').innerText=history.length;
  if(history.length===0){list.innerHTML='<p style="color:#888;font-size:12px;padding:5px">No history yet. Chat first!</p>';dash.innerHTML='<div class="history-card"><span style="color:#888">No history yet - Start chatting!</span></div>';return;}
  let html=history.slice().reverse().slice(0,20).map(h=>`<div class="history-item ${h.id===currentChatId?'active':''}" onclick="loadChat('${h.id}')"><span>💬 ${h.title.replace(/</g,'&lt;')}</span><button class="del-btn" onclick="event.stopPropagation();deleteChat('${h.id}')">✕</button></div>`).join('');
  list.innerHTML=html;
  dash.innerHTML='<div class="history-grid">'+history.slice().reverse().slice(0,10).map(h=>`<div class="history-card" onclick="loadChat('${h.id}')"><span>💬 ${h.title.replace(/</g,'&lt;')}</span><button onclick="event.stopPropagation();deleteChat('${h.id}')" style="border:none;background:none;cursor:pointer;color:#888">✕</button></div>`).join('')+'</div>';
}
function saveToHistory(userMsg, aiReply){
  if(!currentChatId){currentChatId='chat_'+Date.now();history.push({id:currentChatId,title:userMsg.substring(0,40),messages:[]});}
  let chatObj=history.find(h=>h.id===currentChatId);
  if(chatObj){chatObj.messages.push({user:userMsg,ai:aiReply});chatObj.title=chatObj.messages[0].user.substring(0,40);}
  localStorage.setItem('darvex_history',JSON.stringify(history));
  renderHistory();
}
function loadChat(id){let h=history.find(x=>x.id===id);if(!h)return;currentChatId=id;showChat();document.getElementById('welcome').style.display='none';let chat=document.getElementById('chat');let html=h.messages.map(m=>`<div class="msg user"><div class="avatar">👤</div><div class="msg-text">${m.user.replace(/</g,'&lt;')}</div></div><div class="msg ai"><div class="avatar">⚡</div><div class="msg-text">${m.ai.replace(/</g,'&lt;')}<br><button class="speak-btn" onclick="speakText(this.parentElement.innerText)">🔊 Listen</button></div></div>`).join('');chat.innerHTML=html;renderHistory();chat.scrollTop=chat.scrollHeight;}
function newChat(){currentChatId=null;lastImageText='';lastImageUrl='';document.getElementById('imgPreview').style.display='none';document.getElementById('chat').innerHTML='<div class="welcome" id="welcome"><h1>⚡ Darvex <span>AI</span></h1><p>How can I help you today?</p></div>';showChat();renderHistory();}
function deleteChat(id){history=history.filter(h=>h.id!==id);localStorage.setItem('darvex_history',JSON.stringify(history));if(currentChatId===id)newChat();renderHistory();}
function clearHistory(){if(confirm('Delete all history?')){history=[];localStorage.setItem('darvex_history','[]');newChat();renderHistory();}}
renderHistory();
function updateStats(){document.getElementById('statChats').innerText=chatCount;document.getElementById('statVideos').innerText=videoCount;document.getElementById('statImages').innerText=imageCount;document.getElementById('freeLeft').innerText=isPremium?'Unlimited ✨':(10-todayCount)+' left today';document.getElementById('planLabel').innerText=isPremium?'💎 PREMIUM':'FREE Plan';document.getElementById('dashPlan').innerText=isPremium?'💎 PREMIUM':'FREE';if(isPremium){document.getElementById('premiumBox').innerHTML='<h3>💎 You Are Premium! ✨</h3><p>Enjoy Unlimited Chats + Pictures + Videos + Voice!</p>';}}
updateStats();
function toggleVoice(){voiceOn=!voiceOn;let b=document.getElementById('voiceBtn');b.innerText=voiceOn?'🔊':'🔇';b.className=voiceOn?'voice-btn on':'voice-btn';document.getElementById('voiceStatus').innerText=voiceOn?'ON':'OFF';if(!voiceOn){window.speechSynthesis.cancel();}else{speakText('Voice on');}}
function speakText(text){if(!voiceOn)return;try{window.speechSynthesis.cancel();let clean=text.replace(/[*#_\\[\\]()]/g,'').replace(/https?:\\/\\/[^\\s]+/g,' link ').substring(0,600);let u=new SpeechSynthesisUtterance(clean);u.rate=1.0;u.pitch=1.0;u.lang='en-NG';let voices=window.speechSynthesis.getVoices();let female=voices.find(v=>v.name.toLowerCase().includes('female')||v.name.toLowerCase().includes('zira')||v.name.toLowerCase().includes('samantha')||v.name.toLowerCase().includes('google us english'));if(female)u.voice=female;window.speechSynthesis.speak(u);}catch(e){}}
function startListening(){let SR=window.SpeechRecognition||window.webkitSpeechRecognition;if(!SR){alert('Your browser no support voice. Use Chrome for Android!');return;}if(isListening)return;let rec=new SR();rec.lang='en-NG';rec.interimResults=false;isListening=true;document.getElementById('micBtn').classList.add('listening');document.getElementById('prompt').placeholder='🎤 Listening... talk now...';rec.onresult=function(e){let txt=e.results[0][0].transcript;document.getElementById('prompt').value=txt;document.getElementById('micBtn').classList.remove('listening');isListening=false;document.getElementById('prompt').placeholder='Message Darvex AI...';send();};rec.onerror=function(){document.getElementById('micBtn').classList.remove('listening');isListening=false;document.getElementById('prompt').placeholder='Message Darvex AI...';};rec.onend=function(){document.getElementById('micBtn').classList.remove('listening');isListening=false;};rec.start();}
function openPremium(){document.getElementById('premiumModal').classList.add('show');}
function closePremium(){document.getElementById('premiumModal').classList.remove('show');}
function payWhatsApp(){let msg=encodeURIComponent('Hi Darvex! I want to pay ₦1,000 for Darvex AI Premium. Please send me my Premium Code 🙏');window.open('https://wa.me/2348105552866?text='+msg,'_blank');}
function unlockPremium(){let code=document.getElementById('premiumCodeInput').value.trim()||document.getElementById('codeInput').value.trim();if(code==='DARVEX-VIP-2026'){localStorage.setItem('darvex_premium','yes');isPremium=true;alert('🎉 Welcome to Darvex Premium!');closePremium();updateStats();}else{alert('❌ Wrong code. Pay on WhatsApp to get correct code.');}}
function updateClock(){let now=new Date();let timeStr=now.toLocaleTimeString('en-NG',{timeZone:'Africa/Lagos',hour:'2-digit',minute:'2-digit',second:'2-digit'});let dateStr=now.toLocaleDateString('en-NG',{timeZone:'Africa/Lagos',weekday:'long',year:'numeric',month:'long',day:'numeric'});document.getElementById('dashClock').innerText=timeStr;document.getElementById('dashDate').innerText=dateStr;document.getElementById('infoDate').innerText=dateStr;document.getElementById('infoTime').innerText=timeStr;}
setInterval(updateClock,1000);updateClock();
function showDashboard(){document.getElementById('dashboard').classList.add('show');document.getElementById('chat').style.display='none';document.getElementById('inputArea').style.display='none';document.querySelectorAll('.side-item').forEach(x=>x.classList.remove('active'));document.getElementById('navDash').classList.add('active');}
function showChat(){document.getElementById('dashboard').classList.remove('show');document.getElementById('chat').style.display='block';document.getElementById('inputArea').style.display='block';document.querySelectorAll('.side-item').forEach(x=>x.classList.remove('active'));document.getElementById('navChat').classList.add('active');}
function setMode(m,el){if(m==='video'&&!isPremium){openPremium();return;}mode=m;document.getElementById('btnChat').className=m=='chat'?'active':'';document.getElementById('btnVideo').className=m=='video'?'active':'';document.getElementById('dashBtnChat').className=m=='chat'?'active':'';document.getElementById('dashBtnVideo').className=m=='video'?'active':'';document.getElementById('prompt').placeholder=m=='chat'?'Message Darvex AI...':'Describe your video...';}
function askQuick(q){showChat();document.getElementById('prompt').value=q;send();}
async function handleImage(input){
  let file=input.files[0]; if(!file) return;
  showChat();
  document.getElementById('welcome').style.display='none';
  let reader=new FileReader();
  reader.onload=function(e){
    lastImageUrl=e.target.result;
    let chat=document.getElementById('chat');
    chat.innerHTML+='<div class="msg user"><div class="avatar">👤</div><div class="msg-text">📸 I upload this picture:<br><img src="'+lastImageUrl+'"></div></div>';
    chat.innerHTML+='<div class="msg ai" id="imgAnalyzing"><div class="avatar">⚡</div><div class="msg-text">Reading your picture... 📖<br><div class="loader"></div></div></div>';
    chat.scrollTop=chat.scrollHeight;
    document.getElementById('imgPreview').src=lastImageUrl; document.getElementById('imgPreview').style.display='block';
    document.getElementById('prompt').placeholder='Ask me about this picture... e.g. Wetin dey here? Solve am!';
    imageCount++; localStorage.setItem('darvex_images',imageCount); updateStats();
    Tesseract.recognize(e.target.result,'eng',{logger:m=>{}}).then(({data:{text}})=>{
      lastImageText=text.trim();
      let el=document.getElementById('imgAnalyzing'); if(!el) return;
      let reply='';
      if(lastImageText.length>10){ reply='✅ I don read your picture!\\n\\n📝 Text I see inside:\\n"'+lastImageText.substring(0,800)+'"\\n\\nNow ask me: "Solve am" / "Explain am" / "Summarize am" — I go help you!'; }
      else { reply='✅ I don see your picture! 📸\\n\\nE be fine picture. Tell me wetin you want make I do with am:\\n\\n• "Describe am"\\n• "Solve am" - If na homework\\n• "How much be am?" - If na product\\n• "Make caption for am" - For Instagram/TikTok'; }
      el.querySelector('.msg-text').innerHTML=reply.replace(/\\n/g,'<br>')+'<br><button class="speak-btn" onclick="speakText(this.parentElement.innerText)">🔊 Listen</button>';
      saveToHistory('📸 [Picture] '+ (lastImageText?lastImageText.substring(0,100):'Picture'), reply);
      speakText(reply);
    }).catch(()=>{ let el=document.getElementById('imgAnalyzing'); if(el) el.querySelector('.msg-text').innerHTML='✅ I don see your picture! Tell me wetin you want make I do with am?'; });
  };
  reader.readAsDataURL(file);
  input.value='';
}
async function send(){
  let p=document.getElementById('prompt').value.trim();
  if(!p && !lastImageText) return;
  if(!p && lastImageText) p='Wetin dey this picture?';
  if(!isPremium&&todayCount>=10){openPremium();alert('You don use your 10 free chats for today! Go Premium ₦1,000 for unlimited.');return;}
  document.getElementById('welcome').style.display='none';
  let chat=document.getElementById('chat');
  chat.innerHTML+='<div class="msg user"><div class="avatar">👤</div><div class="msg-text">'+p.replace(/</g,'&lt;') + (lastImageUrl?'<br><img src="'+lastImageUrl+'" style="max-width:250px;border-radius:10px;margin-top:8px">':'') +'</div></div>';
  let id='ai'+Date.now();chat.innerHTML+='<div class="msg ai" id="'+id+'"><div class="avatar">⚡</div><div class="msg-text">'+(mode=='chat'?'Thinking...':'Generating video...')+'<br><div class="loader"></div></div></div>';
  document.getElementById('prompt').value='';chat.scrollTop=chat.scrollHeight;
  let fullPrompt=p;
  if(lastImageText){ fullPrompt='User uploaded a picture. Text inside picture: "'+lastImageText+'". User asks: '+p+' . Answer based on the picture text. If na maths, solve am step by step.'; }
  let url=mode=='chat'?'/chat':'/generate';
  let r=await fetch(url,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({prompt:fullPrompt})});
  let d=await r.json();let el=document.getElementById(id).querySelector('.msg-text');
  if(mode=='chat'){let reply=d.reply||'Error, try again';let safe=reply.replace(/</g,'&lt;');el.innerHTML=safe+'<br><button class="speak-btn" onclick="speakText(this.parentElement.innerText)">🔊 Listen</button>';speakText(reply);saveToHistory(p,reply);chatCount++;todayCount++;localStorage.setItem('darvex_chats',chatCount);localStorage.setItem('darvex_today',todayCount);updateStats();}else{if(d.video_url){el.innerHTML='Here is your video! ✅<br><video controls src="'+d.video_url+'"></video><br><a href="'+d.video_url+'" download>⬇️ Download Video</a>';videoCount++;localStorage.setItem('darvex_videos',videoCount);updateStats();}else{el.innerText='Video needs Replicate credit.';}}
  chat.scrollTop=chat.scrollHeight;
}
document.getElementById('prompt').addEventListener('keydown',e=>{if(e.key==='Enter'&&!e.shiftKey){e.preventDefault();send();}});
</script></body></html>
"""
@app.route('/')
def home(): return render_template_string(HTML)
@app.route('/stats')
def stats(): return jsonify(STATS)
@app.route('/chat', methods=['POST'])
def chat():
    try:
        STATS["chats"]+=1
        prompt = request.get_json().get('prompt','').strip()
        low = prompt.lower()
        lagos = pytz.timezone("Africa/Lagos")
        now = datetime.now(lagos)
        time_str = now.strftime("%I:%M:%S %p")
        date_str = now.strftime("%A, %d %B %Y")
        if any(x in low for x in ["what time","time is it","current time","time now"]):
            return jsonify({"reply": f"⏰ Current Time: {time_str}\n📅 Today's Date: {date_str}\n📍 Lagos, Nigeria (GMT+1)"})
        if any(x in low for x in ["what date","today's date","what day","date today","what is today"]):
            return jsonify({"reply": f"📅 Today is {date_str}\n⏰ Time now is {time_str} (Lagos Time)"})
        if "dashboard" in low:
            return jsonify({"reply": f"📊 DARVEX DASHBOARD:\n\n💬 Total Chats: {STATS['chats']}\n🎬 Videos Made: {STATS['videos']}\n📸 Pictures: {STATS['images']}\n⏰ Time: {time_str}\n📅 Date: {date_str}\n📍 Lagos, Nigeria\n🤖 Status: Online"})
        if low in ["hi","hello","hey","yo"]:
            return jsonify({"reply": f"Hi! ⚡ I'm Darvex AI!\n\n⏰ Time: {time_str}\n📅 Date: {date_str}\n\nHow can I help you today? Check Dashboard - everything dey there!"})
        if "how are you" in low:
            return jsonify({"reply": "I'm doing great, powered by Darvex! ⚡ How about you?"})
        if "who are you" in low or "your name" in low:
            return jsonify({"reply": "I'm Darvex AI! ⚡ A next-gen smart AI from Lagos, Nigeria. I can chat, read pictures, answer questions, help with homework, write stories, give business ideas, and make videos. Faster and sharper!"})
        if low in ["bye","goodbye"]:
            return jsonify({"reply": "Bye bye! 👋 Darvex go dey here when you need me. Take care! ⚡"})
        if "thank" in low:
            return jsonify({"reply": "You're welcome! ⚡ Anytime, na Darvex!"})
        try:
            m = re.findall(r"(\d+\s*[\+\-\*\/x]\s*\d+)", prompt.replace("x","*").replace("X","*"))
            if m and any(c in prompt for c in ["+","-","*","/","x","X"]):
                return jsonify({"reply": f"The answer is: {m[0]} = {eval(m[0])} ✅"})
        except: pass
        try:
            url = "https://text.pollinations.ai/" + urllib.parse.quote(prompt) + "?model=openai&system=" + urllib.parse.quote("You are Darvex AI, a very smart, fast, friendly AI from Lagos. Answer any question fully, clearly, in simple English. If user uploaded a picture with text, solve/explain it step by step. Keep answers short for voice, under 200 words.")
            r = requests.get(url, timeout=25, headers={"User-Agent":"Mozilla/5.0"})
            if r.status_code == 200 and len(r.text.strip()) > 20:
                txt = r.text.strip()
                if "tell me more" not in txt.lower():
                    return jsonify({"reply": txt})
        except: pass
        try:
            topic = prompt
            for w in ["who is","what is","what are","tell me about","explain","define","who was","what was","meaning of"]:
                if topic.lower().startswith(w):
                    topic = topic[len(w):].strip()
            topic = topic.replace("?","").strip()
            s = requests.get("https://en.wikipedia.org/w/api.php", params={"action":"query","list":"search","srsearch":topic,"format":"json","srlimit":1}, timeout=15, headers={"User-Agent":"DarvexAI/1.0"}).json()
            if s.get("query",{}).get("search"):
                title = s["query"]["search"][0]["title"]
                summ = requests.get(f"https://en.wikipedia.org/api/rest_v1/page/summary/{urllib.parse.quote(title)}", timeout=15, headers={"User-Agent":"DarvexAI/1.0"}).json()
                if summ.get("extract"):
                    return jsonify({"reply": f"Here's what Darvex knows about {title}:\n\n{summ['extract']}"})
        except: pass
        if "story" in low:
            return jsonify({"reply": "Here's a Darvex story:\n\nOnce in Lagos, there was a girl named Ada who had a big dream to build something great. People said it was impossible. But Ada used her phone, learned every day, and built Darvex! Now everybody knows her name.\n\nMoral: Start small, dream big, never stop!"})
        if "joke" in low:
            return jsonify({"reply": "Why did the phone go to school in Lagos? 😂 To get smarter like Darvex AI!"})
        if "business" in low or "money" in low:
            return jsonify({"reply": "Top 5 business ideas in Nigeria (Darvex Picks):\n\n1. Food business\n2. POS / Mobile Money\n3. Thrift clothes (Okrika)\n4. Phone accessories\n5. Data / Airtime selling"})
        if "god" in low:
            return jsonify({"reply": "God is believed by many people to be the Supreme Creator of the whole world - heaven and earth. Christians believe God created everything and loves us. Muslims call God Allah."})
        if "nigeria" in low:
            return jsonify({"reply": "Nigeria is the most populous country in Africa, with over 220 million people! Capital is Abuja, but Lagos is the biggest city. Nigeria is famous for Afrobeats, Nollywood, Jollof rice, and Super Eagles! 🇳🇬"})
        return jsonify({"reply": f"Okay, let's talk about: {prompt}\n\nThis is an important topic. Tell me - do you want: A) Simple explanation B) Example C) Story? Type A, B or C!"})
    except Exception as e:
        return jsonify({"reply": "Sorry, small network issue. Ask me again!"})
@app.route('/generate', methods=['POST'])
def generate():
    try:
        STATS["videos"]+=1
        prompt = request.get_json().get('prompt','')
        headers = {"Authorization": f"Bearer {REPLICATE_API_TOKEN}", "Content-Type":"application/json", "Prefer":"wait"}
        r = requests.post("https://api.replicate.com/v1/models/minimax/video-01/predictions", headers=headers, json={"input":{"prompt":prompt}})
        data = r.json(); pid = data.get('id')
        if not pid: return jsonify({"error": str(data.get('detail') or data.get('error') or data)})
        for _ in range(40):
            time.sleep(3)
            c = requests.get(f"https://api.replicate.com/v1/predictions/{pid}", headers=headers).json()
            if c.get('status')=='succeeded':
                out=c.get('output'); return jsonify({"video_url": out[0] if isinstance(out,list) else out})
            if c.get('status') in ['failed','canceled']: return jsonify({"error": "Failed"})
        return jsonify({"error":"Timeout"})
    except Exception as e: return jsonify({"error":str(e)})
if __name__=='__main__':
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)
