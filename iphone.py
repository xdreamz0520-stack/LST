# Run python3 iphone.py to build lst-phone/public for private HTTPS hosting.
import base64, pathlib, os
root=pathlib.Path(__file__).resolve().parent/'lst-phone'
root.mkdir(exist_ok=True)
os.chdir(root)
pathlib.Path('public').mkdir(exist_ok=True)
pathlib.Path('template.html').write_text(r'''<!doctype html><html lang=zh-Hant><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1,viewport-fit=cover"><meta name=apple-mobile-web-app-capable content=yes><meta name=apple-mobile-web-app-title content=LST><meta name=theme-color content="#101012"><link rel=apple-touch-icon href=/icon.png><link rel=manifest href=/manifest.webmanifest><title>LST 市場日報</title>
<style>
*{box-sizing:border-box}body{margin:auto;background:#101012;color:#faf9f6;font:15px/1.5 -apple-system,system-ui;font-variant-numeric:tabular-nums;max-width:620px;padding:calc(env(safe-area-inset-top) + 10px) 16px calc(100px + env(safe-area-inset-bottom))}header,div,nav,footer{display:flex;align-items:center;justify-content:space-between;gap:5px}header{padding-bottom:10px;border-bottom:1px solid #303034}i{color:#ffce70;font:bold italic 25px Arial}small{color:#aaaab2;font-size:12px}button,input{border:0;color:inherit;background:none;font:inherit;min-height:44px;border-radius:8px;cursor:pointer}button{padding:0 9px}input,nav{background:#1e1e21;width:100%;padding:3px;border-radius:9px}input{font-size:16px;padding:10px;margin:12px 0}nav button{flex:1;min-height:36px;font-size:14px}b,a,.on{color:#ffce70;text-decoration:none}nav .on{background:#453620}h2{font-size:18px;margin:13px 0 4px}strong{font-size:32px;letter-spacing:-1px}footer{position:fixed;bottom:0;left:50%;transform:translateX(-50%);width:100%;max-width:620px;background:#19191bf7;border-top:1px solid #39393e;padding:6px 6px calc(env(safe-area-inset-bottom) + 6px)}footer button{flex:1;font-size:12px;color:#aaa;padding:0}footer svg{display:block;margin:2px auto}canvas{width:100%;height:290px;display:block;touch-action:pan-y}.row,article{border-bottom:1px solid #2c2c31;padding:9px 0}.row button:first-child{flex:1;text-align:left;padding:0}.row span{min-width:72px;text-align:right}p{font-size:14px;color:#ccc}article a{display:block;padding:12px 0}summary{padding:14px 0;color:#ccc}#tip{display:block;min-height:22px}#star{font-size:25px;color:#ffce70}
</style>
<header><i>◢ LST</i><small id=date></small><button onclick="location.reload()" aria-label="重新整理">↻ 更新</button></header>
<main id=app></main><details><summary>資料狀態與來源</summary><p id=info></p></details><footer id=tabs></footer>
<script>
const [N,F,D]=__DATA__, $=x=>document.getElementById(x),h=D.health,R=D.rank[1].map(x=>x[1]),red='#fa6569',green='#47d6a1',gold='#ffcc68',fmt=x=>x.toLocaleString('en-US',{minimumFractionDigits:2,maximumFractionDigits:x<1?4:2})
let page=0,k='^TWII',period=0,market=0,fav=[]
try{fav=JSON.parse(localStorage.lst||'[]')}catch{}
const groups=[['^TWII',...R,'0050.TW'],['^GSPC','^IXIC','NVDA','AAPL','MSFT','TSLA','SPY'],['TWD=X','JPYTWD=X','EURTWD=X']]
if(!D[k])k=R[0]
$('date').textContent='台北 '+h.checked.slice(5,16).replace('T',' ')+' 檢查'
$('info').textContent='台股 '+h.tw_ok+'/50 · 市值排名 '+D.rank[0]+' · 下次預定 '+h.next.slice(5,16).replace('T',' ')+'。TWSE、Yahoo Finance 日線，可能延遲或尚未收盤。週月線只彙整現有資料，首尾可能不完整。自選存在此裝置。'+h.issues.join('、')
function pct(x){let a=D[x],v=(a.at(-1)[1]/a.at(-2)[1]-1)*100;return '<span style="color:'+(v>=0?red:green)+'">'+(v>=0?'+':'')+v.toFixed(2)+'%</span>'}
function nav(labels,i,fn){return '<nav>'+labels.map((l,j)=>'<button class="'+(i===j?'on':'')+'" onclick="'+fn+'('+j+')">'+l+'</button>').join('')+'</nav>'}
function star(x){return fav.includes(x)?'★':'☆'}
function toggle(x){fav=fav.includes(x)?fav.filter(y=>y!==x):[...fav,x];try{localStorage.lst=JSON.stringify(fav)}catch{alert('無法永久儲存')}render()}
function go(i){page=i;render();scrollTo(0,0)}
function choose(x){k=x;period=0;go(0)}
function range(i){period=i;render()}
function group(i){market=i;render()}
function rows(arr){return arr.filter(x=>D[x]&&N[x]).map(x=>'<div class=row><button onclick="choose(\''+x+'\')">'+(R.includes(x)?'<small>'+(R.indexOf(x)+1)+' </small>':'')+N[x]+'<br><small>'+x+' · '+D[x].at(-1)[0].slice(5)+'</small></button>'+fmt(D[x].at(-1)[1])+pct(x)+'<button class=on aria-label="自選" onclick="toggle(\''+x+'\')">'+star(x)+'</button></div>').join('')||'<p>沒有符合的項目</p>'}
function bars(){
 let m=new Map
 for(let [day,c,o,hi,lo,v] of D[k]){
 let d=new Date(day+'T00:00Z');d.setUTCDate(d.getUTCDate()-(d.getUTCDay()+6)%7)
 let key=[day,d.toISOString().slice(0,10),day.slice(0,7)][period],prev=m.get(key)
 m.set(key,[day,c,prev?prev[2]:o,prev?Math.max(prev[3],hi):hi,prev?Math.min(prev[4],lo):lo,(prev?prev[5]:0)+v])
 }return [...m.values()]
}
function ma(a,i,n){return i<n-1?null:a.slice(i+1-n,i+1).reduce((s,r)=>s+r[1],0)/n}
function draw(){
 let a=bars(),c=$('plot'),w=c.clientWidth;c.width=w*2;c.height=580
 let g=c.getContext('2d');g.scale(2,2)
 let start=Math.max(0,a.length-40),b=a.slice(start),dx=(w-56)/b.length,x=i=>(i+.5)*dx,high=Math.max(...b.map(r=>r[3])),low=Math.min(...b.map(r=>r[4])),y=v=>12+155*(high-v)/(high-low||1),vol=Math.max(1,...b.map(r=>r[5]))
 function line(col,x1,y1,x2,y2){g.strokeStyle=col;g.beginPath();g.moveTo(x1,y1);g.lineTo(x2,y2);g.stroke()}
 g.font='11px Arial';g.fillStyle='#aaa'
 for(let i=0;i<5;i++){let v=high-(high-low)*i/4;line('#303034',0,y(v),w-56,y(v));g.fillText(v.toFixed(high<1?4:2),w-53,y(v)+4)}
 g.fillText('成交量 '+(vol===1?'—':b.at(-1)[5].toLocaleString()),0,208)
 b.forEach(([date,p,o,H,L,V],i)=>{let col=p>=o?red:green,t=x(i),bw=dx*.63;line(col,t,y(H),t,y(L));g.fillStyle=col;g.fillRect(t-bw/2,Math.min(y(p),y(o)),bw,Math.max(1,Math.abs(y(p)-y(o))));g.fillRect(t-bw/2,269,bw,-53*V/vol)
 if(i%Math.ceil(b.length/4)===0){g.fillStyle='#aaa';g.fillText(date.slice(5),t-3,187)}
 ;[5,20].forEach((n,j)=>{let v=ma(a,i+start,n),u=ma(a,i+start-1,n);if(i&&u&&v)line(j?'#bc97ff':gold,x(i-1),y(u),t,y(v))})})
 function tip(i){let [d,p,o,H,L]=b[i];$('tip').textContent=d+' 開 '+fmt(o)+' 高 '+fmt(H)+' 低 '+fmt(L)+' 收 '+fmt(p)}
 tip(b.length-1);c.onpointermove=c.onpointerdown=e=>tip(Math.min(b.length-1,Math.max(0,Math.floor(e.offsetX/dx))))
}
function render(){
let a=D[k],p=a.at(-1)[1],m=n=>ma(a,a.length-1,n),app=$('app')
let labels=['首頁','自選','行情','資訊','分析'],icons=['M3 10L12 3L21 10V21H15V14H9V21H3Z','M12 2L15 9L22 10L17 15L18 22L12 18L6 22L7 15L2 10L9 9Z','M4 21V12M12 21V3M20 21V8','M3 4H21V20H3ZM7 9H17M7 14H14','M2 14H7L10 5L14 19L17 10H22']
$('tabs').innerHTML=labels.map((l,i)=>'<button class="'+(i===page?'on':'')+'" onclick="go('+i+')"><svg width="23" height="23" viewBox="0 0 24 24"><path stroke="currentColor" stroke-width="2" fill="none" d="'+icons[i]+'"/></svg>'+l+'</button>').join('')
app.innerHTML='<h2>'+labels[page]+'</h2>'
if(page===0){
let z=bars(),avg=n=>ma(z,z.length-1,n)?.toFixed(2)||'—'
app.innerHTML='<div><h2>'+N[k]+' <small>'+k+' · '+a.at(-1)[0]+'</small></h2><button id=star onclick="toggle(k)">'+star(k)+'</button></div><div><strong>'+fmt(p)+'</strong>'+pct(k)+'</div>'+nav(['日 K','週 K','月 K'],period,'range')+'<div><b>MA5 '+avg(5)+'</b><span style="color:#bc97ff">MA20 '+avg(20)+'</span><button class=on onclick="go(4)">指標分析 ›</button></div>'+(a.at(-1).length===6?'<small id=tip></small><canvas id=plot></canvas>':'<p>缺少開高低資料</p>')+'<h2>市場焦點</h2>'+rows(['^TWII','^GSPC','^IXIC','TWD=X',...R.slice(0,5)])
if($('plot'))draw()
}
if(page===1)app.innerHTML+=fav.length?rows(fav):'<p>在行情點選 ☆，即可加入自選。</p><button class=on onclick="go(2)">前往行情 →</button>'
if(page===2){app.innerHTML+=nav(['台股','美股','匯率'],market,'group')+'<input placeholder="搜尋名稱或代號"><section></section>';let input=app.querySelector('input');(input.oninput=()=>app.querySelector('section').innerHTML=rows(groups[market].filter(x=>(x+N[x]).toLowerCase().includes(input.value.toLowerCase()))))()}
if(page===3){app.innerHTML+='<a href="https://chatgpt.com">前往 ChatGPT 查看收盤及游庭皓日報 ↗</a>';for(let f of F){app.insertAdjacentHTML('beforeend','<h2>'+f+'</h2>');for(let [d,t,url] of D[f]||[]){let e=app.appendChild(document.createElement('article'));e.textContent=d;let link=e.appendChild(document.createElement('a'));link.textContent=t;link.href=url}}}
if(page===4){
let u=0,d=0,fast=a[0][1],slow=fast,signal=0
a.slice(1).forEach((r,i)=>{let diff=r[1]-a[i][1],n=Math.min(i,13);u=(u*n+Math.max(diff,0))/(n+1);d=(d*n+Math.max(-diff,0))/(n+1);fast+=(r[1]-fast)*2/13;slow+=(r[1]-slow)*2/27;signal+=(fast-slow-signal)*.2})
let rsi=u+d?100*u/(u+d):50
app.innerHTML='<h2>'+N[k]+' · 日線分析</h2><small>'+a.at(-1)[0]+'　依歷史價格計算</small>'+Object.entries({'MA5':m(5),'MA20':m(20),'MA60':m(60),'RSI 14':rsi,'MACD 12 / 26':fast-slow,'訊號線 9':signal,'柱狀值':fast-slow-signal}).map(([l,v])=>'<div class=row>'+l+'<b>'+fmt(v)+'</b></div>').join('')+'<p>收盤價較 20 日均線偏離 '+((p/m(20)-1)*100).toFixed(2)+'%。RSI '+(rsi>=70?'進入超買區':rsi<=30?'進入超賣區':'介於 30 和 70 之間')+'。指標僅供參考。</p><button class=on onclick="go(0)">返回走勢</button>'
}
if(h.issues.length||Date.now()>Date.parse(h.next)+5400000)app.insertAdjacentHTML('afterbegin','<small>部分資料可能過期，請查看資料狀態。</small>')
}
render();onresize=()=>{if($('plot'))draw()}
</script></html>
''')
pathlib.Path('public/manifest.webmanifest').write_text(r'''{"name":"LST 市場日報","short_name":"LST","start_url":"./","display":"standalone","background_color":"#101012","theme_color":"#101012","icons":[{"src":"icon.png","sizes":"512x512","type":"image/png"}]}
''')
pathlib.Path('public/icon.png').write_bytes(base64.b64decode(b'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'))
import datetime as dt, json, subprocess, xml.etree.ElementTree as ET, email.utils, concurrent.futures, pathlib
from zoneinfo import ZoneInfo
def get(url):
    return subprocess.check_output(['curl','-fsSL','--max-time','18','--retry','2','--retry-all-errors','--retry-max-time','45','-A','Mozilla/5.0',url])
