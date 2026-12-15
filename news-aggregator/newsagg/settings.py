import json, os, threading
from .paths import data_dir

GN = 'https://news.google.com/rss/search?q={q}&hl=en-US&gl=US&ceid=US:en'

DEFAULT_TOPICS = [
    {'name': 'Prepping and Homesteading', 'query': 'prepping OR homesteading OR "off-grid" OR "emergency preparedness"', 'exclude': '', 'feeds': [], 'enabled': True},
    {'name': 'Veterans and VA', 'query': 'veterans VA benefits', 'exclude': '', 'feeds': ['https://news.va.gov/feed/'], 'enabled': True},
    {'name': 'AI and Tech', 'query': '"artificial intelligence" OR "AI model" OR technology', 'exclude': '', 'feeds': [], 'enabled': True},
    {'name': 'Linux', 'query': 'Linux distro OR kernel OR "open source"', 'exclude': '', 'feeds': ['https://lwn.net/headlines/rss'], 'enabled': True},
    {'name': 'Ham Radio', 'query': '"ham radio" OR "amateur radio"', 'exclude': '', 'feeds': [], 'enabled': True},
    {'name': 'Baldwin County AL', 'query': '"Baldwin County" Alabama', 'exclude': '', 'feeds': [], 'enabled': True},
]

DEFAULTS = {
    'topics': DEFAULT_TOPICS,
    'use_google_news': True,
    'schedule_minutes': 60,          # 15, 30, 60, 180, 360
    'quiet_start': '',               # "22:00" or ''
    'quiet_end': '',
    'refresh_on_reload': True,
    'per_topic': 10,
    'summary_length': 'short',       # short | medium
    'keep_days': 7,
    'port': 8781,
    'model_tier': 'auto',            # auto | lite | standard | plus
    'use_ai': True,
    'start_at_login': False,
    'close_to_tray': True,
    'theme': 'normal',               # normal | high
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


def topic_feeds(topic, use_google_news=True):
    from urllib.parse import quote_plus
    out = []
    if use_google_news and topic.get('query', '').strip():
        out.append(GN.format(q=quote_plus(topic['query'].strip())))
    out += [u.strip() for u in topic.get('feeds', []) if u.strip()]
    return out
