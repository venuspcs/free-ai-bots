import json, os, threading
from urllib.parse import quote_plus
from .paths import data_dir

GN = 'https://news.google.com/rss/search?q={q}&hl=en-US&gl=US&ceid=US:en'
SD = 'https://slickdeals.net/newsearch.php?q={q}&searcharea=deals&searchin=first&rss=1'
GN_DEAL_WORDS = ' (deal OR coupon OR sale OR "% off" OR discount) when:14d'

# Free public deal feeds read for every pick (the bot keeps only the entries that match your picks).
GENERAL_FEEDS = [
    'https://slickdeals.net/newsearch.php?mode=frontpage&searcharea=deals&searchin=first&rss=1',
    'https://www.dealnews.com/?rss=1',
    'https://9to5toys.com/feed/',
    'https://hip2save.com/feed/',
]

DEFAULT_PICKS = [
    {'name': 'Tools', 'kind': 'category', 'query': 'tools', 'exclude': '', 'max_price': 0, 'feeds': [], 'enabled': True},
    {'name': 'Groceries', 'kind': 'category', 'query': 'grocery', 'exclude': '', 'max_price': 0, 'feeds': [], 'enabled': True},
    {'name': 'Electronics', 'kind': 'category', 'query': 'electronics', 'exclude': '', 'max_price': 0, 'feeds': [], 'enabled': True},
]

DEFAULTS = {
    'picks': DEFAULT_PICKS,
    'use_slickdeals': True,
    'use_google_news': True,
    'use_general_feeds': True,
    'general_feeds': GENERAL_FEEDS,
    'schedule_minutes': 180,         # 60, 180, 360, 720
    'quiet_start': '',
    'quiet_end': '',
    'refresh_on_reload': True,
    'per_pick': 12,
    'summary_length': 'short',
    'keep_days': 7,
    'port': 8782,
    'model_tier': 'auto',
    'use_ai': True,
    'start_at_login': False,
    'close_to_tray': True,
    'theme': 'normal',
}

_lock = threading.Lock()


def path():
    return os.path.join(data_dir(), 'settings.json')


def load():
    with _lock:
        s = json.loads(json.dumps(DEFAULTS))
        try:
            with open(path(), encoding='utf-8') as f:
                s.update(json.load(f))
        except (OSError, ValueError):
            pass
        return s


def save(s):
    with _lock:
        tmp = path() + '.tmp'
        with open(tmp, 'w', encoding='utf-8') as f:
            json.dump(s, f, indent=2)
        os.replace(tmp, path())


def pick_feeds(pick, s):
    """Feeds searched for one pick: Slickdeals search RSS, Google News search RSS (deal words added), plus the user's own feeds."""
    q = (pick.get('query') or pick.get('name') or '').strip()
    out = []
    if q and s.get('use_slickdeals', True):
        out.append(SD.format(q=quote_plus(q)))
    if q and s.get('use_google_news', True):
        out.append(GN.format(q=quote_plus(q + GN_DEAL_WORDS)))
    out += [u.strip() for u in pick.get('feeds', []) if u.strip()]
    return out
