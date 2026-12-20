"""Create a compact manual review queue from the independent JSONL report."""
from pathlib import Path
import json

root=Path(__file__).parent
rows=[json.loads(x) for x in (root/'reviews/pages.jsonl').read_text(encoding='utf8').splitlines() if x]
manifest={}
for line in (root/'site/BUILD-MANIFEST.txt').read_text(encoding='utf8').split('\\n'):
    if '\t' in line:
        p,status=line.split('\t',1)
        manifest[p]=status
out=['page\tprogram_status\tsignals\ttranslation_source']
for row in rows:
    signals=','.join(x['kind'] for x in row.get('language_review',{}).get('signals',[])
                     if x['kind']!='semantic_and_style_judgement')
    out.append(f"{row['page']}\t{row['program_review']['status']}\t{signals}\t{manifest.get(row['page'],'unknown')}")
(root/'reviews/manual_queue.tsv').write_text('\n'.join(out)+'\n',encoding='utf8')
print(f"wrote {len(rows)} review queue entries")
