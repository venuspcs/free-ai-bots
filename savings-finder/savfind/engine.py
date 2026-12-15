"""Fetch deal feeds, pick out what matches the user's picks, summarize with the local model, store, and serve the bookmarkable page."""
import logging, os, threading, time
from datetime import datetime
from . import settings as S, models, polite, feeds, dedupe, deals
from .store import Store
from .llm import LLM, find_server
from .hardware import profile
from .paths import data_dir

log = logging.getLogger('savfind')
SYSTEM = ('You help a shopper look at one deal listing. Write one short plain sentence saying what the deal is and, if the listing gives them, the price, the discount, '
          'the coupon code and the store. Use only the facts given; never invent prices or stores. '
          'Rate the verdict: "great" only if the listing shows a big discount (40% off or more, a very low price or something free), '
          '"good" for a solid discount (20-39% off) or a coupon, otherwise "fair". If it does not look like a real discount, say that in the sentence and rate it "fair".')
SCHEMA = {'type': 'object', 'properties': {'summary': {'type': 'string'}, 'verdict': {'type': 'string', 'enum': ['great', 'good', 'fair']}},
          'required': ['summary', 'verdict']}


def in_quiet(s, now=None):
    a, b = s.get('quiet_start') or '', s.get('quiet_end') or ''
    if not a or not b:
        return False
    now = now or datetime.now()
    cur = now.hour * 60 + now.minute
    ah, am = map(int, a.split(':')); bh, bm = map(int, b.split(':'))
    st, en = ah * 60 + am, bh * 60 + bm
    return st <= cur < en if st < en else (cur >= st or cur < en)


