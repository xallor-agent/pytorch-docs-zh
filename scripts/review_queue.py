"""Publish the queue with separately recorded technical and language decisions."""
import argparse
from collections import Counter
import json
import hashlib
import sys
from fetch import VERSION
from review import REV, read_jsonl

def records():
    results = {}
    # Filenames do not tell us which revision was reviewed.
    hashes = {r['page']: (r['source']['sha256'], r['target']['sha256'])
              for r in read_jsonl(REV / 'pages.jsonl')}
    peers = {}
    for path in sorted((REV / 'peer').glob('*.json')):
        for page, record in json.loads(path.read_text(encoding='utf8')).items():
            if page not in hashes or record.get("superseded") or not record.get("comment"):
                continue
            candidate = {"reviewer": "AI："+path.stem, **record}
            peers.setdefault(page, []).append((path.stem, candidate))
    for page, items in peers.items():
        source, target = hashes[page]
        if page.startswith('cppdocs/'):
            active = [(key, item) for key, item in items if current(item, source, target)]
            revise = next((item for _, item in active if item.get('decision') == 'revise'), None)
            if revise is not None:
                results[page] = revise
                continue
            passes = [(key, item) for key, item in active if item.get('decision') == 'pass']
            reviewers = {key for key, _ in passes}
            if len(reviewers) >= 3:
                chosen = dict(passes[-1][1])
                chosen['reviewer'] = ' | '.join(
                    item.get('reviewer') or ('AI：' + key) for key, item in passes
                )
                chosen['comment'] = ' | '.join(
                    f"{item.get('reviewer') or ('AI：' + key)}：{item['comment']}"
                    for key, item in passes
                )
                results[page] = chosen
            elif active:
                chosen = dict(active[-1][1])
                chosen['decision'] = 'pending'
                chosen['comment'] = f'需要 3 个独立评审，当前有效通过数：{len(reviewers)}'
                results[page] = chosen
            elif items:
                results[page] = items[-1][1]
            continue
        chosen = None
        for _, candidate in items:
            if chosen is None or (current(candidate, source, target) and (
                not current(chosen, source, target) or candidate.get('decision') == 'revise'
            )):
                chosen = candidate
        if chosen is not None:
            results[page] = chosen
    for item in read_jsonl(REV / "human_decisions.jsonl"):
        page = item["page"]
        if page.startswith('cppdocs/'):
            continue
        if page in hashes and (page not in results or current(item, *hashes[page])):
            results[page] = item
    return results

def current(record, source, target):
    return bool(record and record.get('source_sha256') == source and record.get('target_sha256') == target)

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='fail unless every page is reviewed and passing')
    args = parser.parse_args(argv)
    records_by_page = records()
    coverage = json.loads((REV / "coverage.json").read_text(encoding="utf8"))
    counts = Counter()
    failures = []
    out = ["page\tprogram_status\tsignals\ttranslation_source\tsuggested_reviewer\tlanguage_status"]
    for report in read_jsonl(REV / "pages.jsonl"):
        page = report["page"]
        record = records_by_page.get(page)
        tech = report['program_review']['status']
        state = "pending"
        if current(record, report['source']['sha256'], report['target']['sha256']):
            state = record['decision']
        elif record:
            state = 'stale'
        counts[state] += 1
        if tech != 'pass' or state != 'pass':
            failures.append((page, tech, state))
        batch = int(hashlib.sha256(page.encode()).hexdigest(),16)%4+1
        signals = ",".join(s["kind"] for s in report["language_review"]["signals"])
        if coverage[page]["possible_untranslated"]:
            signals = (signals+",check_prose").strip(",")
        out.append("\t".join([page,tech,signals,f"official-{VERSION}-"+coverage[page]["mode"],f"reviewer-{batch:02d}",state]))
    (REV / "manual_queue.tsv").write_text("\n".join(out)+"\n",encoding="utf8",newline="\n")
    (REV / "language_summary.json").write_text(json.dumps(counts,indent=2)+"\n",encoding="utf8",newline="\n")
    print(counts)
    if args.check and failures:
        for page, tech, state in failures:
            print(f'{page}\tprogram={tech}\tlanguage={state}', file=sys.stderr)
        raise SystemExit(1)

if __name__ == "__main__":
    main()
