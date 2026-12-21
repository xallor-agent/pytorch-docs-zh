"""Repair visible mojibake without parsing or reserializing HTML."""
from pathlib import Path
import re
ROOT=Path(__file__).parent
SITE=ROOT/'site'
MARK=re.compile(r'[ÃÂâðæçèéïãå]')
TEXT=re.compile(r'>([^<>]*)<')
def repair(s):
    for _ in range(5):
        if not MARK.search(s): break
        # A mojibake shell label often retains a Latin-1 non-breaking space
        # (for example ``å®\x89è£\x85 PyTorch\xa0``).  That byte is not a
        # valid standalone UTF-8 character, so normalize it before decoding.
        candidate=s.replace('\xa0', ' ')
        try: n=candidate.encode('latin1').decode('utf8')
        except (UnicodeEncodeError,UnicodeDecodeError): break
        s=n
    return s
changed=0
for path in SITE.rglob('*.html'):
    try: raw=path.read_text(encoding='utf8')
    except Exception: continue
    new=TEXT.sub(lambda m:'>'+repair(m.group(1))+'<',raw)
    if new!=raw:
        path.write_text(new,encoding='utf8',newline='')
        changed+=1
print('changed pages',changed)
