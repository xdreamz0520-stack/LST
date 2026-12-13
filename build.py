import datetime as dt, json, subprocess, xml.etree.ElementTree as ET, email.utils, concurrent.futures, pathlib
from zoneinfo import ZoneInfo
def get(url):
    return subprocess.check_output(['curl','-fsSL','--max-time','18','--retry','2','--retry-all-errors','--retry-max-time','45','-A','Mozilla/5.0',url])
sources={'財經新聞':'https://finance.technews.tw/feed/','科技消息':'https://technews.tw/feed/','AI 動態':'https://openai.com/news/rss.xml'}
symbols=dict(zip('2330.TW 0050.TW 2317.TW 2454.TW NVDA AAPL MSFT TSLA SPY TWD=X JPYTWD=X EURTWD=X'.split(),'台積電 元大台灣50 鴻海 聯發科 NVIDIA Apple Microsoft Tesla S&P500ETF 美元／台幣 日圓／台幣 歐元／台幣'.split()))
def fetch(k):
    try:
        if k in sources:
            rows=[]
            for i in ET.fromstring(get(sources[k])).iter('item'):
                link=i.findtext('link','')
                if link.startswith('https://') and i.findtext('title'):
                    rows.append([email.utils.parsedate_to_datetime(i.findtext('pubDate')).date().isoformat(),i.findtext('title'),link])
            return sorted(rows,reverse=True)[:6]
        for host in ('query1','query2'):
            try:
                d=json.loads(get(f'https://{host}.finance.yahoo.com/v8/finance/chart/{k}?range=6mo&interval=1d'))['chart']['result'][0]
                tz=ZoneInfo(d['meta']['exchangeTimezoneName'])
                series={str(dt.datetime.fromtimestamp(t,tz).date()):round(p,5) for t,p in zip(d['timestamp'],d['indicators']['quote'][0]['close']) if p}
                if len(series)>=60:return list(series.items())[-110:]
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
        stale=data[k][-1][0]<(tw if k.endswith('.TW') else us)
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
pathlib.Path('LST.html').write_text(pathlib.Path('template.html').read_text().replace('__DATA__',payload))
