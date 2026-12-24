"""Build only from immutable local extracts. Source retrieval is a separate step."""
import csv, json, hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parent
WEB=ROOT/'web' if (ROOT/'web').is_dir() else ROOT

def csvrows(p):
    with p.open(encoding='utf8',newline='') as f:
        return list(csv.DictReader(f))

def emit(payload):
    text=json.dumps(payload,ensure_ascii=False,separators=(',',':'),allow_nan=False).replace('<','\\u003c')
    (WEB/'data.js').write_text('"use strict";\nconst DATA='+text+';\n',encoding='utf8')

def build():
    root=ROOT/'captures'
    checks=[json.loads(p.read_text())for p in root.glob('check-*.json')]
    reports,rolling,details,last={}, {}, {}, {}
    for c in sorted(checks,key=lambda c:c['sources'][-1]['retrieved_utc']):
        stamp=c['sources'][-1]['retrieved_utc'][:10]
        for o in c['outputs']:
            f=root/o['file']
            if hashlib.sha256(f.read_bytes()).hexdigest()!=o['sha256']:raise ValueError('Capture mismatch')
            typ=f.name.split('-')[0]
            last[typ]=[stamp,f.name]
            contents=csvrows(f)
            if len(contents)!=o['rows']:raise ValueError('Capture truncated')
            if typ=='removals':
                for r in contents:
                    if sum(int(v)for k,v in r.items() if k in ('no_known_impediment','administrative_impediments','legislative_regulatory_stays','unable_to_locate'))!=int(r['inventory_total']):
                        raise ValueError('Inventory total mismatch')
                    reports[r['month']]={k:int(v) if v.isdigit()else v for k,v in r.items()}
            elif typ=='inventory_detail':
                rows={}
                for r in contents:rows.setdefault(r['month'],{}).setdefault(r['group'],{})[r['reason']]=int(r['count'])
                details.update(rows)
            elif typ=='rolling_stats':
                rows={}
                for r in contents:
                    x=rows.setdefault(r['period'],{'through':r.get('source_through'),'checked':stamp})
                    x.setdefault(r['dimension'],{})[r['category'].replace('Grand Total','Grand total')]=int(r['enforced'])
                for period,x in rows.items():
                    for k,v in list(x.items()):
                        if isinstance(v,dict):
                            total=v.pop('Grand total')
                            if sum(v.values())!=total or total!=x.setdefault('total',total):raise ValueError('Cross-table discrepancy')
                rolling.update(rows)
    if not set(reports)&set(rolling) or len(details)<7:raise ValueError('Review overlapping months')
    for period,groups in details.items():
        for group,key in [('ii','administrative_impediments'),('iii','legislative_regulatory_stays')]:
            if sum(groups[group].values())!=reports[period][key]:raise ValueError('Review inventory subtotals')
    emit(dict(rolling=rolling,reports=reports,details=details,last=last))
if __name__=='__main__':build()
