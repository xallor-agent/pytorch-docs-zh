"""Load the versioned translation glossary for model prompts."""
from functools import lru_cache
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GLOSSARY = ROOT / 'translations/glossary.json'


@lru_cache(None)
def load():
    data = json.loads(GLOSSARY.read_text(encoding='utf8'))
    if data.get('version') != 1 or not isinstance(data.get('terms'), list):
        raise ValueError('Invalid glossary')
    return data


def prompt_text():
    data = load()
    lines = ['术语与类型标记规则（翻译和评审共同遵守）：']
    for item in data['terms']:
        note = f"；{item['note']}" if item.get('note') else ''
        lines.append(f"- {item['source']} => {item['zh']}{note}")
    markers = data.get('type_markers', {})
    for key, values in markers.items():
        if key == 'rule':
            continue
        lines.append(f"- {key}: " + '；'.join(values))
    if markers.get('rule'):
        lines.append('- 规则: ' + markers['rule'])
    return '\n'.join(lines)
