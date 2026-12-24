"""CBSA removals. Only monthly enforcement counts and four high-level inventory categories."""
from archive_io import *
from urllib.parse import urljoin
import re
INDEX='https://www.cbsa-asfc.gc.ca/pd-dp/reports-rapports/menu-eng.html'
def report(url,details):
    doc=html(url)
    body=text(doc.find('main'))
    count=integer(re.search(r'Removals enforced:\s*([\d,]+)',body)[1])
    day=re.search(r'Numbers provided in the report are as of ([A-Za-z]+ \d+)(?:st|nd|rd|th)?(, \d{4})',body)
    asof=datetime.strptime(day[1]+day[2],'%B %d, %Y').date()
    year,month=re.search(r'/(\d{4})/(\d{2})-eng.html$',url).groups()
    if datetime.strptime(year+'-'+month,'%Y-%m').strftime('%B %Y') not in text(doc.h1):
        raise ValueError('Month mismatch')
    values={}
    nested=[]
    group=None
    for r in doc.table.select('tr'):
        cells=[text(c)for c in r.select('th,td')]
        key=cells[0].split('.')[0]
        if key in ['i','ii','iii','iv','Total']:
            values[key]=integer(cells[-1])
            group=key
        elif group in ['ii','iii'] and re.match(r'^[a-z]\.',cells[0]):
            nested.append(dict(month=year+'-'+month,reported_as_of=asof,group=group,
                reason=cells[0].split('.',1)[1].strip(),count=integer(cells[-1])))
    if any(sum(r['count']for r in nested if r['group']==g)!=values[g]for g in ('ii','iii')):
        raise ValueError('Review status subtotals')
    details.extend(nested)
    if sum(values[i]for i in ['i','ii','iii','iv'])!=values['Total']:
        raise ValueError('Inventory components disagree with reported total')
    return dict(month=year+'-'+month,reported_as_of=asof,enforced_in_month=count,
       no_known_impediment=values['i'],administrative_impediments=values['ii'],
       legislative_regulatory_stays=values['iii'],unable_to_locate=values['iv'],
       inventory_total=values['Total'],url=url)
if __name__=='__main__':
    urls=sorted({urljoin(INDEX,a['href']) for a in html(INDEX).select('a[href]')})
    details=[]
    rows=[report(u,details)for u in urls if re.fullmatch(r'https://www.cbsa-asfc.gc.ca/agency-agence/reports-rapports/mrrp-rmdp/\d{4}/\d{2}-eng.html',u)]
    if len(rows)<7:
        raise ValueError('Fewer reports than the first edition. Check the index.')
    save({'removals':rows,'inventory_detail':details})
