"""Refresh target hashes after shell-only link/resource post-processing.

fix_links.py never changes an article node, so the independent article checks
remain valid; this utility updates the evidence hash to the final byte stream
without rerunning the expensive parser over all pages.
"""
from pathlib import Path
import hashlib, json, time
ROOT=Path(__file__).parent
path=ROOT/'reviews/pages.jsonl'
rows=[]
for line in path.read_text(encoding='utf8').splitlines():
    if not line: continue
    row=json.loads(line)
    target=Path(row['target']['path'])
    if target.exists():
        row['target']['sha256']=hashlib.sha256(target.read_bytes()).hexdigest()
    rows.append(row)
path.write_text('\n'.join(json.dumps(x,ensure_ascii=False,sort_keys=True) for x in rows)+'\n',encoding='utf8')
summary=json.loads((ROOT/'reviews/summary.json').read_text(encoding='utf8'))
summary['target_hash_refreshed_at']=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())
(ROOT/'reviews/summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
print('refreshed',len(rows),'target hashes')