sources={'財經新聞':'https://finance.technews.tw/feed/','科技消息':'https://technews.tw/feed/','AI 動態':'https://openai.com/news/rss.xml'}
symbols=dict(zip('2330.TW 0050.TW 2317.TW 2454.TW NVDA AAPL MSFT TSLA SPY TWD=X JPYTWD=X EURTWD=X'.split(),'台積電 元大台灣50 鴻海 聯發科 NVIDIA Apple Microsoft Tesla S&P500ETF 美元／台幣 日圓／台幣 歐元／台幣'.split()))
symbols.update({'^TWII':'加權指數','^GSPC':'標普 500','^IXIC':'那斯達克'})
symbols.update({'0050.TW': '元大台灣50', '006208.TW': '富邦台50', '00692.TW': '富邦公司治理', '00850.TW': '元大臺灣ESG永續', '00922.TW': '國泰台灣領袖50', '00923.TW': '群益台ESG低碳50', '00905.TW': 'FT臺灣Smart', 'SPY': '標普500', 'VOO': '標普500', 'IVV': '標普500', 'VTI': '全美股市', 'VT': '全球股市', 'QQQ': '那斯達克100', 'QQQM': '那斯達克100', 'DIA': '道瓊工業', 'IWM': '羅素2000', '0056.TW': '元大高股息', '00878.TW': '國泰永續高股息', '00919.TW': '群益台灣精選高息', '00929.TW': '復華台灣科技優息', '00940.TW': '元大台灣價值高息', '00713.TW': '元大台灣高息低波', '00915.TW': '凱基優選高股息30', '00701.TW': '國泰股利精選30', '00731.TW': '復華富時高息低波', '00882.TW': '中信中國高股息', '00918.TW': '大華優利高填息30', '00900.TW': '富邦特選高股息30', 'SCHD': '美國股息', 'VYM': '高股息', 'DGRO': '股息成長', 'JEPI': '股票收益', 'JEPQ': '那指收益', '0052.TW': '富邦科技', '00881.TW': '國泰台灣科技龍頭', '00891.TW': '中信關鍵半導體', '00892.TW': '富邦台灣半導體', '00927.TW': '群益半導體收益', '00935.TW': '野村臺灣新科技50', '00830.TW': '國泰費城半導體', '00757.TW': '統一FANG+', '00662.TW': '富邦NASDAQ', '00924.TW': '復華S&P500成長', 'SOXX': '半導體', 'SMH': '半導體', 'XLK': '科技', 'VGT': '資訊科技', 'AIQ': '人工智慧', '00646.TW': '元大S&P500', '00645.TW': '富邦日本', '00661.TW': '元大日經225', '00668.TW': '國泰美國道瓊', 'VXUS': '全球非美股', 'VEA': '已開發非美股', 'VWO': '新興市場', 'EFA': '歐澳遠東', 'BND': '美國總債', 'AGG': '美國綜合債', 'TLT': '20年期以上美債', 'IEF': '7至10年美債', 'SHY': '1至3年美債', 'SGOV': '超短期美債', 'LQD': '投資級公司債', 'HYG': '高收益債', '00635U.TW': '期元大S&P黃金', '00642U.TW': '期元大S&P石油', 'GLD': '黃金', 'IAU': '黃金', 'SLV': '白銀', 'USO': '原油', '00893.TW': '國泰智能電動車', '00895.TW': '富邦未來車', '00896.TW': '中信綠能及電動車', 'XLV': '醫療', 'XLE': '能源', 'XLF': '金融', 'VNQ': '不動產', '00631L.TW': '元大台灣50正2', '00632R.TW': '元大台灣50反1', '00675L.TW': '富邦臺灣加權正2', '00676R.TW': '富邦臺灣加權反1', 'TQQQ': '那指正3', 'SQQQ': '那指反3', 'SOXL': '半導體正3', 'SOXS': '半導體反3', '00980A.TW': '主動野村臺灣優選', '00981A.TW': '主動統一台股增長', '00982A.TW': '主動群益台灣強棒', '00983A.TW': '主動中信ARK創新', 'ARKK': '創新科技', '00679B.TW': '元大美債20年', '00687B.TW': '國泰20年美債', '00720B.TW': '元大投資級公司債', '00937B.TW': '群益ESG投等債20+'})
def fetch(k):
    try:
        if k in sources:
            rows=[]
            for i in ET.fromstring(get(sources[k])).iter('item'):
                link=i.findtext('link','')
                if link.startswith('https://') and i.findtext('title'):
                    rows.append([email.utils.parsedate_to_datetime(i.findtext('pubDate')).date().isoformat(),i.findtext('title'),link])
            return sorted(rows,reverse=True)[:6]
        symbol=k+'O' if k.endswith('B.TW') else k
        for host in ('query1','query2'):
            try:
                d=json.loads(get(f'https://{host}.finance.yahoo.com/v8/finance/chart/{symbol}?range=6mo&interval=1d'))['chart']['result'][0]
                tz=ZoneInfo(d['meta']['exchangeTimezoneName'])
                q=d['indicators']['quote'][0]
                series={str(dt.datetime.fromtimestamp(t,tz).date()):[round(q[f][i],5) for f in ('close','open','high','low','volume')] for i,t in enumerate(d['timestamp']) if all(q[f][i]!=None for f in ('close','open','high','low','volume'))}
                if len(series)>=60:return [[k,*v] for k,v in series.items()][-110:]
            except Exception as e: print(k,e)
    except Exception as e:print(k,e)
