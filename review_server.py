"""Local side-by-side reviewer API for the generated documentation site."""
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from urllib.parse import urlparse, parse_qs, unquote
import hashlib, json, threading, time
from fetch import pages, read

ROOT=Path(__file__).parent
SITE=ROOT/"site"; REVIEWS=ROOT/"reviews"; DASHBOARD=REVIEWS/"dashboard.html"
LOCK=threading.Lock(); VALID=set(pages())

def sha(data): return hashlib.sha256(data).hexdigest()

def queue_rows():
    rows=[]; path=REVIEWS/"manual_queue.tsv"
    if path.exists():
        for line in path.read_text(encoding="utf8").splitlines()[1:]:
            cols=line.split("\t")
            if len(cols)>=4:
                rows.append({"page":cols[0],"program_status":cols[1],
                             "signals":cols[2],"translation_source":cols[3],
                             "suggested_reviewer":cols[4] if len(cols)>4 else ""})
    decisions={}; db=REVIEWS/"human_decisions.jsonl"
    if db.exists():
        for line in db.read_text(encoding="utf8").splitlines():
            try:
                item=json.loads(line); decisions[item["page"]]=item
            except Exception: pass
    for row in rows:
        item=decisions.get(row["page"],{})
        current_target = SITE / row["page"]
        current_hash = sha(current_target.read_bytes()) if current_target.exists() else ""
        row.update(decision=item.get("decision",""),comment=item.get("comment",""),
                   reviewer=item.get("reviewer",""),
                   review_hash_matches=bool(item.get("target_sha256")) and item.get("target_sha256") == current_hash)
    return rows

class Handler(SimpleHTTPRequestHandler):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,directory=str(SITE),**kwargs)
    def send_json(self,obj,status=200):
        data=json.dumps(obj,ensure_ascii=False).encode("utf8")
        self.send_response(status); self.send_header("Content-Type","application/json; charset=utf-8")
        self.send_header("Content-Length",str(len(data))); self.end_headers(); self.wfile.write(data)
    def do_GET(self):
        u=urlparse(self.path)
        if u.path.rstrip("/")=="/review":
            data=DASHBOARD.read_bytes(); self.send_response(200)
            self.send_header("Content-Type","text/html; charset=utf-8")
            self.send_header("Content-Length",str(len(data))); self.end_headers(); self.wfile.write(data); return
        if u.path=="/api/queue": self.send_json({"pages":queue_rows()}); return
        if u.path=="/api/page":
            page=unquote(parse_qs(u.query).get("name",[""])[0])
            if page not in VALID: self.send_json({"error":"unknown page"},404); return
            from bs4 import BeautifulSoup
            source=read("en",page); target=(SITE/page).read_bytes()
            def article(data):
                node=BeautifulSoup(data,"html.parser").find("article")
                return str(node) if node else ""
            self.send_json({"page":page,"source_sha256":sha(source),
                            "target_sha256":sha(target),"source_html":article(source),
                            "target_html":article(target)}); return
        super().do_GET()
    def do_POST(self):
        if self.path!="/api/decision": self.send_json({"error":"not found"},404); return
        try:
            n=int(self.headers.get("Content-Length","0")); item=json.loads(self.rfile.read(n))
            page=item.get("page",""); decision=item.get("decision","")
            if page not in VALID or decision not in {"pass","revise","skip"}: raise ValueError("invalid page or decision")
            target=(SITE/page).read_bytes()
            record={"page":page,"decision":decision,
                    "reviewer":str(item.get("reviewer","")).strip()[:120],
                    "comment":str(item.get("comment","")).strip()[:4000],
                    "source_sha256":sha(read("en",page)),"target_sha256":sha(target),
                    "timestamp":time.strftime("%Y-%m-%dT%H:%M:%SZ",time.gmtime())}
            with LOCK:
                with (REVIEWS/"human_decisions.jsonl").open("a",encoding="utf8") as f:
                    f.write(json.dumps(record,ensure_ascii=False)+chr(10))
            self.send_json(record,201)
        except Exception as exc: self.send_json({"error":str(exc)},400)

if __name__=="__main__":
    print("Review workbench: http://127.0.0.1:8766/review/")
    ThreadingHTTPServer(("127.0.0.1",8766),Handler).serve_forever()
