import json, os, sqlite3, threading, time
from .paths import data_dir

SCHEMA = '''CREATE TABLE IF NOT EXISTS deals (
  id INTEGER PRIMARY KEY, pick TEXT, link_key TEXT, title TEXT, link TEXT, source TEXT, published REAL, fetched REAL,
  snippet TEXT, also TEXT, summary TEXT, verdict TEXT, price REAL, pct INTEGER, code TEXT, store TEXT, ship INTEGER, score REAL,
  UNIQUE(pick, link_key));
CREATE TABLE IF NOT EXISTS meta (k TEXT PRIMARY KEY, v TEXT);'''
KEYS = ('title', 'link', 'source', 'published', 'snippet', 'also', 'summary', 'verdict', 'price', 'pct', 'code', 'store', 'ship', 'score')


class Store:
    def __init__(self, path=None):
        self.path = path or os.path.join(data_dir(), 'deals.db'); self.lock = threading.Lock()
        self.db = sqlite3.connect(self.path, check_same_thread=False); self.db.executescript(SCHEMA); self.db.commit()

    def known(self, pick, link_key):
        with self.lock:
            return self.db.execute('SELECT summary FROM deals WHERE pick=? AND link_key=?', (pick, link_key)).fetchone()

    def upsert(self, pick, key, it):
        with self.lock:
            self.db.execute('''INSERT INTO deals(pick, link_key, title, link, source, published, fetched, snippet, also, summary, verdict, price, pct, code, store, ship, score)
                VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?) ON CONFLICT(pick, link_key) DO UPDATE SET also=excluded.also, score=excluded.score,
                price=excluded.price, pct=excluded.pct, code=excluded.code, store=excluded.store, ship=excluded.ship,
                summary=COALESCE(excluded.summary, deals.summary), verdict=COALESCE(excluded.verdict, deals.verdict)''',
                (pick, key, it['title'], it['link'], it.get('source', ''), it.get('published') or time.time(), time.time(), it.get('snippet', ''),
                 json.dumps(it.get('also', [])), it.get('summary'), it.get('verdict'), it.get('price'), it.get('pct'), it.get('code', ''),
                 it.get('store', ''), it.get('ship', 0), it.get('score', 0)))
            self.db.commit()

    def top(self, pick, limit, max_price=0):
        with self.lock:
            rows = self.db.execute('SELECT ' + ','.join(KEYS) + ' FROM deals WHERE pick=? AND fetched>? ORDER BY score DESC, published DESC LIMIT ?',
                                   (pick, time.time() - 14 * 86400, limit * 3 if max_price else limit)).fetchall()
        out = [dict(zip(KEYS, r), also=json.loads(r[5] or '[]')) for r in rows]
        if max_price:
            out = [d for d in out if not d['price'] or d['price'] <= max_price]
        return out[:limit]

    def prune(self, keep_days):
        with self.lock:
            self.db.execute('DELETE FROM deals WHERE fetched < ?', (time.time() - keep_days * 86400,)); self.db.commit()

    def get(self, k, default=None):
        with self.lock:
            r = self.db.execute('SELECT v FROM meta WHERE k=?', (k,)).fetchone()
        return json.loads(r[0]) if r else default

    def put(self, k, v):
        with self.lock:
            self.db.execute('INSERT OR REPLACE INTO meta VALUES(?,?)', (k, json.dumps(v))); self.db.commit()

    def count(self):
        with self.lock:
            return self.db.execute('SELECT COUNT(*) FROM deals').fetchone()[0]