cache=pathlib.Path('cache.json')
data=json.loads(cache.read_text()) if cache.exists() else {}
def ranking():
    q=json.loads(get('https://www.twse.com.tw/rwd/zh/fund/MI_QFIIS?response=json&selectType=ALLBUT0999'))
    day=q['date']
    roc=str(int(day[:4])-1911)+day[4:]
    shares={r[0]:int(r[3].replace(',','')) for r in q['data'] if len(r[0])==4 and r[0].isdigit() and not r[0].startswith('0')}
    rows=json.loads(get('https://openapi.twse.com.tw/v1/exchangeReport/STOCK_DAY_ALL'))
    caps=sorted([(round(float(r['ClosingPrice'])*shares[r['Code']]),r['Code']+'.TW',r['Name']) for r in rows if r['Code'] in shares and r['Date'] in (roc,day) and r['ClosingPrice'] and r['ClosingPrice']!='--'],reverse=True)
    if len(caps)<900:raise ValueError('incomplete TWSE snapshot')
    return [str(dt.datetime.strptime(day,'%Y%m%d').date()),caps[:50]]
import os
issues=[]
ok=set()
try:
    fresh=ranking()
    if fresh[0]<data.get('rank',[''])[0]:raise ValueError('older ranking')
    data['rank']=fresh
