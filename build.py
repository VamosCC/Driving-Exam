#!/usr/bin/env python3
"""Build the driving exam H5 app with embedded question database."""

import json
import os
import re

BASE = os.path.dirname(os.path.abspath(__file__))

# Load question data
with open(os.path.join(BASE, "questions_embed.json"), "r", encoding="utf-8") as f:
    db_data = json.load(f)

db_json = json.dumps(db_data, ensure_ascii=False, separators=(",", ":"))

# Read the HTML template (JS part uses %DB_PLACEHOLDER% for data injection)
template_path = os.path.join(BASE, "template.html")

# Generate the full HTML by writing template + data
output_path = os.path.join(BASE, "index.html")

# We'll write the complete HTML directly, avoiding f-string issues with JS
# by building the JS code as raw strings

html_template = r'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1.0,maximum-scale=1.0,user-scalable=no">
<title>驾考闯关</title>
<style>
*{margin:0;padding:0;box-sizing:border-box}
:root{
  --green:#58CC02;--green-dark:#46a302;--green-light:#d7ffb8;
  --red:#FF4B4B;--red-dark:#ea2b2b;--red-light:#ffdfe0;
  --blue:#1CB0F6;--blue-dark:#1899d6;--blue-light:#ddf4ff;
  --purple:#CE82FF;--purple-dark:#a855e0;--purple-light:#f3e8ff;
  --orange:#FF9600;--orange-dark:#e08600;--orange-light:#fff3db;
  --gold:#FFC800;--gold-dark:#e0b000;
  --gray:#E5E5E5;--gray-dark:#AFAFAF;--gray-darker:#777;
  --bg:#131F24;--bg-card:#1A2E35;--bg-card2:#1F3640;
  --text:#fff;--text-dim:#8B9CA5;
  --radius:16px;--radius-sm:12px;
}
html,body{height:100%;overflow:hidden}
body{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;background:var(--bg);color:var(--text);display:flex;justify-content:center}
#app{width:100%;max-width:420px;height:100%;position:relative;overflow:hidden;display:flex;flex-direction:column}

