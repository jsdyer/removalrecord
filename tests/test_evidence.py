"""Independent checks on the scope and units of the published data."""
from pathlib import Path
import json,unittest
class Data(unittest.TestCase):
    def test_published_values(self):
        text=(Path(__file__).resolve().parents[1]/'web/data.js').read_text()
        data=json.loads(text.split('=',1)[1].strip().removesuffix(';'))
        self.assertTrue(data)
        for month,row in data['reports'].items():
            assert month==row['month']
            assert sum(row[k]for k in ('no_known_impediment','administrative_impediments','legislative_regulatory_stays','unable_to_locate'))==row['inventory_total']
        for row in data['rolling'].values():
            assert sum(row['region'].values())==sum(row['order_type'].values())
