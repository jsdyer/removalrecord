"""CBSA rolling table. Do not merge with the originally tabled monthly reports."""
from archive_io import *
import re
URL='https://www.cbsa-asfc.gc.ca/agency-agence/reports-rapports/security-securite/removals-renvois-eng.html'
def data():
    doc=html(URL)
    result=[]
    asof=re.search(r'up to ([A-Za-z]+ [0-9]+, [0-9]{4})',text(doc.table.find_next('table')))[1]
    asof=datetime.strptime(asof,'%B %d, %Y').date().isoformat()
    for number, dimension in [('1.1','region'),('1.2','region'),('3.1','order_type'),('3.2','order_type'),
                               ('2.1','inadmissibility'),('2.2','inadmissibility'),
                               ('5.1','escort'),('5.2','escort')]:
        t,=[t for t in doc.select('table')if t.caption and text(t.caption).startswith('Table '+number+':')]
        is_month=number.endswith('.2')
        if is_month:
            year=re.search(r'calendar year (\d{4})',text(t.caption))[1]
            labels=[text(c)for c in t.select('thead tr th, thead tr td')][1:13]
            if labels!='Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split():
                raise ValueError('Review month labels')
            periods=[year+'-%02d'%m for m in range(1,13)]
        else:
            periods=[text(c) for c in t.select('thead tr th, thead tr td')][1:]
            if len(periods)<5 or not all(re.fullmatch(r'20\d\d',p)for p in periods):
                raise ValueError('Review reporting years')
        rows=[[text(c)for c in row.select('td,th')]for row in t.select('tbody tr')]
        if rows[-1][0].lower()!='grand total':
            raise ValueError('Missing total')
        for col,period in enumerate(periods,1):
            cells=[r[col]for r in rows]
            if all(v.lower()=='n/a'for v in cells):continue
            nums=[integer(v)for v in cells]
            if sum(nums[:-1])!=nums[-1]:
                raise ValueError('Components no longer match the publisher total')
            for r,n in zip(rows,nums):
                result.append(dict(period=period,table=number,dimension=dimension,category=r[0],enforced=n,url=URL,source_through=asof))
    if max(row['period'] for row in result if '-' in row['period'])!=asof[:7]:
        raise ValueError('Check monthly window')
    return result
if __name__=='__main__':save({'rolling_stats':data()})