.header{display:flex;align-items:center;justify-content:space-between;padding:12px 20px;background:var(--bg);position:relative;z-index:10}
.header .hearts{display:flex;gap:4px;align-items:center}
.header .hearts svg{width:28px;height:28px}
.header .hearts span{font-weight:700;font-size:18px;margin-left:4px}
.header .streak{display:flex;align-items:center;gap:4px;background:var(--orange);color:#fff;padding:4px 12px;border-radius:20px;font-weight:700;font-size:14px;border-bottom:3px solid var(--orange-dark)}
.header .gems{display:flex;align-items:center;gap:4px;font-weight:700;font-size:16px;color:var(--blue)}

.page{flex:1;overflow-y:auto;overflow-x:hidden;padding:0 20px 100px;display:none;scroll-behavior:smooth}
.page.active{display:block}

.home-logo{text-align:center;padding:40px 0 20px}
.home-logo h1{font-size:32px;font-weight:800;background:linear-gradient(135deg,var(--green),var(--blue));-webkit-background-clip:text;-webkit-text-fill-color:transparent}
.home-logo p{color:var(--text-dim);margin-top:8px;font-size:14px}
.home-stats{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin:20px 0}
.stat-card{background:var(--bg-card);border-radius:var(--radius);padding:16px;text-align:center}
.stat-card .num{font-size:28px;font-weight:800}
.stat-card .label{font-size:12px;color:var(--text-dim);margin-top:4px}
.home-menu{display:flex;flex-direction:column;gap:12px;margin-top:20px}
.menu-btn{display:flex;align-items:center;gap:16px;background:var(--bg-card);border-radius:var(--radius);padding:20px;cursor:pointer;border:none;color:var(--text);font-size:16px;font-weight:700;text-align:left;width:100%;transition:transform .1s}
.menu-btn:active{transform:scale(0.97)}
.menu-btn .icon{width:48px;height:48px;border-radius:12px;display:flex;align-items:center;justify-content:center;font-size:24px;flex-shrink:0}
.menu-btn .arrow{margin-left:auto;font-size:20px;color:var(--gray-dark)}

.map-title{font-size:24px;font-weight:800;padding:20px 0 8px}
.map-progress{color:var(--text-dim);font-size:14px;margin-bottom:16px}
.chapter-label{font-size:16px;font-weight:700;color:var(--text-dim);margin:20px 0 12px;padding-left:4px}
.level-path{display:flex;flex-direction:column;gap:0;position:relative;padding-left:28px}
.level-path::before{content:'';position:absolute;left:16px;top:24px;bottom:24px;width:4px;background:var(--bg-card2);border-radius:4px}
.level-node{display:flex;align-items:center;gap:16px;padding:10px 16px;margin:4px 0;border-radius:var(--radius);background:var(--bg-card);cursor:pointer;border:none;color:var(--text);text-align:left;width:100%;transition:all .15s;position:relative}
.level-node:active{transform:scale(0.97)}
.level-node.locked{opacity:0.5;cursor:not-allowed}
.level-node.locked:active{transform:none}
.level-node .node-icon{width:48px;height:48px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:20px;font-weight:800;flex-shrink:0;position:relative;z-index:1}
.level-node .node-icon.active{background:var(--green);border-bottom:4px solid var(--green-dark)}
.level-node .node-icon.completed{background:var(--gold);border-bottom:4px solid var(--gold-dark);color:#333}
.level-node .node-icon.locked{background:var(--gray);border-bottom:4px solid var(--gray-dark);color:#666}
.level-node .node-info{flex:1}
.level-node .node-title{font-weight:700;font-size:15px}
.level-node .node-sub{font-size:12px;color:var(--text-dim);margin-top:2px}
.level-node .stars{display:flex;gap:2px}
.level-node .stars svg{width:20px;height:20px}
.level-node .crown{position:absolute;right:12px;top:-4px;font-size:22px}

.quiz-container{padding:20px 0}
.quiz-progress-bar{width:100%;height:16px;background:var(--bg-card);border-radius:10px;overflow:hidden;margin-bottom:16px}
.quiz-progress-fill{height:100%;background:var(--green);border-radius:10px;transition:width .3s}
.quiz-timer{display:flex;justify-content:center;margin-bottom:16px}
.quiz-timer-bar{width:200px;height:8px;background:var(--bg-card);border-radius:8px;overflow:hidden}
.quiz-timer-fill{height:100%;background:var(--green);border-radius:8px;transition:width .1s linear,background .3s}
.quiz-timer-fill.warning{background:var(--orange)}
.quiz-timer-fill.danger{background:var(--red)}
.quiz-question{font-size:17px;font-weight:600;line-height:1.6;margin-bottom:20px;padding:16px;background:var(--bg-card);border-radius:var(--radius)}
.quiz-img{width:100%;max-height:220px;object-fit:contain;border-radius:10px;margin:10px 0 4px;background:#0d1a1f;display:block}
.quiz-img-wrap{text-align:center;margin-bottom:4px}
.quiz-type-badge{display:inline-block;font-size:11px;padding:2px 8px;border-radius:10px;margin-bottom:8px;font-weight:700}
.quiz-type-badge.single{background:var(--blue-light);color:var(--blue-dark)}
.quiz-type-badge.judge{background:var(--purple-light);color:var(--purple-dark)}
.quiz-type-badge.multi{background:var(--orange-light);color:var(--orange-dark)}
.quiz-options{display:flex;flex-direction:column;gap:10px}
.quiz-option{display:flex;align-items:center;gap:12px;padding:14px 16px;background:var(--bg-card);border:2px solid transparent;border-radius:var(--radius-sm);cursor:pointer;font-size:15px;font-weight:500;transition:all .15s;min-height:52px}
.quiz-option:active{transform:scale(0.98)}
.quiz-option .opt-letter{width:32px;height:32px;border-radius:50%;background:var(--bg-card2);display:flex;align-items:center;justify-content:center;font-weight:700;font-size:14px;flex-shrink:0}
.quiz-option.selected{border-color:var(--blue);background:var(--blue-light)}
.quiz-option.selected .opt-letter{background:var(--blue);color:#fff}
.quiz-option.correct{border-color:var(--green);background:var(--green-light);animation:popIn .3s}
.quiz-option.correct .opt-letter{background:var(--green);color:#fff}
.quiz-option.wrong{border-color:var(--red);background:var(--red-light);animation:shake .4s}
.quiz-option.wrong .opt-letter{background:var(--red);color:#fff}
.quiz-option.disabled{pointer-events:none;opacity:0.6}
.quiz-option.show-correct{border-color:var(--green);opacity:1!important}
.quiz-option.show-correct .opt-letter{background:var(--green);color:#fff}
.quiz-confirm{display:none;margin-top:16px;padding:14px;background:var(--green);color:#fff;border:none;border-radius:var(--radius);font-size:16px;font-weight:700;cursor:pointer;width:100%;border-bottom:4px solid var(--green-dark)}
.quiz-confirm:active{transform:scale(0.97)}
.quiz-confirm.visible{display:block}
.quiz-explanation{display:none;margin-top:16px;padding:16px;background:var(--bg-card);border-radius:var(--radius);border-left:4px solid var(--blue);font-size:14px;line-height:1.6;color:var(--text-dim)}
.quiz-explanation.visible{display:block;animation:fadeIn .3s}
.quiz-next{display:none;margin-top:12px;padding:14px;background:var(--blue);color:#fff;border:none;border-radius:var(--radius);font-size:16px;font-weight:700;cursor:pointer;width:100%;border-bottom:4px solid var(--blue-dark)}
.quiz-next:active{transform:scale(0.97)}
.quiz-next.visible{display:block}

.result-container{text-align:center;padding:40px 20px}
.result-icon{font-size:80px;margin-bottom:16px;animation:bounceIn .6s}
.result-title{font-size:28px;font-weight:800;margin-bottom:8px}
.result-subtitle{color:var(--text-dim);font-size:15px;margin-bottom:24px}
.result-stars{display:flex;justify-content:center;gap:8px;margin-bottom:24px}
.result-stars svg{width:48px;height:48px;animation:starPop .4s}
.result-stats{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-bottom:24px}
.result-stat{background:var(--bg-card);border-radius:var(--radius);padding:16px}
.result-stat .val{font-size:24px;font-weight:800}
.result-stat .lbl{font-size:12px;color:var(--text-dim);margin-top:4px}
.result-btn{width:100%;padding:16px;border:none;border-radius:var(--radius);font-size:16px;font-weight:700;cursor:pointer;margin-bottom:12px;color:#fff;border-bottom:4px solid}
.result-btn:active{transform:scale(0.97)}
.result-btn.continue{background:var(--green);border-bottom-color:var(--green-dark)}
.result-btn.retry{background:var(--orange);border-bottom-color:var(--orange-dark)}
.result-btn.home{background:var(--bg-card2);border-bottom-color:var(--gray-dark)}

.wrong-list{display:flex;flex-direction:column;gap:12px;padding-top:16px}
.wrong-item{background:var(--bg-card);border-radius:var(--radius);padding:16px;border-left:4px solid var(--red)}
.wrong-item .wi-q{font-size:14px;font-weight:600;line-height:1.5;margin-bottom:8px}
.wrong-item .wi-info{font-size:12px;color:var(--text-dim);line-height:1.5}
.wrong-item .wi-info span{color:var(--green);font-weight:600}
.wrong-item .wi-info .wrong-ans{color:var(--red);font-weight:600}
.wrong-item .wi-exp{font-size:12px;color:var(--text-dim);margin-top:8px;padding-top:8px;border-top:1px solid var(--bg-card2);line-height:1.5}

.ach-list{display:flex;flex-direction:column;gap:12px;padding-top:16px}
.ach-item{display:flex;align-items:center;gap:14px;background:var(--bg-card);border-radius:var(--radius);padding:16px}
.ach-item.locked{opacity:0.4}
.ach-item .ach-icon{width:48px;height:48px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:24px;flex-shrink:0}
.ach-item .ach-info{flex:1}
.ach-item .ach-name{font-weight:700;font-size:15px}
.ach-item .ach-desc{font-size:12px;color:var(--text-dim);margin-top:2px}

.xp-float{position:fixed;font-size:24px;font-weight:800;color:var(--gold);pointer-events:none;z-index:100;animation:xpUp 1s forwards}
.xp-float.streak{font-size:18px;color:var(--orange)}
.confetti{position:fixed;top:0;left:0;width:100%;height:100%;pointer-events:none;z-index:200}

.bottom-nav{display:flex;position:absolute;bottom:0;left:0;right:0;background:var(--bg);border-top:1px solid var(--bg-card2);padding:8px 0;padding-bottom:max(8px,env(safe-area-inset-bottom));z-index:10}
.nav-btn{flex:1;display:flex;flex-direction:column;align-items:center;gap:2px;padding:8px 0;background:none;border:none;color:var(--gray-dark);font-size:10px;font-weight:600;cursor:pointer}
.nav-btn.active{color:var(--green)}
.nav-btn svg{width:24px;height:24px}

@keyframes popIn{0%{transform:scale(0.8);opacity:0}100%{transform:scale(1);opacity:1}}
@keyframes shake{0%,100%{transform:translateX(0)}25%{transform:translateX(-8px)}75%{transform:translateX(8px)}}
@keyframes fadeIn{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:translateY(0)}}
@keyframes bounceIn{0%{transform:scale(0);opacity:0}50%{transform:scale(1.2)}70%{transform:scale(0.9)}100%{transform:scale(1);opacity:1}}
@keyframes starPop{0%{transform:scale(0) rotate(-30deg);opacity:0}60%{transform:scale(1.3) rotate(10deg)}100%{transform:scale(1) rotate(0);opacity:1}}
@keyframes xpUp{0%{opacity:1;transform:translateY(0) scale(1)}100%{opacity:0;transform:translateY(-60px) scale(1.2)}}
@keyframes heartBeat{0%,100%{transform:scale(1)}50%{transform:scale(1.3)}}
@keyframes confettiFall{0%{transform:translateY(-10px) rotate(0deg);opacity:1}100%{transform:translateY(100vh) rotate(720deg);opacity:0}}

.empty-state{text-align:center;padding:60px 20px;color:var(--text-dim)}
.empty-state .icon{font-size:64px;margin-bottom:16px}
.empty-state p{font-size:15px}

.page::-webkit-scrollbar{width:4px}
.page::-webkit-scrollbar-track{background:transparent}
.page::-webkit-scrollbar-thumb{background:var(--bg-card2);border-radius:4px}
</style>
</head>
<body>
<div id="app">
  <div class="header">
    <div class="hearts" id="heartsDisplay"></div>
    <div class="streak" id="streakDisplay" style="display:none">&#x1F525; <span>0</span></div>
    <div class="gems">&#x1F48E; <span id="xpDisplay">0</span></div>
  </div>

  <div class="page active" id="homePage">
    <div class="home-logo">
      <h1>&#x1F697; 驾考闯关</h1>
      <p>游戏化学习 &middot; 轻松过驾考</p>
    </div>
    <div class="home-stats">
      <div class="stat-card"><div class="num" id="homeLevels" style="color:var(--green)">0</div><div class="label">已通关卡</div></div>
      <div class="stat-card"><div class="num" id="homeAccuracy" style="color:var(--blue)">0%</div><div class="label">正确率</div></div>
      <div class="stat-card"><div class="num" id="homeStreak" style="color:var(--orange)">0</div><div class="label">最长连击</div></div>
      <div class="stat-card"><div class="num" id="homeWrong" style="color:var(--red)">0</div><div class="label">错题数</div></div>
    </div>
    <div class="home-menu">
      <button class="menu-btn" onclick="showPage('mapPage','ky1')">
        <div class="icon" style="background:var(--green-light);color:var(--green-dark)">&#x1F4D8;</div>
        <div><div>科目一</div><div style="font-size:12px;color:var(--text-dim);font-weight:400" id="ky1Info">交通法规</div></div>
        <span class="arrow">&#x203A;</span>
      </button>
      <button class="menu-btn" onclick="showPage('mapPage','ky4')">
        <div class="icon" style="background:var(--blue-light);color:var(--blue-dark)">&#x1F4D7;</div>
        <div><div>科目四</div><div style="font-size:12px;color:var(--text-dim);font-weight:400" id="ky4Info">安全文明</div></div>
        <span class="arrow">&#x203A;</span>
      </button>
      <button class="menu-btn" onclick="showPage('wrongPage')">
        <div class="icon" style="background:var(--red-light);color:var(--red)">&#x1F4DD;</div>
        <div><div>错题本</div><div style="font-size:12px;color:var(--text-dim);font-weight:400" id="wrongCount">0 道错题</div></div>
        <span class="arrow">&#x203A;</span>
      </button>
      <button class="menu-btn" onclick="showPage('achPage')">
        <div class="icon" style="background:var(--purple-light);color:var(--purple-dark)">&#x1F3C6;</div>
        <div><div>成就</div><div style="font-size:12px;color:var(--text-dim);font-weight:400" id="achCount">0/10</div></div>
        <span class="arrow">&#x203A;</span>
      </button>
    </div>
  </div>

  <div class="page" id="mapPage">
    <div style="display:flex;align-items:center;gap:12px;padding:16px 0">
      <button onclick="showPage('homePage')" style="background:none;border:none;color:var(--text);font-size:24px;cursor:pointer">&larr;</button>
      <div class="map-title" id="mapTitle">科目一</div>
    </div>
    <div class="map-progress" id="mapProgress">已完成 0/0 关</div>
    <div id="mapContent"></div>
  </div>

  <div class="page" id="quizPage">
    <div class="quiz-container">
      <div style="display:flex;align-items:center;gap:12px;margin-bottom:16px">
        <button onclick="quitQuiz()" style="background:none;border:none;color:var(--text);font-size:20px;cursor:pointer">&#x2715;</button>
        <div class="quiz-progress-bar"><div class="quiz-progress-fill" id="quizProgress"></div></div>
        <span id="quizCount" style="font-size:14px;font-weight:700;color:var(--text-dim);white-space:nowrap">1/5</span>
      </div>
      <div class="quiz-timer"><div class="quiz-timer-bar"><div class="quiz-timer-fill" id="timerBar"></div></div></div>
      <div id="quizContent"></div>
    </div>
  </div>

  <div class="page" id="resultPage">
    <div class="result-container" id="resultContent"></div>
  </div>

  <div class="page" id="wrongPage">
    <div style="display:flex;align-items:center;gap:12px;padding:16px 0">
      <button onclick="showPage('homePage')" style="background:none;border:none;color:var(--text);font-size:24px;cursor:pointer">&larr;</button>
      <div class="map-title">错题本</div>
    </div>
    <div id="wrongContent"></div>
  </div>

  <div class="page" id="achPage">
    <div style="display:flex;align-items:center;gap:12px;padding:16px 0">
      <button onclick="showPage('homePage')" style="background:none;border:none;color:var(--text);font-size:24px;cursor:pointer">&larr;</button>
      <div class="map-title">成就</div>
    </div>
    <div class="ach-list" id="achContent"></div>
  </div>

  <div class="bottom-nav">
    <button class="nav-btn active" onclick="navTo('home')">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M3 9l9-7 9 7v11a2 2 0 01-2 2H5a2 2 0 01-2-2z"/></svg>
      首页
    </button>
    <button class="nav-btn" onclick="navTo('ky1')">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M4 19.5A2.5 2.5 0 016.5 17H20"/><path d="M6.5 2H20v20H6.5A2.5 2.5 0 014 19.5v-15A2.5 2.5 0 016.5 2z"/></svg>
      科一
    </button>
    <button class="nav-btn" onclick="navTo('ky4')">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M4 19.5A2.5 2.5 0 016.5 17H20"/><path d="M6.5 2H20v20H6.5A2.5 2.5 0 014 19.5v-15A2.5 2.5 0 016.5 2z"/></svg>
      科四
    </button>
  </div>
</div>

<script>
const DB=__DB_PLACEHOLDER__;

let state = loadState();
function defaultState(){return {xp:0,streak:0,maxStreak:0,totalCorrect:0,totalWrong:0,hearts:5,ky1:{},ky4:{},wrong:[],achievements:{}}}
function loadState(){try{const s=JSON.parse(localStorage.getItem('drivingExam3'));if(s)return s}catch(e){}return defaultState()}
function saveState(){localStorage.setItem('drivingExam3',JSON.stringify(state))}

function $(id){return document.getElementById(id)}
function shuffle(a){const b=[...a];for(let i=b.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[b[i],b[j]]=[b[j],b[i]]}return b}
function letterOf(i){return 'ABCDEFGH'[i]}
function starSVG(filled){return filled?'<svg viewBox="0 0 24 24" fill="#FFC800" stroke="#FFC800" stroke-width="1"><path d="M12 2l3.09 6.26L22 9.27l-5 4.87 1.18 6.88L12 17.77l-6.18 3.25L7 14.14 2 9.27l6.91-1.01L12 2z"/></svg>':'<svg viewBox="0 0 24 24" fill="none" stroke="#555" stroke-width="1"><path d="M12 2l3.09 6.26L22 9.27l-5 4.87 1.18 6.88L12 17.77l-6.18 3.25L7 14.14 2 9.27l6.91-1.01L12 2z"/></svg>'}
function heartSVG(full){return full?'<svg viewBox="0 0 24 24" fill="#FF4B4B" stroke="#FF4B4B" stroke-width="1"><path d="M20.84 4.61a5.5 5.5 0 00-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 00-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 000-7.78z"/></svg>':'<svg viewBox="0 0 24 24" fill="none" stroke="#555" stroke-width="1"><path d="M20.84 4.61a5.5 5.5 0 00-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 00-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 000-7.78z"/></svg>'}

function showPage(pageId, subject){
  document.querySelectorAll('.page').forEach(function(p){p.classList.remove('active')});
  $(pageId).classList.add('active');
  document.querySelectorAll('.nav-btn').forEach(function(b,i){b.classList.toggle('active',i===0)});
  if(pageId==='homePage') updateHome();
  if(pageId==='mapPage') renderMap(subject||'ky1');
  if(pageId==='wrongPage') renderWrongBook();
  if(pageId==='achPage') renderAchievements();
}
function navTo(key){if(key==='home') showPage('homePage'); else showPage('mapPage',key)}

function updateHome(){
  var allState = Object.assign({}, state.ky1, state.ky4);
  var keys = Object.keys(allState);
  var completed=0;
  keys.forEach(function(k){if(allState[k]&&allState[k].stars>0)completed++});
  var total=state.totalCorrect+state.totalWrong;
  var acc=total?Math.round(state.totalCorrect/total*100):0;
  $('homeLevels').textContent=completed;
  $('homeAccuracy').textContent=acc+'%';
  $('homeStreak').textContent=state.maxStreak;
  $('homeWrong').textContent=state.wrong.length;
  $('wrongCount').textContent=state.wrong.length+' 道错题';
  var unlocked=0;
  Object.keys(state.achievements).forEach(function(k){if(state.achievements[k])unlocked++});
  $('achCount').textContent=unlocked+'/10';
  updateHearts();
  $('xpDisplay').textContent=state.xp;
  updateStreak();
  // Update subject info
  $('ky1Info').textContent='交通法规 · '+DB.ky1.length+'题 · '+countLevels('ky1')+'关';
  $('ky4Info').textContent='安全文明 · '+DB.ky4.length+'题 · '+countLevels('ky4')+'关';
}
function countLevels(subject){
  var chs=DB['chapters_'+subject];
  var n=0;chs.forEach(function(c){n+=c.levels});return n;
}
function updateHearts(){
  var h='';for(var i=0;i<5;i++) h+=heartSVG(i<state.hearts);
  $('heartsDisplay').innerHTML=h+'<span>'+state.hearts+'</span>';
}
function updateStreak(){
  var sd=$('streakDisplay');
  if(state.streak>=3){sd.style.display='flex';sd.querySelector('span').textContent=state.streak}else sd.style.display='none';
}

var currentSubject='ky1';
function renderMap(subject){
  currentSubject=subject;
  var chapters=DB['chapters_'+subject];
  var questions=DB[subject];
  var subState=state[subject];
  $('mapTitle').textContent=subject==='ky1'?'科目一 · 交通法规':'科目四 · 安全文明';
  
  var totalLevels=0,completedLevels=0;
  chapters.forEach(function(c){totalLevels+=c.levels;for(var i=0;i<c.levels;i++){var k=c.name+'_'+i;if(subState[k]&&subState[k].stars>0)completedLevels++}});
  $('mapProgress').textContent='已完成 '+completedLevels+'/'+totalLevels+' 关';
  
  var html='';
  var globalIdx=0;
  chapters.forEach(function(ch, ci){
    html+='<div class="chapter-label">'+ch.name+' ('+ch.count+'题)</div><div class="level-path">';
    
    for(var lv=0;lv<ch.levels;lv++){
      var key=ch.name+'_'+lv;
      var lvState=subState[key]||{stars:0,completed:false};
      
      var reallyUnlocked=false;
      if(ci===0&&lv===0) reallyUnlocked=true;
      else if(lv>0){var prevKey=ch.name+'_'+(lv-1);if(subState[prevKey]&&subState[prevKey].stars>0)reallyUnlocked=true}
      else if(ci>0){
        var prevCh=chapters[ci-1];
        var prevChKey=prevCh.name+'_'+(prevCh.levels-1);
        if(subState[prevChKey]&&subState[prevChKey].stars>0)reallyUnlocked=true;
      }
      
      var perLevel=5;
      var qRange=(lv*perLevel+1)+'-'+((lv+1)*perLevel);
      var starsHtml='';for(var s=0;s<3;s++) starsHtml+=starSVG(s<lvState.stars);
      var iconClass=lvState.completed?'completed':reallyUnlocked?'active':'locked';
      var iconText=lvState.completed?'\u2605':reallyUnlocked?''+(globalIdx+1):'\uD83D\uDD12';
      
      var onclickAttr='';
      if(reallyUnlocked){
        onclickAttr=" onclick=\"startLevel('"+subject+"','"+key.replace(/'/g,"\\'")+"')\"";
      }
      
      html+='<button class="level-node'+(reallyUnlocked?'':' locked')+'"'+onclickAttr+'>';
      html+='<div class="node-icon '+iconClass+'">'+iconText+'</div>';
      html+='<div class="node-info"><div class="node-title">第'+(globalIdx+1)+'关</div><div class="node-sub">第'+qRange+'题</div></div>';
      html+='<div class="stars">'+starsHtml+'</div>';
      if(lvState.stars===3) html+='<div class="crown">\uD83D\uDC51</div>';
      html+='</button>';
      globalIdx++;
    }
    html+='</div>';
  });
  $('mapContent').innerHTML=html;
}

var quiz={questions:[],current:0,correct:0,heartsLost:0,timer:null,timeLeft:0,streak:0,subject:'',levelKey:'',answered:false,selectedIdx:-1,multiSelected:null};

function startLevel(subject,levelKey){
  if(state.hearts<=0){alert('\u274C 生命值不足！请等待恢复');return}
  currentSubject=subject;
  quiz={questions:[],current:0,correct:0,heartsLost:0,timer:null,timeLeft:0,streak:0,subject:subject,levelKey:levelKey,answered:false,selectedIdx:-1,multiSelected:null};
  
  var last_=levelKey.lastIndexOf('_');
  var chapter=levelKey.substring(0,last_);
  var level=parseInt(levelKey.substring(last_+1));
  
  var allQ=DB[subject].filter(function(q){return q.c===chapter});
  var shuffled=shuffle(allQ);
  var perLevel=5;
  quiz.questions=shuffled.slice(level*perLevel,(level+1)*perLevel);
  
  if(quiz.questions.length===0){alert('该章节暂无题目');return}
  quiz.streak=state.streak;
  showPage('quizPage');
  renderQuestion();
}

function renderQuestion(){
  var q=quiz.questions[quiz.current];
  var total=quiz.questions.length;
  $('quizProgress').style.width=((quiz.current)/total*100)+'%';
  $('quizCount').textContent=(quiz.current+1)+'/'+total;
  
  var typeLabels={single:'单选题',judge:'判断题',multi:'多选题'};
  var html='<div class="quiz-type-badge '+q.t+'">'+typeLabels[q.t]+'</div>';
  if(q.p){
    html+='<div class="quiz-img-wrap"><img class="quiz-img" src="images/'+q.p+'" alt="题目示意图" onerror="this.style.display=\'none\'"></div>';
  }
  html+='<div class="quiz-question">'+q.q+'</div>';
  html+='<div class="quiz-options" id="optionsContainer">';
  q.o.forEach(function(opt,i){
    html+='<div class="quiz-option" data-idx="'+i+'" onclick="selectOption(this,'+i+')">';
    html+='<div class="opt-letter">'+letterOf(i)+'</div>';
    html+='<div>'+opt+'</div></div>';
  });
  html+='</div>';
  html+='<button class="quiz-confirm" id="confirmBtn" onclick="submitAnswer()">确认提交</button>';
  html+='<div class="quiz-explanation" id="explanation">'+(q.e||'')+'</div>';
  html+='<button class="quiz-next" id="nextBtn" onclick="nextQuestion()">下一题</button>';
  $('quizContent').innerHTML=html;
  startTimer(q.t);
}

function selectOption(el,idx){
  if(quiz.answered) return;
  var q=quiz.questions[quiz.current];
  if(q.t==='multi'){
    el.classList.toggle('selected');
    quiz.multiSelected=quiz.multiSelected||[];
    var pos=quiz.multiSelected.indexOf(idx);
    if(pos>=0) quiz.multiSelected.splice(pos,1); else quiz.multiSelected.push(idx);
    var btn=$('confirmBtn');
    btn.classList.toggle('visible',quiz.multiSelected.length>0);
  } else {
    document.querySelectorAll('.quiz-option').forEach(function(o){o.classList.remove('selected')});
    el.classList.add('selected');
    quiz.selectedIdx=idx;
    setTimeout(function(){submitAnswer()},300);
  }
}

function submitAnswer(){
  if(quiz.answered) return;
  quiz.answered=true;
  clearInterval(quiz.timer);
  
  var q=quiz.questions[quiz.current];
  var isCorrect=false;
  var selectedIdx;
  
  if(q.t==='multi'){
    selectedIdx=quiz.multiSelected||[];
    var correctAns=Array.isArray(q.a)?q.a.slice().sort():[q.a];
    var selected=selectedIdx.slice().sort();
    isCorrect=JSON.stringify(correctAns)===JSON.stringify(selected);
  } else {
    selectedIdx=quiz.selectedIdx;
    isCorrect=selectedIdx===q.a;
  }
  
  var options=document.querySelectorAll('.quiz-option');
  var correctArr=Array.isArray(q.a)?q.a:[q.a];
  options.forEach(function(o){
    var idx=parseInt(o.dataset.idx);
    o.classList.add('disabled');
    if(q.t==='multi'){
      if(correctArr.indexOf(idx)>=0) o.classList.add('show-correct');
      if(selectedIdx.indexOf(idx)>=0&&correctArr.indexOf(idx)<0) o.classList.add('wrong');
    } else {
      if(idx===q.a) o.classList.add('correct');
      if(idx===selectedIdx&&!isCorrect) o.classList.add('wrong');
    }
  });
  
  $('explanation').classList.add('visible');
  $('nextBtn').classList.add('visible');
  if(q.t==='multi') $('confirmBtn').classList.remove('visible');
  
  if(isCorrect){
    quiz.correct++;quiz.streak++;
    if(quiz.streak>state.maxStreak){state.maxStreak=quiz.streak}
    state.streak=quiz.streak;state.totalCorrect++;
    var xpGain=10;if(quiz.streak>=3) xpGain+=quiz.streak*2;
    state.xp+=xpGain;
    showXPFloat(xpGain);
    if(quiz.streak>=3) showStreakFloat(quiz.streak);
  } else {
    quiz.streak=0;state.streak=0;state.totalWrong++;state.hearts--;quiz.heartsLost++;
    var wrongEntry={q:q.q,o:q.o,correctAns:q.a,yourAns:q.t==='multi'?selectedIdx:selectedIdx,exp:q.e,t:q.t,c:q.c,p:q.p||''};
    var hasWrong=false;
    state.wrong.forEach(function(w){if(w.q===q.q)hasWrong=true});
    if(!hasWrong) state.wrong.push(wrongEntry);
    var heartsEl=$('heartsDisplay');heartsEl.style.animation='heartBeat .3s';
    setTimeout(function(){heartsEl.style.animation=''},300);
    if(state.hearts<=0){saveState();updateHearts();updateStreak();setTimeout(function(){showResult(false)},800);return}
  }
  saveState();updateHearts();updateStreak();checkAchievements();
}

function nextQuestion(){
  quiz.answered=false;quiz.selectedIdx=-1;quiz.multiSelected=null;
  if(state.hearts<=0){showResult(false);return}
  quiz.current++;
  if(quiz.current>=quiz.questions.length) showResult(true);
  else renderQuestion();
}

function startTimer(type){
  clearInterval(quiz.timer);
  var maxTime=type==='judge'?20:type==='multi'?35:25;
  quiz.timeLeft=maxTime;
  var bar=$('timerBar');bar.className='quiz-timer-fill';bar.style.width='100%';
  quiz.timer=setInterval(function(){
    quiz.timeLeft-=0.1;var pct=(quiz.timeLeft/maxTime)*100;
    bar.style.width=pct+'%';
    bar.className='quiz-timer-fill'+(pct<20?' danger':pct<40?' warning':'');
    if(quiz.timeLeft<=0){clearInterval(quiz.timer);if(!quiz.answered) timeUp()}
  },100);
}

function timeUp(){
  quiz.answered=true;
  var q=quiz.questions[quiz.current];
  quiz.streak=0;state.streak=0;state.totalWrong++;state.hearts--;quiz.heartsLost++;
  var wrongEntry={q:q.q,o:q.o,correctAns:q.a,yourAns:'超时',exp:q.e,t:q.t,c:q.c,p:q.p||''};
  var hasWrong=false;
  state.wrong.forEach(function(w){if(w.q===q.q)hasWrong=true});
  if(!hasWrong) state.wrong.push(wrongEntry);
  var options=document.querySelectorAll('.quiz-option');
  var correctArr=Array.isArray(q.a)?q.a:[q.a];
  options.forEach(function(o){var idx=parseInt(o.dataset.idx);o.classList.add('disabled');if(correctArr.indexOf(idx)>=0) o.classList.add('show-correct')});
  $('explanation').classList.add('visible');
  $('explanation').innerHTML='<span style="color:var(--red)">⏰ 超时了！</span><br>'+(q.e||'');
  $('nextBtn').classList.add('visible');
  saveState();updateHearts();updateStreak();
  if(state.hearts<=0) setTimeout(function(){showResult(false)},800);
}

function quitQuiz(){clearInterval(quiz.timer);state.streak=quiz.streak;saveState();showPage('mapPage',quiz.subject)}

function showXPFloat(xp){
  var el=document.createElement('div');el.className='xp-float';el.textContent='+'+xp+' XP';
  el.style.left=Math.random()*60+20+'%';el.style.top='40%';
  document.body.appendChild(el);setTimeout(function(){el.remove()},1000);
}
function showStreakFloat(n){
  var el=document.createElement('div');el.className='xp-float streak';el.textContent='\uD83D\uDD25 '+n+' 连击！';
  el.style.left=Math.random()*60+20+'%';el.style.top='50%';
  document.body.appendChild(el);setTimeout(function(){el.remove()},1000);
}

function showResult(completed){
  clearInterval(quiz.timer);
  var total=quiz.questions.length;var correct=quiz.correct;
  var pct=Math.round(correct/total*100);
  var stars=pct===100?3:pct>=80?2:pct>0?1:0;
  
  if(completed){
    if(!state[quiz.subject]) state[quiz.subject]={};
    var prev=state[quiz.subject][quiz.levelKey]||{stars:0};
    if(stars>prev.stars) state[quiz.subject][quiz.levelKey]={stars:stars,completed:true};
    state.xp+=stars*20;
    saveState();
  }
  startHeartRecovery();
  
  var resultEmoji=completed?(stars===3?'\uD83C\uDF89':stars>=2?'\uD83D\uDE04':'\uD83D\uDC4D'):'\uD83D\uDC94';
  var resultTitle=completed?(stars===3?'完美通关！':stars>=2?'恭喜过关！':'勉强过关'):'闯关失败';
  var resultSub=completed?'答对 '+correct+'/'+total+' 题，正确率 '+pct+'%':'生命值耗尽，再接再厉！';
  
  var html='<div class="result-icon">'+resultEmoji+'</div>';
  html+='<div class="result-title">'+resultTitle+'</div>';
  html+='<div class="result-subtitle">'+resultSub+'</div>';
  
  html+='<div class="result-stars">';
  for(var i=0;i<3;i++) html+='<div style="animation-delay:'+(i*0.15)+'s">'+starSVG(i<stars)+'</div>';
  html+='</div>';
  
  html+='<div class="result-stats">';
  html+='<div class="result-stat"><div class="val" style="color:var(--green)">'+correct+'</div><div class="lbl">答对</div></div>';
  html+='<div class="result-stat"><div class="val" style="color:var(--red)">'+(total-correct)+'</div><div class="lbl">答错</div></div>';
  html+='<div class="result-stat"><div class="val" style="color:var(--gold)">+'+(stars*20+correct*10)+'</div><div class="lbl">获得XP</div></div>';
  html+='<div class="result-stat"><div class="val" style="color:var(--orange)">\uD83D\uDD25'+quiz.streak+'</div><div class="lbl">本次最长连击</div></div>';
  html+='</div>';
  
  if(completed) html+='<button class="result-btn continue" onclick="continueNext()">继续闯关</button>';
  html+='<button class="result-btn retry" onclick="retryLevel()">重新挑战</button>';
  html+='<button class="result-btn home" onclick="showPage(\'mapPage\',quiz.subject)">返回地图</button>';
  
  $('resultContent').innerHTML=html;
  showPage('resultPage');
  if(stars===3) launchConfetti();
}

function continueNext(){
  var chapters=DB['chapters_'+quiz.subject];
  var last_=quiz.levelKey.lastIndexOf('_');
  var chapter=quiz.levelKey.substring(0,last_);
  var level=parseInt(quiz.levelKey.substring(last_+1));
  var chIdx=-1;
  chapters.forEach(function(c,i){if(c.name===chapter)chIdx=i});
  if(chIdx>=0){
    var ch=chapters[chIdx];
    if(level+1<ch.levels){startLevel(quiz.subject,chapter+'_'+(level+1));return}
    if(chIdx+1<chapters.length){var nextCh=chapters[chIdx+1];startLevel(quiz.subject,nextCh.name+'_0');return}
  }
  showPage('mapPage',quiz.subject);
}

function retryLevel(){state.hearts=5;saveState();updateHearts();startLevel(quiz.subject,quiz.levelKey)}

var heartRecoveryTimer=null;
function startHeartRecovery(){
  if(heartRecoveryTimer) return;
  heartRecoveryTimer=setInterval(function(){
    if(state.hearts<5){state.hearts++;saveState();updateHearts()}
    if(state.hearts>=5){clearInterval(heartRecoveryTimer);heartRecoveryTimer=null}
  },30000);
}

function launchConfetti(){
  var container=document.createElement('div');container.className='confetti';document.body.appendChild(container);
  var colors=['#FF4B4B','#1CB0F6','#58CC02','#FFC800','#CE82FF','#FF9600'];
  for(var i=0;i<50;i++){
    var piece=document.createElement('div');
    piece.style.cssText='position:absolute;top:-10px;left:'+Math.random()*100+'%;width:'+Math.random()*8+4+'px;height:'+Math.random()*8+4+'px;background:'+colors[Math.floor(Math.random()*colors.length)]+';border-radius:'+(Math.random()>0.5?'50%':'2px')+';animation:confettiFall '+(Math.random()*2+1.5)+'s linear '+(Math.random()*0.5)+'s forwards;';
    container.appendChild(piece);
  }
  setTimeout(function(){container.remove()},4000);
}

function renderWrongBook(){
  if(state.wrong.length===0){
    $('wrongContent').innerHTML='<div class="empty-state"><div class="icon">\uD83D\uDCD6</div><p>暂无错题，继续保持！</p></div>';
    return;
  }
  var html='<div class="wrong-list">';
  state.wrong.slice().reverse().forEach(function(w,i){
    var typeLabels={single:'单选',judge:'判断',multi:'多选'};
    var yourAnsText=typeof w.yourAns==='string'?w.yourAns:Array.isArray(w.yourAns)?w.yourAns.map(letterOf).join(','):letterOf(w.yourAns);
    var correctAnsText=Array.isArray(w.correctAns)?w.correctAns.map(letterOf).join(','):letterOf(w.correctAns);
    html+='<div class="wrong-item">';
    html+='<div class="wi-q">'+(i+1)+'. ['+typeLabels[w.t]+'] '+w.q+'</div>';
    if(w.p) html+='<div class="quiz-img-wrap"><img class="quiz-img" src="images/'+w.p+'" alt="题目图片" onerror="this.style.display=\'none\'" style="max-height:160px"></div>';
    html+='<div class="wi-info">你的答案: <span class="wrong-ans">'+yourAnsText+'</span> | 正确答案: <span>'+correctAnsText+'</span></div>';
    if(w.exp) html+='<div class="wi-exp">\uD83D\uDCA1 '+w.exp+'</div>';
    html+='</div>';
  });
  html+='</div>';
  $('wrongContent').innerHTML=html;
}

var ACHIEVEMENTS=[
  {id:'first_correct',name:'初次命中',desc:'答对第一道题',icon:'\uD83C\uDFAF',check:function(){return state.totalCorrect>=1}},
  {id:'streak3',name:'三连击',desc:'连续答对3题',icon:'\uD83D\uDD25',check:function(){return state.maxStreak>=3}},
  {id:'streak5',name:'五连击',desc:'连续答对5题',icon:'\uD83D\uDCA5',check:function(){return state.maxStreak>=5}},
  {id:'streak10',name:'连击之王',desc:'连续答对10题',icon:'\u26A1',check:function(){return state.maxStreak>=10}},
  {id:'perfect',name:'完美通关',desc:'获得3星评价',icon:'\uD83D\uDC51',check:function(){var all=Object.assign({},state.ky1,state.ky4);return Object.keys(all).some(function(k){return all[k].stars===3})}},
  {id:'levels5',name:'初出茅庐',desc:'通过5个关卡',icon:'\uD83C\uDF31',check:function(){var all=Object.assign({},state.ky1,state.ky4);return Object.keys(all).filter(function(k){return all[k].stars>0}).length>=5}},
  {id:'levels10',name:'小有成就',desc:'通过10个关卡',icon:'\uD83D\uDCC8',check:function(){var all=Object.assign({},state.ky1,state.ky4);return Object.keys(all).filter(function(k){return all[k].stars>0}).length>=10}},
  {id:'xp100',name:'经验丰富',desc:'累计获得100XP',icon:'\uD83D\uDC8E',check:function(){return state.xp>=100}},
  {id:'xp500',name:'学霸',desc:'累计获得500XP',icon:'\uD83C\uDFC5',check:function(){return state.xp>=500}},
  {id:'answer100',name:'题海战术',desc:'累计作答100题',icon:'\uD83D\uDCDA',check:function(){return (state.totalCorrect+state.totalWrong)>=100}},
];

function checkAchievements(){
  ACHIEVEMENTS.forEach(function(a){
    if(!state.achievements[a.id]&&a.check()){
      state.achievements[a.id]=Date.now();saveState();
      var el=document.createElement('div');
      el.style.cssText='position:fixed;top:60px;left:50%;transform:translateX(-50%);background:var(--gold);color:#333;padding:12px 24px;border-radius:20px;font-weight:700;font-size:14px;z-index:300;animation:bounceIn .5s;box-shadow:0 4px 20px rgba(0,0,0,0.3)';
      el.textContent='\uD83C\uDFC6 成就解锁：'+a.name+'！';
      document.body.appendChild(el);setTimeout(function(){el.remove()},3000);
    }
  });
}

function renderAchievements(){
  var html='';
  ACHIEVEMENTS.forEach(function(a){
    var unlocked=state.achievements[a.id];
    html+='<div class="ach-item'+(unlocked?'':' locked')+'">';
    html+='<div class="ach-icon" style="background:'+(unlocked?'var(--gold-light)':'var(--bg-card2)')+'">'+a.icon+'</div>';
    html+='<div class="ach-info"><div class="ach-name">'+a.name+'</div><div class="ach-desc">'+a.desc+'</div></div>';
    if(unlocked) html+='<div style="color:var(--green);font-size:20px">\u2713</div>';
    html+='</div>';
  });
  $('achContent').innerHTML=html;
}

updateHome();
if(state.hearts<5) startHeartRecovery();
</script>
</body>
</html>'''

# Inject the database
html = html_template.replace('__DB_PLACEHOLDER__', db_json)

with open(output_path, "w", encoding="utf-8") as f:
    f.write(html)

size = os.path.getsize(output_path)
print(f"index.html: {size/1024:.1f} KB")
print("Build complete!")
