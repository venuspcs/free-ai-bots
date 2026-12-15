"""Model tiers. Nothing is bundled: the chosen GGUF is downloaded on first launch, after the user agrees."""
import hashlib, os, threading, time, urllib.request
from .paths import data_dir
from . import USER_AGENT

TIERS = {
    'lite': {'label': 'Lite', 'model': 'Qwen3-0.6B (Q8_0)', 'file': 'Qwen3-0.6B-Q8_0.gguf', 'repo': 'Qwen/Qwen3-0.6B-GGUF',
             'size': 639446688, 'sha256': '9465e63a22add5354d9bb4b99e90117043c7124007664907259bd16d043bb031', 'ctx': 4096},
    'standard': {'label': 'Standard', 'model': 'Qwen3-1.7B (Q8_0)', 'file': 'Qwen3-1.7B-Q8_0.gguf', 'repo': 'Qwen/Qwen3-1.7B-GGUF',
                 'size': 1834426016, 'sha256': '061b54daade076b5d3362dac252678d17da8c68f07560be70818cace6590cb1a', 'ctx': 4096},
    'plus': {'label': 'Plus', 'model': 'Qwen3-4B (Q4_K_M)', 'file': 'Qwen3-4B-Q4_K_M.gguf', 'repo': 'Qwen/Qwen3-4B-GGUF',
             'size': 2497280256, 'sha256': '7485fe6f11af29433bc51cab58009521f205840f5b4ae3a32fa7f92e8534fdf5', 'ctx': 8192},
}
ORDER = ['lite', 'standard', 'plus']


def pick_tier(prof):
    ram = prof.get('ram_gb') or 0
    vram = max([g.get('vram_gb', 0) for g in prof.get('gpus', [])] or [0])
    threads = (prof.get('cpu') or {}).get('threads', 1)
    if vram >= 6 or (ram >= 15 and threads >= 8):
        return 'plus'
    if ram >= 7:
        return 'standard'
    return 'lite'


def url(tier):
    t = TIERS[tier]
    return f"https://huggingface.co/{t['repo']}/resolve/main/{t['file']}"


def model_path(tier):
    return os.path.join(data_dir(), 'models', TIERS[tier]['file'])


def installed():
    return [t for t in ORDER if os.path.isfile(model_path(t)) and os.path.getsize(model_path(t)) == TIERS[t]['size']]


class Download:
    """Resumable download with a sha256 check. state: idle|running|done|error|cancelled."""

    def __init__(self, tier):
        self.tier = tier; self.state = 'idle'; self.done_bytes = 0; self.total = TIERS[tier]['size']; self.error = ''
        self._stop = threading.Event(); self.thread = None

    def start(self):
        self.thread = threading.Thread(target=self._run, daemon=True); self.thread.start(); return self

    def cancel(self):
        self._stop.set()

    def _run(self):
        self.state = 'running'
        dest = model_path(self.tier); part = dest + '.part'
        for attempt in range(3):
            try:
                have = os.path.getsize(part) if os.path.exists(part) else 0
                req = urllib.request.Request(url(self.tier), headers={'User-Agent': USER_AGENT, **({'Range': f'bytes={have}-'} if have else {})})
                with urllib.request.urlopen(req, timeout=60) as r:
                    if have and r.status != 206:
                        have = 0
                    self.done_bytes = have
                    with open(part, 'ab' if have else 'wb') as f:
                        while True:
                            if self._stop.is_set():
                                self.state = 'cancelled'; return
                            chunk = r.read(1 << 20)
                            if not chunk:
                                break
                            f.write(chunk); self.done_bytes += len(chunk)
                break
            except Exception as e:
                self.error = str(e)
                if attempt == 2:
                    self.state = 'error'; return
                time.sleep(3)
        h = hashlib.sha256()
        with open(part, 'rb') as f:
            for chunk in iter(lambda: f.read(1 << 20), b''):
                h.update(chunk)
        if h.hexdigest() != TIERS[self.tier]['sha256']:
            os.remove(part); self.state = 'error'; self.error = 'Checksum did not match; the partial file was removed. Try again.'; return
        os.replace(part, dest); self.state = 'done'


def delete(tier):
    for p in (model_path(tier), model_path(tier) + '.part'):
        if os.path.exists(p):
            os.remove(p)
