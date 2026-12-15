"""Polite fetching: clear user agent, robots.txt, one request per site every few seconds, ETag/Last-Modified, back off on blocks."""
import random, threading, time, urllib.error, urllib.request, urllib.robotparser
from urllib.parse import urlsplit
from . import USER_AGENT

_lock = threading.Lock()
_last = {}          # host -> time of last request
_robots = {}        # host -> RobotFileParser or None
_paused = {}        # host -> resume time
_validators = {}    # url -> (etag, last_modified)
_cache = {}         # url -> bytes
MIN_GAP = 5.0


class Blocked(Exception):
    pass


def _robots_ok(url):
    parts = urlsplit(url); host = parts.netloc
    if host not in _robots:
        rp = urllib.robotparser.RobotFileParser()
        try:
            req = urllib.request.Request(f'{parts.scheme}://{host}/robots.txt', headers={'User-Agent': USER_AGENT})
            with urllib.request.urlopen(req, timeout=15) as r:
                rp.parse(r.read().decode('utf-8', 'replace').splitlines())
        except urllib.error.HTTPError as e:
            rp = None   # no robots.txt (404) or an error page: treat as no rules
        except Exception:
            rp = None
        _robots[host] = rp
    rp = _robots[host]
    return True if rp is None else rp.can_fetch(USER_AGENT, url)


def fetch(url, timeout=25, feed=True):
    """feed=True: a feed the user subscribed to, read like any feed reader (Thunderbird, Feedly) would, on the user's schedule.
    robots.txt is for crawlers, so it is checked only for pages (feed=False). The pace limit and block back-off apply to both."""
    host = urlsplit(url).netloc
    with _lock:
        if _paused.get(host, 0) > time.time():
            raise Blocked(f'{host} is paused after a block; it will be tried again later.')
        wait = _last.get(host, 0) + MIN_GAP + random.uniform(0, 3) - time.time()
    if wait > 0:
        time.sleep(wait)
    if not feed and not _robots_ok(url):
        raise Blocked(f'robots.txt on {host} asks bots not to read this address.')
    headers = {'User-Agent': USER_AGENT, 'Accept': 'application/rss+xml, application/atom+xml, application/xml, text/xml, */*'}
    etag, lm = _validators.get(url, (None, None))
    if etag: headers['If-None-Match'] = etag
    if lm: headers['If-Modified-Since'] = lm
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=timeout) as r:
            data = r.read(5_000_000)
            _validators[url] = (r.headers.get('ETag'), r.headers.get('Last-Modified')); _cache[url] = data
            return data
    except urllib.error.HTTPError as e:
        if e.code == 304 and url in _cache:
            return _cache[url]
        if e.code in (403, 429, 503):
            _paused[host] = time.time() + 3600
            raise Blocked(f'{host} answered {e.code}; paused for an hour.')
        raise
    finally:
        with _lock:
            _last[host] = time.time()
