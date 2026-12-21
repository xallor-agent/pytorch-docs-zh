"""Publish the queue with separately recorded technical and language decisions."""
from collections import Counter
from pathlib import Path
import json
import hashlib
from fetch import VERSION

ROOT = Path(__file__).resolve().parent
REV = ROOT / "reviews"

def records():
    results = {}
    # Filenames do not tell us which revision was reviewed.
    with (REV / 'pages.jsonl').open(encoding='utf8') as reports:
        hashes = {r['page']: (r['source']['sha256'], r['target']['sha256'])
                  for r in map(json.loads, reports)}
    for path in sorted((REV / 'peer').glob('*.json')):
        for page, record in json.loads(path.read_text(encoding='utf8')).items():
            if page not in hashes or record.get("superseded") or not record.get("comment"):
                continue
            candidate = dict(record, reviewer="AI："+path.stem)
            previous = results.get(page)
            if previous is None or (current(candidate, *hashes[page]) and (
                not current(previous, *hashes[page]) or candidate['decision'] == 'revise'
            )):
                results[page] = candidate
    for item in map(json.loads,(REV / "human_decisions.jsonl").open(encoding='utf8')):
        page = item["page"]
        if page in hashes and (page not in results or current(item, *hashes[page])):
            results[page] = item
    return results

def current(record, source, target):
    return bool(record and record.get('source_sha256') == source and record.get('target_sha256') == target)

def main():
    records_by_page = records()
    coverage = json.loads((REV / "coverage.json").read_text(encoding="utf8"))
    counts = Counter()
    out = ["page\tprogram_status\tsignals\ttranslation_source\tsuggested_reviewer\tlanguage_status"]
    for report in map(json.loads,(REV / "pages.jsonl").open(encoding='utf8')):
        page = report["page"]
        record = records_by_page.get(page)
        tech = report['program_review']['status']
        state = "pending"
        if current(record, report['source']['sha256'], report['target']['sha256']):
            state = record['decision']
        elif record:
            state = 'stale'
        counts[state] += 1
        batch = int(hashlib.sha256(page.encode()).hexdigest(),16)%4+1
        signals = ",".join(s["kind"] for s in report["language_review"]["signals"])
        if coverage[page]["possible_untranslated"]:
            signals = (signals+",check_prose").strip(",")
        out.append("\t".join([page,tech,signals,f"official-{VERSION}-"+coverage[page]["mode"],f"reviewer-{batch:02d}",state]))
    (REV / "manual_queue.tsv").write_text("\n".join(out)+"\n",encoding="utf8",newline="\n")
    (REV / "language_summary.json").write_text(json.dumps(counts,indent=2)+"\n",encoding="utf8",newline="\n")
    print(counts)

if __name__ == "__main__":
    main()
