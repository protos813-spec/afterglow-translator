"""Folds contributions/*.json into story_en.json. Only reads data; skips anything that does not look right."""
import glob, json, os, re

KEY = re.compile(r'[0-9a-f]{16}')
LOCKED = re.compile(r'[hcmt]:[A-Za-z0-9+/]{30,1600}={0,2}')
JP = re.compile(r'[\u3040-\u30ff\u4e00-\u9fff]')

def locked(table):
    return {k: v for k, v in table.items() if KEY.fullmatch(k) and isinstance(v, str) and LOCKED.fullmatch(v)}


def clean(table):
    return {k: v for k, v in table.items()
            if KEY.fullmatch(k) and isinstance(v, str) and v.strip() and len(v) <= 600
            and not JP.search(v.replace('$\u4e3b\u4eba\u516c$', ''))}

with open('story_en.json', encoding='utf-8') as f:
    out = json.load(f)
for path in sorted(glob.glob('contributions/*.json')):
    try:
        with open(path, encoding='utf-8') as f:
            data = json.load(f)
        if data.get('format') != 'afterglow-edits':
            raise ValueError('not an edits file')
        out['lines'].update(locked(data.get('lines', {})))
        out['speakers'].update(clean(data.get('speakers', {})))
    except (ValueError, AttributeError) as e:
        print('skipped', path, e)
        continue
    os.remove(path)
with open('story_en.json', 'w', encoding='utf-8') as f:
    json.dump(out, f, ensure_ascii=False, indent=1, sort_keys=True)
    f.write('\n')
print(len(out['lines']), 'lines')
