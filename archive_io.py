"""Capture only the normalized fields. Identical extracts share a single file."""
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit
import hashlib, io, csv, json, subprocess
from bs4 import BeautifulSoup

OUT = Path(__file__).resolve().parent/'captures'
sources = []
def sha(data):
    return hashlib.sha256(data).hexdigest()
def fetch(url):
    data = subprocess.check_output(['curl','--fail','--silent','--show-error','--location',
        '--proto','=https','--retry','1','--max-time','80','--max-filesize','30000000',url])
    if not data:
        raise ValueError('Empty response from '+url)
    sources.append({'url':url,'sha256':sha(data),'bytes':len(data),'retrieved_utc':datetime.now(timezone.utc).isoformat(timespec='seconds')})
    return data
def html(url):
    return BeautifulSoup(fetch(url).decode('utf-8-sig'),'html.parser')
def text(node):
    return ' '.join(node.get_text(' ',strip=True).split())
def integer(value):
    return int(value.replace(',','').strip())
def write(path, data):
    if path.exists():
        if path.read_bytes()!=data:
            raise ValueError('Refusing to replace '+path.name)
    else:
        with path.open('xb') as f:
            f.write(data)
def save(outputs):
    OUT.mkdir(exist_ok=True)
    stamp=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    check={'sources':sources,'outputs':[]}
    for name,rows in outputs.items():
        if not rows:
            raise ValueError('Empty output')
        buf=io.StringIO()
        writer=csv.DictWriter(buf,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
        blob=buf.getvalue().encode()
        digest=sha(blob)
        filename=name+'-'+digest[:16]+'.csv'
        write(OUT/filename,blob)
        check['outputs'].append(dict(file=filename,sha256=digest,rows=len(rows)))
        print(filename,len(rows))
    write(OUT/('check-'+stamp+'.json'),(json.dumps(check,indent=2,ensure_ascii=False)+'\n').encode())
