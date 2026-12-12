const $ = selector => document.querySelector(selector);
const paper = $('#paper');
const key = 'bridge.save.1';
let state, walking;
const chapters = ['空戏台','内堂','父亲的书桌','幕布后','雕刻台','灯下'];
const backgrounds = [1,3,4,5,6,1];
const stamp = ['壹','贰','叁','肆','伍','陆'];
const notes = {
  幕布:'我小时候趴在戏台边看白蛇娘娘。散场后，爹还对着空幕排戏。',
  油灯:'灯芯上结着一小块黑痂。爹走前，说的是“那盏灯……”',
  影箱:'箱子底下压着一张没刻完的全家福。爷爷、爹、娘，还有我。',
  半成品:'我的衣袖只描了一半。要补上它，得先找一片能透光的皮。',
  铜铃:'我轻轻摇了摇。铃里空了，一声也没有。',
  账本:'初六，歇。初七，开锣，戏钱零。初八，歇。\n我们班里逢七、逢九歇锣。偏这天破了例。',
  纸背:'账页背面，有一行淡得快看不见的字。\n“今日是吾儿生辰。”',
  家书:writings.slice(1,4).join('\n\n'),
  日记:writings.slice(4,8).join('\n\n'),
  批注:writings.slice(8).join('\n\n')
};
function save(){
  try { localStorage.setItem(key,JSON.stringify(state)); } catch {}
}
function load(){
  try { return JSON.parse(localStorage.getItem(key)); } catch {return null}
}
function button(label, action){
  const element=document.createElement('button');
  element.textContent=label;
  element.onclick=()=>{playSound('page');action()};
  return element;
}
function closePaper(){paper.close()}
function show(title, body, options=[['合上',closePaper]]){
  const heading=document.createElement('h2');
  heading.textContent=title;
  const text=document.createElement('p');
  text.textContent=body;
  $('#content').replaceChildren(heading,text);
  $('#actions').replaceChildren(...options.map(pair=>button(...pair)));
  if(!paper.open) paper.showModal();
  paper.scrollTop=0;
}
function mark(name){
  if(!state.found.includes(name)) state.found.push(name);
  save();
  paint();
}
function read(name){
  mark(name);
  show(name,notes[name]);
}
function pages(name,title,list,index=0){
  show(title+'　'+(index+1)+' / '+list.length,list[index],[
    index<list.length-1 ? ['翻页',()=>pages(name,title,list,index+1)] :
      ['收好',()=>{mark(name);closePaper()}]
  ]);
}
function quiz(title,body,choices,answer,success){
  show(title,body,choices.map((choice,i)=>[choice,()=>{
    if(i===answer) success();
    else show('再想一想',body,[['重新选择',()=>quiz(title,body,choices,answer,success)],['返回',closePaper]]);
  }]));
}
function next(){
  state.scene++;
  state.x=18;
  save();
  closePaper();
  paint();
}
function has(name){return state.found.includes(name)}
function trace(mode){
  const labels=['沿虚线依次点击红点，描出衣袖。','循着花纹，逐点镂出透光的小孔。','依次按下红点，压平三道翘边。','依次固定胸前、左手、右手的竹签。'];
  const paths=[
    [[110,55],[182,83],[239,62],[318,113],[281,155],[201,127],[155,170]],
    [[210,35],[246,88],[305,95],[249,128],[267,185],[210,151],[153,185],[171,128],[115,95],[174,88]],
    [[110,70],[210,135],[310,70]],
    [[210,100],[115,120],[305,120]]
  ];
  const points=paths[mode];
  let count=0;
  show(['画稿','镂刻','出水压平','上签子'][mode],labels[mode],[['稍后再做',closePaper]]);
  const canvas=document.createElement('canvas');
  canvas.width=840;canvas.height=440;
  $('#content').append(canvas);
  const ctx=canvas.getContext('2d');
  ctx.scale(2,2);
  function draw(){
    ctx.clearRect(0,0,420,220);
    ctx.lineWidth=3;
    ctx.strokeStyle='#936132';
    ctx.setLineDash([5,6]);
    ctx.beginPath();
    for(const [x,y] of points) ctx.lineTo(x,y);
    ctx.stroke();
    ctx.setLineDash([]);
    points.forEach(([x,y],i)=>{
      ctx.beginPath();ctx.arc(x,y,i===count?15:9,0,Math.PI*2);
      ctx.fillStyle=i<count?'#345742':i===count?'#b0391e':'#ad9060';
      ctx.fill();
      if(mode===3 && i<count) ctx.fillRect(x-2,y,4,220-y);
    });
  }
  draw();
  canvas.onpointerdown=e=>{
    const r=canvas.getBoundingClientRect();
    const [x,y]=points[count];
    if(Math.hypot((e.clientX-r.left)*420/r.width-x,(e.clientY-r.top)*220/r.height-y)>28)return;
    playSound('cut');count++;draw();
    if(count===points.length){
      canvas.onpointerdown=null;
      if(mode===2){mark('出水');closePaper()}
      else if(mode===3){mark('竹签');closePaper()}
      else next();
    }
  };
}
function ending(){
  playSound('lamp');
  state.lit=true;save();paint();
  show('戏本末页','人散灯未灭，影在台犹存。\n\n儿，戏散了我还在。你什么时候回来，这盏灯，我都给你点着。',[['看向幕布',closePaper]]);
}
const scenes=[
  [
    ['幕布',43,50],['油灯',55,52],
    ['去内堂',84,66,()=>has('幕布')&&has('油灯')?next():show('门内的声音','娘说，先看看你爹留下的那块幕和那盏灯。')]
  ],
  [
    ['影箱',47,44,()=>{playSound('box');read('影箱')}],
    ['半成品',39,82,()=>has('影箱')?read('半成品'):show('箱扣','先打开父亲的影箱。')],
    ['选皮',78,66,()=>has('半成品')?quiz('选皮','举到窗前，哪一片能透出灯光，又经得住镂刻？',['薄得一碰就裂','匀净半透明','厚硬不透光'],1,next):show('皮料','先看看父亲留下的活儿。')]
  ],
  [
    ['家书',46,63,()=>pages('家书','未寄出的信',[...writings.slice(1,4),'我问娘，为什么没寄？\n\n“我劝过他几回。他总说，你在外头念书，忙。别扰了你。”'])],
    ['铜铃',74,60],['画稿',61,60,()=>has('家书')&&has('铜铃')?trace(0):show('砚台','摊开信纸，旁边还压着一枚旧铜铃。')]
  ],
  [
    ['日记',34,76,()=>pages('日记','练功日记',writings.slice(4,8))],
    ['批注',55,82,()=>pages('批注','戏本旁批',writings.slice(8))],
    ['账本',71,80],['镂刻',20,64,()=>['日记','批注','账本'].every(has)?trace(1):show('幕布背面','三本旧册子里，都有他的字。')]
  ],
  [
    ['纸背',80,34,()=>read('纸背')],
    ['颜料',82,59,()=>has('纸背')?quiz('初七的那笔账',notes.账本+'\n'+notes.纸背+'\n他为什么开锣？',['为收戏钱','为我庆生','为赶庙会'],1,()=>quiz('双面上色','爹在颜料盒里夹了张色样。衣襟如朱砂，袖口如松叶，纹饰如秋谷。',['红、绿、黄','绿、黄、红','黄、红、绿'],0,()=>{mark('上色');show('初七','那天我还在学堂。隔着那么远，他给我唱了一出戏。')})):show('纸角','从账页背后透出一行字。')],
    ['全家福',51,74,()=>has('上色')?has('出水')?next():trace(2):show('父亲那一格','他的手，是怎么落的刀？\n我竟从没看过。先翻一翻账页，再给衣袖上色。')]
  ],
  [
    ['竹签',42,49,()=>has('竹签')?show('三根签子','都扎稳了。'):trace(3)],
    ['点灯',55,52,()=>has('竹签')?ending():show('灯前','先把三根竹签固定好。')]
  ]
];
function finish(){
  show('母亲','娘把那件皮影放进我手里。\n“带着吧。你爹说，这是家。”',[['收进书包',()=>{
    state.finished=true;save();
    show('借影搭桥　·　终','我没有留下。\n可这一次，我是带着“家”走的。\n\n父亲没说完的那句话，我懂了。\n这盏灯，和这个家，他都给我留着。',[['回到封面',cover]]);
  }]]);
}
function walk(x,action){
  clearInterval(walking);
  const boy=$('#boy');
  if(boy.hidden){action?.();return}
  boy.classList.add('walk');
  let ticks=0;
  walking=setInterval(()=>{
    const delta=x-state.x;
    state.x+=Math.sign(delta)*Math.min(1,Math.abs(delta));
    boy.style.left=state.x+'%';
    if(ticks++%11===0) playSound('step');
    if(Math.abs(delta)<=1){
      clearInterval(walking);boy.classList.remove('walk');action?.();
    }
  },28);
}
function paint(){
  const s=state.scene;
  $('#room').src='game/'+(state.lit?2:backgrounds[s])+'.webp';
  $('#chapter').textContent=stamp[s]+'　'+chapters[s];
  $('#boy').hidden=![0,1,3,5].includes(s)||state.lit;
  $('#boy').style.left=state.x+'%';
  const points=state.lit?[['带走全家福',50,47,finish]]:scenes[s];
  $('#points').replaceChildren();
  for(const [name,x,y,action] of points){
    const pin=button('',()=>walk(x,action||(()=>read(name))));
    pin.className='point'+(has(name)?' done':'');
    pin.style.left=x+'%';pin.style.top=y+'%';
    const label=document.createElement('span');label.textContent=name;
    pin.append(label);
    $('#points').append(pin);
  }
  $('#tip').textContent=state.lit?'取下幕前的全家福':[
    '查看幕布和油灯，再去内堂','开箱，查看半成品，选一张皮','读家书，摇铜铃，再起稿','翻阅三本旧册，再镂刻',
    has('出水')?'拿起全家福，回到戏台':has('上色')?'点击全家福，压平皮面':'翻看纸背，到颜料盒前拼出往事','上好竹签，点亮那盏灯'
  ][s];
}
function cover(){
  clearInterval(walking);
  closePaper();
  $('#stage').className='intro';
  $('#room').src='game/1.webp';
  $('#cover').hidden=false;
  for(const el of document.querySelectorAll('header,footer,#boy,#points'))el.hidden=true;
  const resume=load()&&!load().finished;
  $('#start').textContent=resume?'续 戏':'入 戏';
  $('#new').hidden=!resume;
}
function start(fresh){
  enableAudio();
  const saved=load();
  const resume=!fresh&&saved&&!saved.finished;
  state=resume?saved:{scene:0,x:18,found:[]};
  $('#stage').className='';
  $('#cover').hidden=true;
  $('#boy').classList.remove('walk');
  for(const el of document.querySelectorAll('header,footer,#points'))el.hidden=false;
  paint();
  if (!resume) save();
}
$('#start').onclick=()=>{
  const saved = load();
  if (saved && !saved.finished) start(false);
  else beginForeword();
};
$('#new').onclick=()=>show('从头开始','将覆盖上次的进度。',[['取消',closePaper],['重新入戏',()=>{ closePaper(); beginForeword(); }]]);
$('#home').onclick=cover;
$('#book').onclick=()=>{
  clearInterval(walking);
  $('#boy').classList.remove('walk');
  show('随身手记',state.found.map(k=>notes[k]&&('【'+k+'】\n'+notes[k])).filter(Boolean).join('\n\n')||'纸页还是空的。');
};
$('#help').onclick=()=>$('#points').classList.toggle('hints');
$('#points').onclick=e=>{
  if(e.target===$('#points')){
    const r=e.target.getBoundingClientRect();
    walk(Math.max(5,Math.min(95,(e.clientX-r.left)*100/r.width)));
  }
};
for(let i=0;i<50;i++){
  const mote=document.createElement('i');
  mote.style.cssText='left:'+Math.random()*100+'%;top:'+Math.random()*105+'%;animation-delay:-'+Math.random()*8+'s';
  $('#dust').append(mote);
}
cover();

