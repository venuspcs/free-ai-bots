import json, os, sqlite3, threading, time
from .paths import data_dir

SCHEMA = '''CREATE TABLE IF NOT EXISTS stories (
  id INTEGER PRIMARY KEY, topic TEXT, link_key TEXT, title TEXT, link TEXT, source TEXT, published REAL, fetched REAL,
  snippet TEXT, image TEXT, also TEXT, summary TEXT, importance TEXT, UNIQUE(topic, link_key));
CREATE TABLE IF NOT EXISTS meta (k TEXT PRIMARY KEY, v TEXT);'''


class Store:
    def __init__(self, path=None):
        self.path = path or os.path.join(data_dir(), 'news.db'); self.lock = threading.Lock()
        self.db = sqlite3.connect(self.path, check_same_thread=False); self.db.executescript(SCHEMA); self.db.commit()

    def known(self, topic, link_key):
        with self.lock:
            r = self.db.execute('SELECT summary FROM stories WHERE topic=? AND link_key=?', (topic, link_key)).fetchone()
        return r

    def known_title(self, topic, title_words, similar):
        with self.lock:
            rows = self.db.execute('SELECT id, title, also FROM stories WHERE topic=? AND fetched>?', (topic, time.time() - 3 * 86400)).fetchall()
        return rows

    def add_also(self, row_id, also):
        with self.lock:
            self.db.execute('UPDATE stories SET also=? WHERE id=?', (json.dumps(also), row_id)); self.db.commit()

    def upsert(self, topic, key, it):
        with self.lock:
            self.db.execute('''INSERT INTO stories(topic, link_key, title, link, source, published, fetched, snippet, image, also, summary, importance)
                VALUES(?,?,?,?,?,?,?,?,?,?,?,?) ON CONFLICT(topic, link_key) DO UPDATE SET also=excluded.also,
                summary=COALESCE(excluded.summary, stories.summary), importance=COALESCE(excluded.importance, stories.importance)''',
                (topic, key, it['title'], it['link'], it.get('source', ''), it.get('published') or time.time(), time.time(),
                 it.get('snippet', ''), it.get('image', ''), json.dumps(it.get('also', [])), it.get('summary'), it.get('importance')))
            self.db.commit()

    def topic(self, topic, limit):
        with self.lock:
            rows = self.db.execute('''SELECT title, link, source, published, snippet, also, summary, importance FROM stories WHERE topic=?
                ORDER BY CASE importance WHEN 'breaking' THEN 0 WHEN 'important' THEN 1 ELSE 2 END, published DESC LIMIT ?''', (topic, limit)).fetchall()
        keys = ('title', 'link', 'source', 'published', 'snippet', 'also', 'summary', 'importance')
        return [dict(zip(keys, r), also=json.loads(r[5] or '[]')) for r in rows]

    def prune(self, keep_days):
        with self.lock:
            self.db.execute('DELETE FROM stories WHERE fetched < ?', (time.time() - keep_days * 86400,)); self.db.commit()

    def get(self, k, default=None):
        with self.lock:
            r = self.db.execute('SELECT v FROM meta WHERE k=?', (k,)).fetchone()
        return json.loads(r[0]) if r else default

    def put(self, k, v):
        with self.lock:
            self.db.execute('INSERT OR REPLACE INTO meta VALUES(?,?)', (k, json.dumps(v))); self.db.commit()

    def count(self):
        with self.lock:
            return self.db.execute('SELECT COUNT(*) FROM stories').fetchone()[0]