except Exception as e:
    print('TWSE fallback',e)
    issues.append('TWSE')
    if 'rank' not in data:raise
symbols={k:n for _,k,n in data['rank'][1]}|symbols
keys=[*symbols,*sources]
with concurrent.futures.ThreadPoolExecutor(4) as pool:
    for k,v in zip(keys,pool.map(fetch,keys)):
        print(k,v[-1][0] if v else 'failed')
        if v and (not data.get(k) or v[0 if k in sources else -1][0]>=data[k][0 if k in sources else -1][0]):
            data[k]=v
            ok.add(k)
        else:issues.append(k)
if not data:raise RuntimeError('No data')
cache.write_text(json.dumps(data,ensure_ascii=False))
now=dt.datetime.now(ZoneInfo('Asia/Taipei'))
def expected(zone,cutoff):
    local=now.astimezone(ZoneInfo(zone))
    day=local.date()-dt.timedelta(days=int(local.hour<cutoff))
    while day.weekday()>4:day-=dt.timedelta(days=1)
    return day.isoformat()
tw=expected('Asia/Taipei',15)
us=expected('America/New_York',17)
if data['rank'][0]<tw: issues.append('TWSE 日期待確認')
top={r[1] for r in data['rank'][1]}
if len(top)!=50:raise RuntimeError('Invalid top 50')
for k in ok.copy():
    if k in sources:
        stale=(now.date()-dt.date.fromisoformat(data[k][0][0])).days>(14 if k=='AI 動態' else 4)
    else:
        stale=data[k][-1][0]<(tw if k.endswith('.TW') or k=='^TWII' else us)
    if stale:
        issues.append(k+' 日期待確認')
        ok.remove(k)
upcoming=min(now.replace(hour=h,minute=m,second=0,microsecond=0)+dt.timedelta(days=int((now.hour,now.minute)>=(h,m))) for h,m in [(7,23),(15,30),(21,0)])
report=dict(checked=now.isoformat(timespec='seconds'),next=upcoming.isoformat(timespec='minutes'),
            event=os.getenv('GITHUB_EVENT_NAME','local'),run=os.getenv('GITHUB_RUN_ID'),
            slot=os.getenv('SLOT'),tw_ok=len(top&ok),rank_date=data['rank'][0],issues=issues)
pathlib.Path('health.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
data['health']=report
payload=json.dumps([symbols,list(sources),data],ensure_ascii=False).replace('<',r'\u003c')
out=pathlib.Path('public/index.tmp')
out.write_text(pathlib.Path('template.html').read_text().replace('__DATA__',payload))

out.replace('public/index.html')
