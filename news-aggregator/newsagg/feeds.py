"""RSS 2.0 and Atom parsing with the standard library only."""
import html, re, xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime
from datetime import datetime, timezone

TAG = re.compile(r'<[^>]+>')
WS = re.compile(r'\s+')


def clean(text, limit=400):
    t = WS.sub(' ', html.unescape(TAG.sub(' ', text or ''))).strip()
    return t[:limit]


def _time(s):
    if not s:
        return None
    s = s.strip()
    try:
        return parsedate_to_datetime(s).astimezone(timezone.utc).timestamp()
    except Exception:
        pass
    try:
        return datetime.fromisoformat(s.replace('Z', '+00:00')).astimezone(timezone.utc).timestamp()
    except Exception:
        return None


def _local(tag):
    return tag.rsplit('}', 1)[-1].lower()


def parse(data, feed_url=''):
    """Return a list of dicts: title, link, source, published (epoch or None), snippet, image."""
    try:
        root = ET.fromstring(data)
    except ET.ParseError:
        data = re.sub(rb'&(?!(amp|lt|gt|quot|apos|#\d+|#x[0-9a-fA-F]+);)', b'&amp;', data)
        root = ET.fromstring(data)
    items = []
    feed_title = ''
    for el in root.iter():
        name = _local(el.tag)
        if name == 'title' and not feed_title:
            feed_title = clean(el.text, 120)
        if name not in ('item', 'entry'):
            continue
        it = {'title': '', 'link': '', 'source': '', 'published': None, 'snippet': '', 'image': ''}
        for c in el:
            n = _local(c.tag)
            if n == 'title':
                it['title'] = clean(c.text, 300)
            elif n == 'link':
                href = c.get('href')
                if href and (c.get('rel') in (None, 'alternate')):
                    it['link'] = it['link'] or href.strip()
                elif c.text and not href:
                    it['link'] = c.text.strip()
            elif n in ('pubdate', 'published', 'updated', 'date') and not it['published']:
                it['published'] = _time(c.text)
            elif n in ('description', 'summary', 'content') and not it['snippet']:
                it['snippet'] = clean(c.text)
            elif n == 'source':
                it['source'] = clean(c.text, 80)
            elif n in ('thumbnail', 'content') and c.get('url') and not it['image']:
                it['image'] = c.get('url')
            elif n == 'enclosure' and (c.get('type') or '').startswith('image') and not it['image']:
                it['image'] = c.get('url', '')
        if not it['source']:
            it['source'] = feed_title
        # Google News titles end in " - Outlet"; keep the outlet as the source.
        if 'news.google.com' in feed_url and ' - ' in it['title']:
            head, _, outlet = it['title'].rpartition(' - ')
            if head and 1 < len(outlet) <= 60:
                it['title'], it['source'] = head.strip(), outlet.strip()
                if it['snippet'].endswith(outlet):
                    it['snippet'] = it['snippet'][: -len(outlet)].strip()
        if it['snippet'] and it['title'] and it['snippet'].startswith(it['title']):
            it['snippet'] = it['snippet'][len(it['title']):].strip(' -\u00a0')
            if it['source'] and it['snippet'].strip() == it['source']:
                it['snippet'] = ''
        if it['title'] and it['link']:
            items.append(it)
    return items
