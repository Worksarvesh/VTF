"""
Makes law_data.json from the PMS acts Excel files (texts from India Code).
Run again whenever PMS gets new acts:
    python build_law_data.py C:/PMS-App/backend/data/acts
Columns are found by their header, as in PMS import_acts.py. No law text is written here.
"""
import json
import re
import sys
from pathlib import Path

import openpyxl

HEADERS = {'crimetype': 'title', 'act': 'act', 'section': 'section', 'subsection': 'sub', 'alias': 'alias'}


def cell(value):
    if isinstance(value, float) and value.is_integer():
        value = int(value)
    return re.sub(r'\s+', ' ', str('' if value is None else value).replace('\xa0', ' ')).strip()


def read(folder):
    rows, aliases = [], {}
    for path in sorted(Path(folder).glob('*.xlsx')):
        if path.name.startswith('~$'):
            continue
        for sheet in openpyxl.load_workbook(path, data_only=True).worksheets:
            cols = None
            for values in sheet.iter_rows(values_only=True, max_col=20):
                values = [cell(v) for v in values]
                if cols is None:
                    found = {HEADERS.get(re.sub('[^a-z]', '', v.lower())): i for i, v in reversed(list(enumerate(values)))}
                    if 'act' in found and ('section' in found or 'alias' in found):
                        cols = found
                    continue
                row = {k: values[i] for k, i in cols.items() if k}
                if row.get('alias'):
                    aliases[row['alias'].lower()] = row['act']
                elif row['act'] and row.get('section'):
                    rows.append(row)
    return rows, aliases


def build(folder):
    rows, aliases = read(folder)
    sections = {}
    for r in sorted(rows, key=lambda r: bool(r.get('sub'))):  # the row without a subsection has the title
        act = aliases.get(r['act'].lower(), r['act'])
        s = sections.setdefault((act.lower(), r['section'].lower()),
                                {'act': act, 'section': r['section'], 'title': r['title'], 'subs': []})
        if r.get('sub') and r['sub'] not in [code for code, _ in s['subs']]:
            s['subs'].append([r['sub'], r['title'] if r['title'] != s['title'] else ''])
    return list(sections.values())


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    data = build(sys.argv[1])
    if not data:
        sys.exit('No acts found in ' + sys.argv[1])
    out = Path(__file__).with_name('law_data.json')
    out.write_text(json.dumps(data, ensure_ascii=False, indent=0), encoding='utf-8')
    print(f"{len({s['act'].lower() for s in data})} acts, {len(data)} sections, "
          f"{sum(len(s['subs']) for s in data)} subsections -> {out.name}")
