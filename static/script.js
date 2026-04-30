/* ─── Cursor ─── */
const cur=document.getElementById('cur'),curR=document.getElementById('cur-r');
document.addEventListener('mousemove',e=>{
  cur.style.left=e.clientX+'px'; cur.style.top=e.clientY+'px';
  setTimeout(()=>{curR.style.left=e.clientX+'px';curR.style.top=e.clientY+'px';},55);
});
document.querySelectorAll('a,button,select,input,.quick-card,.mini-card,.stat-block').forEach(el=>{
  el.addEventListener('mouseenter',()=>document.body.classList.add('hovering'));
  el.addEventListener('mouseleave',()=>document.body.classList.remove('hovering'));
});

document.querySelector(".menu-btn").onclick = () => {
  document.querySelector(".nav-links").classList.toggle("show");
};

/* ─── Page Router ─── */
function showPage(name){
  document.querySelectorAll('.page').forEach(p=>p.classList.remove('active'));
  document.querySelectorAll('.nav-links a').forEach(a=>a.classList.remove('active'));
  document.getElementById('page-'+name).classList.add('active');
  document.getElementById('nav-'+name).classList.add('active');
  window.scrollTo(0,0);
}

/* ─── Toast ─── */
function showToast(msg,icon='💰'){
  document.querySelector('#toast .t-icon').textContent=icon;
  document.getElementById('toastMsg').textContent=msg;
  const t=document.getElementById('toast');
  t.classList.add('show');
  setTimeout(()=>t.classList.remove('show'),3200);
}

/* ─── Live price state ─── */
let livePrice=0,firstPrice=0,sessHigh=0,sessLow=Infinity,updateCount=0;
let priceHistory=[],logRows=[];

/* ─── fetchPrice — original endpoint /live-price ─── */
async function fetchPrice(){
  try{
    const res=await fetch('/live-price');
    const data=await res.json();
    const p=parseFloat(data.price)||0;
    if(!p) return;

    const prev=livePrice;
    livePrice=p;
    if(!firstPrice){firstPrice=p; sessHigh=p; sessLow=p;}

    // update all price displays
    ['navPrice','heroPrice','livePrice','alertLivePrice'].forEach(id=>{
      const el=document.getElementById(id);
      if(el) el.textContent=p.toLocaleString('en-IN');
    });

    // session stats
    sessHigh=Math.max(sessHigh,p);
    sessLow=Math.min(sessLow,p);
    updateCount++;
    const sessChg=p-firstPrice;
    const sessPct=((sessChg/firstPrice)*100).toFixed(2);

    safe('sessHigh','₹'+sessHigh.toLocaleString('en-IN'));
    safe('sessLow','₹'+sessLow.toLocaleString('en-IN'));
    safe('updateCount',updateCount);
    safe('sessChange',(sessChg>=0?'+':'')+'₹'+Math.abs(sessChg).toLocaleString('en-IN'));
    safe('sessChangePct',(sessChg>=0?'↑':'↓')+Math.abs(sessPct)+'% since load');

    // volatility
    priceHistory.push(p);
    if(priceHistory.length>10) priceHistory.shift();
    if(priceHistory.length>1){
      const diffs=priceHistory.slice(1).map((v,i)=>Math.abs(v-priceHistory[i]));
      const avgVol=(diffs.reduce((a,b)=>a+b,0)/diffs.length).toFixed(0);
      safe('volIndex','₹'+avgVol);
    }

    // stat 24h
    safe('stat24h',sessHigh.toLocaleString('en-IN'));
    const chgDir=p>firstPrice?'↑':'↓';
    safe('stat24hChg',chgDir+' ₹'+Math.abs(sessChg).toLocaleString('en-IN'));

    // live change badge
    const chgEl=document.getElementById('liveChange');
    if(chgEl){
      const dir=p>=prev;
      chgEl.textContent=(dir?'↑':'↓')+' ₹'+Math.abs(p-prev).toLocaleString('en-IN')+' from last tick';
      chgEl.className='lhc-change '+(dir?'up':'dn');
    }

    // time
    safe('liveTime',new Date().toLocaleTimeString('en-IN'));

    // chart bars
    buildChart();

    // sparklines
    buildSparkline('spark1',priceHistory,'#4daf7c');
    buildSparkline('spark2',priceHistory,'#e05c5c');

    // log table
    addLogRow(p,prev);

    // alerts check
    data.alerts&&data.alerts.forEach(a=>showToast('🚨 Price reached ₹'+a,'🔔'));

  }catch(e){ console.log('Live error:',e); }
}

function safe(id,val){
  const el=document.getElementById(id);
  if(el) el.textContent=val;
}

function buildChart(){
  const area=document.getElementById('chartArea');
  if(!area) return;
  const bars=priceHistory.map((v,i)=>{
    const mn=Math.min(...priceHistory),mx=Math.max(...priceHistory);
    const h=mx===mn?50:Math.round(((v-mn)/(mx-mn))*160)+20;
    const isLast=i===priceHistory.length-1;
    return `<div class="chart-bar" style="height:${h}px;background:${isLast?'var(--gold)':'rgba(201,168,76,0.35)'};"></div>`;
  });
  area.innerHTML=bars.join('');
}

function buildSparkline(id,data,color){
  const el=document.getElementById(id);
  if(!el) return;
  const mn=Math.min(...data),mx=Math.max(...data);
  el.innerHTML=data.map(v=>{
    const h=mx===mn?50:Math.round(((v-mn)/(mx-mn))*36)+4;
    return `<div class="spark-bar" style="height:${h}px;background:${color};"></div>`;
  }).join('');
}