class Engine:
    def __init__(self):
        self.settings = S.load(); self.store = Store(); self.llm = LLM(); self.lock = threading.Lock()
        self.busy = False; self.version = self.store.get('version', 0); self.last_run = self.store.get('last_run', 0)
        self.errors = []; self.message = 'Ready.'; self.offline = False; self.port = 0; self.stop_ev = threading.Event()
        self.profile = None; self.download = None; self.again = False
        self.server_path = find_server()

    # ---- model ----
    def hw(self):
        if self.profile is None:
            self.profile = profile(self.server_path)
        return self.profile

    def tier(self):
        t = self.settings.get('model_tier', 'auto')
        return models.pick_tier(self.hw()) if t == 'auto' else t

    def model_ready(self):
        return self.tier() in models.installed()

    def start_download(self, tier=None):
        tier = tier or self.tier()
        if self.download and self.download.state == 'running':
            return self.download
        self.download = models.Download(tier).start(); return self.download

    def ai_on(self):
        if not self.settings.get('use_ai', True) or not self.model_ready():
            return False
        t = self.tier()
        gpu = bool(self.hw().get('gpus'))
        if not self.llm.start(models.model_path(t), models.TIERS[t]['ctx'], gpu=gpu):
            self.message = 'AI summaries are off for now: ' + self.llm.error
            return False
        return True

    # ---- schedule ----
    def next_run(self):
        return self.last_run + 60 * int(self.settings.get('schedule_minutes', 180))

    def scheduler(self):
        while not self.stop_ev.wait(15):
            if not self.busy and time.time() >= self.next_run() and not in_quiet(self.settings):
                self.run_once()

    def request_refresh(self, force=False, min_age=300):
        if self.busy:
            self.again = True
            return False
        if not force and time.time() - self.last_run < min_age:
            return False
        threading.Thread(target=self.run_once, daemon=True).start(); return True

    def reload_settings(self):
        self.settings = S.load()

    def bump(self):
        self.version += 1; self.store.put('version', self.version)

    # ---- the run ----
    def run_once(self):
        with self.lock:
            if self.busy:
                return
            self.busy = True
        try:
            self.again = True
            while self.again:
                self.again = False
                self._run()
        except Exception as e:
            log.exception('run failed'); self.message = f'Update failed: {e}'
        finally:
            self.busy = False

    def _run(self):
        s = self.settings; errors = []; ok_feeds = 0; total_feeds = 0; new = 0
        picks = [p for p in s['picks'] if p.get('enabled', True)]
        self.message = 'Looking for deals...'
        general = []
        if s.get('use_general_feeds', True) and picks:
            for url in s.get('general_feeds', []):
                total_feeds += 1
                try:
                    general += [dict(i, feed=url) for i in feeds.parse(polite.fetch(url), url)]; ok_feeds += 1
                except Exception as e:
                    errors.append({'topic': 'General deal feeds', 'feed': url, 'error': str(e)[:200]})
        collected = {}
        for pick in picks:
            self.message = f'Searching deals for {pick["name"]}...'
            items = []
            for url in S.pick_feeds(pick, s):
                total_feeds += 1
                try:
                    items += [dict(i, feed=url) for i in feeds.parse(polite.fetch(url), url)]; ok_feeds += 1
                except Exception as e:
                    errors.append({'topic': pick['name'], 'feed': url, 'error': str(e)[:200]})
            items = [deals.enrich(i) for i in items]
            items = [i for i in items if deals.relevant(i, pick)]
            gen = [deals.enrich(dict(i)) for i in general]
            items += [i for i in gen if deals.relevant(i, pick, general=True)]
            for i in items:
                i['score'] = deals.score(i)
            items = dedupe.merge(items)
            items.sort(key=lambda x: -x['score'])
            collected[pick['name']] = items[: int(s.get('per_pick', 12)) * 2]
        ai = self.ai_on() if any(collected.values()) else False
        gpu = bool(self.hw().get('gpus'))
        max_ai = 60 if gpu else 24
        per_pick_budget = max(4, max_ai // max(1, len(collected)))
        words = 'one short sentence' if s.get('summary_length') == 'short' else 'two sentences'
        for name, items in collected.items():
            self.message = f'Sorting {name}...'
            budget = per_pick_budget
            for it in items:
                key = dedupe.norm_link(it['link'])
                row = self.store.known(name, key)
                if row is None:
                    new += 1
                if ai and budget > 0 and (row is None or not row[0]):
                    budget -= 1
                    try:
                        facts = ', '.join(x for x in ((('price $' + f'{it["price"]:.2f}') if it.get('price') else ''), f'{it["pct"]}% off' if it.get('pct') else '',
                                                     f'code {it["code"]}' if it.get('code') else '', f'store {it["store"]}' if it.get('store') else '',
                                                     'free shipping' if it.get('ship') else '') if x) or 'none found'
                        a = self.llm.ask_json(SYSTEM, f'Shopping pick: {name}\nListing: {it["title"]}\nSource: {it.get("source", "")}\nDetails: {it.get("snippet", "") or "(none)"}\n'
                                                    f'Facts found in the listing: {facts}\nWrite the summary in {words}.', SCHEMA)
                        it['summary'] = (a.get('summary') or '').strip()[:400] or None
                        it['verdict'] = a.get('verdict') if a.get('verdict') in ('great', 'good', 'fair') else 'fair'
                    except Exception as e:
                        log.warning('summary failed: %s', e)
                self.store.upsert(name, key, it)
            self.bump()
        self.store.prune(int(s.get('keep_days', 7)))
        self.errors = errors; self.offline = total_feeds > 0 and ok_feeds == 0
        self.last_run = time.time(); self.bump()
        self.store.put('last_run', self.last_run)
        self.message = ('Offline: showing the last update.' if self.offline else
                        f'Updated: {new} new deals from {ok_feeds} of {total_feeds} feeds' + ('' if ai else ' (AI summaries off)') + '.')

    # ---- picks (changed from the page or the window) ----
    def edit_picks(self, action, data):
        s = S.load(); picks = s['picks']
        name = (data.get('name') or '').strip()[:60]
        if action == 'add' and name:
            kind = 'category' if data.get('kind') == 'category' else 'item'
            try: mp = max(0.0, float(data.get('max_price') or 0))
            except ValueError: mp = 0.0
            if not any(p['name'].lower() == name.lower() for p in picks):
                picks.append({'name': name, 'kind': kind, 'query': name, 'exclude': '', 'max_price': mp, 'feeds': [], 'enabled': True})
        elif action == 'remove':
            s['picks'] = [p for p in picks if p['name'] != name]
        elif action == 'toggle':
            for p in picks:
                if p['name'] == name: p['enabled'] = not p.get('enabled', True)
        S.save(s); self.reload_settings(); self.bump()
        self.request_refresh(force=True)

    # ---- server ----
    def start(self, serve=True):
        if serve:
            from .server import serve as srv
            self.port = srv(self, int(self.settings.get('port', 8782)))
        threading.Thread(target=self.scheduler, daemon=True).start()
        return self

    def url(self):
        return f'http://127.0.0.1:{self.port}/'

    def status(self):
        d = self.download
        return {'busy': self.busy, 'version': self.version, 'last_run': self.last_run, 'next_run': self.next_run(), 'message': self.message,
                'offline': self.offline, 'errors': self.errors, 'stories': self.store.count(), 'tier': self.tier(),
                'model_ready': self.model_ready(), 'ai_running': self.llm.running(),
                'download': {'state': d.state, 'done': d.done_bytes, 'total': d.total, 'error': d.error, 'tier': d.tier} if d else None}

    def shutdown(self):
        self.stop_ev.set(); self.llm.stop()
