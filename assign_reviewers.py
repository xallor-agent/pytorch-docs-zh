"""Create deterministic independent reviewer batches from manual_queue.tsv."""
from pathlib import Path
import hashlib, json

ROOT=Path(__file__).parent
lines=(ROOT/"reviews/manual_queue.tsv").read_text(encoding="utf8").splitlines()
header=lines[0].split("\t")
if "suggested_reviewer" not in header:
    header.append("suggested_reviewer")
reviewers=["reviewer-01","reviewer-02","reviewer-03","reviewer-04"]
batches={name:[] for name in reviewers}
out=["\t".join(header)]
for line in lines[1:]:
    if not line: continue
    cols=line.split("\t")
    page=cols[0]
    name=reviewers[int(hashlib.sha256(page.encode()).hexdigest(),16)%len(reviewers)]
    cols.append(name); out.append("\t".join(cols))
    batches[name].append(page)
(ROOT/"reviews/manual_queue.tsv").write_text("\n".join(out)+"\n",encoding="utf8")
(ROOT/"reviews/reviewer_batches.json").write_text(
    json.dumps({"reviewers":reviewers,"counts":{k:len(v) for k,v in batches.items()},
                "pages":batches},ensure_ascii=False,indent=2)+"\n",encoding="utf8")
print({k:len(v) for k,v in batches.items()})
