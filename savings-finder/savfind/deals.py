"""Reading a deal listing: price, percent off, coupon code, store, and whether it matches a pick."""
import math, re, shlex

PRICE = re.compile(r'\$\s?(\d{1,3}(?:,\d{3})+(?:\.\d{1,2})?|\d+(?:\.\d{1,2})?)')
PCT = re.compile(r'(\d{1,2})\s?%\s*(?:off|discount|savings?)|save\s+(?:up to\s+)?(\d{1,2})\s?%|(\d{1,2})\s?%\s*off', re.I)
CODE = re.compile(r'(?:promo(?:tion)?|coupon|code)\s*(?:code)?\s*[:"\s]\s*"?([A-Z0-9][A-Z0-9\-]{3,19})\b')
STORE = re.compile(r'\b(?:at|@|from|via)\s+([A-Z][A-Za-z0-9&\'.\- ]{1,28}?)(?:\s+(?:w/|with|via|for|after|when|\+)\b.*|[\s.!)\]]*)$')
DEALISH = re.compile(r'deal|sale|\boff\b|discount|coupon|save|saving|price|promo|clearance|free|\$|%|bogo|rebate|lowest', re.I)
STOP = set('a an the and or of to in on for with at by from is are was be as it its this that new vs best cheap cheapest deal deals'.split())

NOT = {
    'tool': ['cookware', 'bakeware', 'kitchen', 'cutlery', 'photo', 'beauty', 'makeup'],
    'grocer': ['pet ', 'petsmart', 'dog', 'photo', 'mouse pad', 'laptop', 'vitamin'],
    'electronic': ['photo gift', 'mouse pad'],
}

PRESETS = {
    'tool': '"power tool" "hand tool" "tool set" "tool kit" "tool bag" "tool chest" "tool box" tool-set drill drills saw dewalt milwaukee makita ryobi craftsman stanley wrench socket toolbox hammer plier sander grinder ratchet "harbor freight" menards workbench "tape measure" "router bit" "impact driver" "drill bit"',
    'grocer': 'grocery groceries food coffee snack snacks meat beef chicken cereal pasta produce milk cheese kroger publix aldi safeway instacart costco "sams club" pantry bulk frozen organic soda rice beans canned eggs bacon pizza "amazon grocery" "s&s"',
    'electronic': 'tv laptop monitor ssd "hard drive" headphones earbuds router camera tablet phone charger usb gpu "graphics card" ram keyboard "computer mouse" "wireless mouse" "gaming mouse" speaker soundbar echo kindle ipad airpods galaxy pixel raspberry nvidia amd intel anker apple samsung sony',
    'outdoor': 'camping hiking tent "sleeping bag" backpack knife flashlight solar survival fishing hunting generator cooler stove "water filter" paracord headlamp',
    'home': 'vacuum mattress furniture kitchen cookware blender "air fryer" garden mower patio grill bedding towels appliance',
}


def _split(words):
    return [w.lower() for w in shlex.split(words)]


def keywords(pick):
    name = (pick.get('name') or '').lower(); q = (pick.get('query') or '').lower()
    for key, words in PRESETS.items():
        if key in name or key in q:
            return _split(words)
    return [w for w in re.findall(r'[a-z0-9]+', q or name) if w not in STOP and len(w) > 1]


def _has(text, kw):
    return re.search(r'(?<![a-z0-9])' + re.escape(kw) + r'(?![a-z0-9])', text) is not None


def preset_key(pick):
    name = (pick.get('name') or '').lower(); q = (pick.get('query') or '').lower()
    for key in PRESETS:
        if key in name or key in q:
            return key
    return None


BADPRE = re.compile(r'(?:w/|over|on|orders?\s+of|from|save|up\s+to|spend|min(?:imum)?|after)\s*$', re.I)
BADPOST = re.compile(r'^\s*(?:(?<=\d)\+|\+(?!\s)|(?:[A-Za-z]+\s+)?rebate|s&h|shipping|off\b|or more|min|gift card|credit|back\b|in rewards|cash ?back)', re.I)


def find_price(text):
    first = None
    for m in PRICE.finditer(text):
        v = float(m.group(1).replace(',', ''))
        if first is None: first = v
        if BADPRE.search(text[max(0, m.start() - 16):m.start()]) or BADPOST.search(text[m.end():m.end() + 14]):
            continue
        return v
    return None


def enrich(it):
    title = it.get('title', ''); text = title + ' ' + it.get('snippet', '')
    it['price'] = find_price(title) or find_price(text)
    p = PCT.search(text)
    it['pct'] = int(next(g for g in p.groups() if g)) if p else None
    c = CODE.search(text)
    it['code'] = c.group(1) if c else ''
    s = STORE.search(title)
    it['store'] = s.group(1).strip() if s else ''
    it['ship'] = 1 if re.search(r'free (?:shipping|delivery)', text, re.I) else 0
    return it


def relevant(it, pick, general=False):
    text = (it.get('title', '') + ' ' + it.get('snippet', '')).lower()
    for b in [w.strip().lower() for w in re.split(r'[,\n]', pick.get('exclude') or '') if w.strip()]:
        if b in text:
            return False
    mp = float(pick.get('max_price') or 0)
    if mp > 0 and it.get('price') and it['price'] > mp:
        return False
    if 'news.google.com' in (it.get('feed') or '') and not DEALISH.search(it.get('title', '')):
        return False
    if pick.get('kind') == 'item':
        ws = [w for w in re.findall(r'[a-z0-9]+', (pick.get('query') or pick.get('name') or '').lower()) if w not in STOP and len(w) > 1]
        if not ws:
            return not general
        need = len(ws) if len(ws) <= 2 else math.ceil(len(ws) * 0.67)
        return sum(1 for w in ws if w in text) >= need
    k = preset_key(pick)
    if k and any(_has(text, b.strip()) if b.endswith(' ') is False else (b in text) for b in NOT.get(k, [])):
        return False
    return any(_has(text, w) for w in keywords(pick))


def score(it):
    sc = 0.0
    if it.get('price'): sc += 2
    if it.get('pct'): sc += 1 + min(it['pct'], 80) / 40
    if it.get('code'): sc += 1.5
    if it.get('ship'): sc += 0.5
    if 'news.google.com' in (it.get('feed') or ''): sc -= 2
    age_h = max(0.0, (__import__('time').time() - (it.get('published') or 0)) / 3600)
    sc += max(0.0, 3 - age_h / 24)
    return sc
