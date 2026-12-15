import re
from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode

STOP = set('a an the and or of to in on for with at by from is are was be as it its this that new after over vs says'.split())
TRACK = re.compile(r'^(utm_|fbclid|gclid|ocid|cmpid|ref$|src$)')


def norm_link(url):
    p = urlsplit(url.strip())
    q = [(k, v) for k, v in parse_qsl(p.query) if not TRACK.match(k)]
    return urlunsplit((p.scheme.lower(), p.netloc.lower().removeprefix('www.'), p.path.rstrip('/'), urlencode(q), ''))


def words(title):
    return {w for w in re.findall(r'[a-z0-9]+', title.lower()) if w not in STOP and len(w) > 1}


def similar(a, b, threshold=0.6):
    wa, wb = words(a), words(b)
    if not wa or not wb:
        return False
    return len(wa & wb) / len(wa | wb) >= threshold


def merge(items):
    """Drop repeats by link, then fold near-identical headlines into one story with 'also covered by'."""
    seen, out = set(), []
    for it in sorted(items, key=lambda x: -(x.get('published') or 0)):
        key = norm_link(it['link'])
        if key in seen:
            continue
        seen.add(key)
        for kept in out:
            if similar(kept['title'], it['title']):
                src = it.get('source') or ''
                if src and src != kept.get('source') and src not in kept['also']:
                    kept['also'].append(src)
                break
        else:
            it = dict(it); it.setdefault('also', []); out.append(it)
    return out


def matches(it, query, exclude):
    text = (it['title'] + ' ' + it.get('snippet', '')).lower()
    bad = [w.strip().lower() for w in re.split(r'[,\n]', exclude or '') if w.strip()]
    return not any(b in text for b in bad)
