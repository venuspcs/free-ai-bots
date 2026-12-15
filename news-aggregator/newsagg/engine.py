"""Fetch, dedupe, summarize and store on a schedule; serve the bookmarkable page."""
import logging, os, threading, time
from datetime import datetime
from . import settings as S, models, polite, feeds, dedupe
from .store import Store
from .llm import LLM, find_server
from .hardware import profile
from .paths import data_dir

log = logging.getLogger('newsagg')
SYSTEM = ('You summarize news for a busy reader in plain, neutral words. Use only the facts given; never invent details. '
          'Rate importance: "breaking" only for urgent safety news or a major event happening right now, "important" for big news, otherwise "normal".')
SCHEMA = {'type': 'object', 'properties': {'summary': {'type': 'string'}, 'importance': {'type': 'string', 'enum': ['breaking', 'important', 'normal']}},
          'required': ['summary', 'importance']}
MAX_AI_PER_RUN = 60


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
        self.profile = None; self.download = None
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
        return self.last_run + 60 * int(self.settings.get('schedule_minutes', 60))

    def scheduler(self):
        while not self.stop_ev.wait(15):
            if not self.busy and time.time() >= self.next_run() and not in_quiet(self.settings):
                self.run_once()

    def request_refresh(self, force=False, min_age=300):
        if self.busy:
            return False
        if not force and time.time() - self.last_run < min_age:
            return False
        threading.Thread(target=self.run_once, daemon=True).start(); return True

    def reload_settings(self):
        self.settings = S.load()

    # ---- the run ----
    def run_once(self):
        with self.lock:
            if self.busy:
                return
            self.busy = True
        try:
            self._run()
        except Exception as e:
            log.exception('run failed'); self.message = f'Update failed: {e}'
        finally:
            self.busy = False

    def _run(self):
        s = self.settings; errors = []; ok_feeds = 0; total_feeds = 0; new = 0
        self.message = 'Fetching news...'
        collected = {}
        for topic in [t for t in s['topics'] if t.get('enabled', True)]:
            items = []
            for url in S.topic_feeds(topic, s.get('use_google_news', True)):
                total_feeds += 1
                try:
                    items += feeds.parse(polite.fetch(url), url); ok_feeds += 1
                except Exception as e:
                    errors.append({'topic': topic['name'], 'feed': url, 'error': str(e)[:200]})
            items = [i for i in items if dedupe.matches(i, topic.get('query', ''), topic.get('exclude', ''))]
            collected[topic['name']] = dedupe.merge(items)[: int(s.get('per_topic', 10)) * 2]
        ai = self.ai_on() if any(collected.values()) else False
        per_topic_budget = max(5, MAX_AI_PER_RUN // max(1, len(collected)))
        words = 'one short sentence' if s.get('summary_length') == 'short' else 'two sentences'
        for name, items in collected.items():
            self.message = f'Sorting {name}...'
            budget = per_topic_budget
            for it in items:
                key = dedupe.norm_link(it['link'])
                row = self.store.known(name, key)
                if row is None:
                    new += 1
                if ai and budget > 0 and (row is None or not row[0]):
                    budget -= 1
                    try:
                        a = self.llm.ask_json(SYSTEM, f'Topic: {name}\nHeadline: {it["title"]}\nSource: {it.get("source", "")}\n'
                                                    f'Details: {it.get("snippet", "") or "(none)"}\nWrite the summary in {words}.', SCHEMA)
                        it['summary'] = (a.get('summary') or '').strip()[:400] or None
                        it['importance'] = a.get('importance') if a.get('importance') in ('breaking', 'important', 'normal') else 'normal'
                    except Exception as e:
                        log.warning('summary failed: %s', e)
                self.store.upsert(name, key, it)
        self.store.prune(int(s.get('keep_days', 7)))
        self.errors = errors; self.offline = total_feeds > 0 and ok_feeds == 0
        self.last_run = time.time(); self.version += 1
        self.store.put('last_run', self.last_run); self.store.put('version', self.version)
        self.message = ('Offline: showing the last update.' if self.offline else
                        f'Updated: {new} new stories from {ok_feeds} of {total_feeds} feeds' + ('' if ai else ' (AI summaries off)') + '.')

    # ---- server ----
    def start(self, serve=True):
        if serve:
            from .server import serve as srv
            self.port = srv(self, int(self.settings.get('port', 8781)))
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
