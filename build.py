import datetime as dt, json, subprocess, xml.etree.ElementTree as ET, email.utils, concurrent.futures, pathlib
from zoneinfo import ZoneInfo
def get(url):
    return subprocess.check_output(['curl','-fsSL','--max-time','18','--retry','1','-A','Mozilla/5.0',url])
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
try:
    fresh=ranking()
    if fresh[0]>=data.get('rank',[''])[0]:data['rank']=fresh
except Exception as e:
    print('TWSE fallback',e)
    if 'rank' not in data:raise
symbols={k:n for _,k,n in data['rank'][1]}|symbols
keys=[*symbols,*sources]
with concurrent.futures.ThreadPoolExecutor(4) as pool:
    for k,v in zip(keys,pool.map(fetch,keys)):
        print(k,v[-1][0] if v else 'failed')
        if v and (not data.get(k) or v[0 if k in sources else -1][0]>=data[k][0 if k in sources else -1][0]):data[k]=v
if not data:raise RuntimeError('No data')
cache.write_text(json.dumps(data,ensure_ascii=False))
payload=json.dumps([symbols,list(sources),data],ensure_ascii=False).replace('<',r'\u003c')
pathlib.Path('LST.html').write_text(pathlib.Path('template.html').read_text().replace('__DATA__',payload))