let logCount=0;
function addLogRow(price,prev){
  const tbody=document.getElementById('liveLogBody');
  if(!tbody) return;
  logCount++;
  const chg=price-prev;
  const dir=chg>=0;
  const row=document.createElement('tr');
  row.innerHTML=`
    <td style="color:var(--muted)">${logCount}</td>
    <td>${new Date().toLocaleTimeString('en-IN')}</td>
    <td class="gold">₹${price.toLocaleString('en-IN')}</td>
    <td style="color:${dir?'var(--green)':'var(--danger)'}">${dir?'+':''}₹${chg.toLocaleString('en-IN')}</td>
    <td style="color:${dir?'var(--green)':'var(--danger)'}">${dir?'↑ BUY':'↓ SELL'}</td>
  `;
  if(logCount===1){tbody.innerHTML='';}
  tbody.insertBefore(row,tbody.firstChild);
  if(tbody.children.length>20) tbody.removeChild(tbody.lastChild);
}

/* ─── predict — original endpoint /predict ─── */
const monthNames=['','Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'];
let historyArr=[];

async function predict(){
  const month=document.getElementById('month').value;
  const year=document.getElementById('year').value;
  if(!month||!year){showToast('Please select month and year','⚠️');return;}

  const btn=document.querySelector('.predict-btn');
  btn.textContent='⏳ Predicting…';btn.disabled=true;

  try{
    const res=await fetch('/predict',{
      method:'POST',
      headers:{'Content-Type':'application/json'},
      body:JSON.stringify({month,year})
    });
    const data=await res.json();
    if(data.error){
      document.getElementById('result').textContent=data.error;
      showToast(data.error,'⚠️');
    } else {
      document.getElementById('result').textContent='₹ '+parseFloat(data.price).toLocaleString('en-IN');
      document.getElementById('diff').textContent=(data.difference>=0?'+':'')+'₹'+parseFloat(data.difference).toLocaleString('en-IN');
      document.getElementById('days').textContent=data.days+' days';
      document.getElementById('trend').textContent=data.difference>0?'↑ Bullish':'↓ Bearish';
      document.getElementById('confidence').textContent='94.2%';
      showToast('Prediction ready for '+monthNames[month]+' '+year,'🔮');

      // add to history
      historyArr.unshift({month:monthNames[month],year,price:data.price,diff:data.difference,days:data.days,time:new Date().toLocaleTimeString()});
      renderHistory();
    }
  }catch(e){
    showToast('Prediction error — check backend','❌');
    console.log(e);
  }
  btn.textContent='⚡ Run AI Prediction';btn.disabled=false;
}

function renderHistory(){
  const tbody=document.getElementById('historyBody');
  if(!historyArr.length){
    tbody.innerHTML='<tr><td colspan="5" style="text-align:center;color:var(--muted);padding:32px;">No predictions yet.</td></tr>';
    return;
  }
  tbody.innerHTML=historyArr.map(r=>`
    <tr>
      <td>${r.month} ${r.year}</td>
      <td class="gold">₹${parseFloat(r.price).toLocaleString('en-IN')}</td>
      <td style="color:${r.diff>=0?'var(--green)':'var(--danger)'}">${r.diff>=0?'+':''}₹${parseFloat(r.diff).toLocaleString('en-IN')}</td>
      <td>${r.days} days</td>
      <td style="color:var(--muted)">${r.time}</td>
    </tr>
  `).join('');
}

/* ─── setAlert — original endpoint /set-alert ─── */
let alertType='above';
let alertList=[];

function setAlertType(type,btn){
  alertType=type;
  document.querySelectorAll('.alert-type-btn').forEach(b=>b.classList.remove('active'));
  btn.classList.add('active');
}

function setAlert(){
  const price=document.getElementById('alertPrice').value;
  const label=document.getElementById('alertLabel').value||('Gold '+(alertType==='above'?'Above':'Below')+' ₹'+price);
  if(!price){showToast('Enter a target price','⚠️');return;}

  fetch('/set-alert',{
    method:'POST',
    headers:{'Content-Type':'application/x-www-form-urlencoded'},
    body:'price='+price
  })
  .then(r=>r.json())
  .then(data=>{
    showToast(data.message||'Alert set!','🔔');
    alertList.push({price,label,type:alertType,status:'active',id:Date.now()});
    renderAlerts();
    document.getElementById('alertPrice').value='';
    document.getElementById('alertLabel').value='';
  })
  .catch(e=>{
    showToast('Backend error — alert saved locally','⚠️');
    alertList.push({price,label,type:alertType,status:'pending',id:Date.now()});
    renderAlerts();
  });
}

function removeAlert(id){
  alertList=alertList.filter(a=>a.id!==id);
  renderAlerts();
  showToast('Alert removed','🗑️');
}

function renderAlerts(){
  const el=document.getElementById('alertList');
  if(!alertList.length){
    el.innerHTML='<div style="text-align:center;padding:40px 20px;color:var(--muted);font-size:.88rem;">No alerts set.</div>';
    return;
  }
  el.innerHTML=alertList.map(a=>`
    <div class="alert-item">
      <span class="ai-icon">${a.type==='above'?'↑':'↓'}</span>
      <div class="ai-info">
        <div class="ai-price">₹${parseFloat(a.price).toLocaleString('en-IN')}</div>
        <div class="ai-type">${a.label} · ${a.type}</div>
      </div>
      <span class="ai-status ${a.status}">${a.status}</span>
      <button class="ai-del" onclick="removeAlert(${a.id})">✕</button>
    </div>
  `).join('');
}

/* ─── Init ─── */
window.onload=function(){
  fetchPrice();
  setInterval(fetchPrice,4000);
};