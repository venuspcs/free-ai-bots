"""Runs the bundled llama.cpp llama-server on 127.0.0.1 and asks it for short JSON answers."""
import json, os, re, shutil, socket, subprocess, sys, threading, time, urllib.request
from .paths import app_root, data_dir


def find_server():
    env = os.environ.get('NEWSAGG_LLAMA_SERVER')
    exe = 'llama-server.exe' if sys.platform == 'win32' else 'llama-server'
    for p in ([env] if env else []) + [os.path.join(app_root(), 'llama', exe), os.path.join(app_root(), exe), '/app/bin/llama-server']:
        if p and os.path.isfile(p):
            return p
    return shutil.which(exe) or ''


def free_port():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); p = s.getsockname()[1]; s.close(); return p


class LLM:
    def __init__(self):
        self.proc = None; self.port = 0; self.model = ''; self.lock = threading.Lock(); self.error = ''

    def running(self):
        return bool(self.proc and self.proc.poll() is None)

    def start(self, model_path, ctx=4096, gpu=True):
        with self.lock:
            if self.running() and self.model == model_path:
                return True
            self.stop_locked()
            exe = find_server()
            if not exe:
                self.error = 'llama-server was not found in this install.'; return False
            self.port = free_port()
            args = [exe, '-m', model_path, '--host', '127.0.0.1', '--port', str(self.port), '-c', str(ctx), '--jinja', '-np', '1']
            if gpu:
                args += ['-ngl', '99']
            log = open(os.path.join(data_dir(), 'logs', 'llama-server.log'), 'ab')
            kw = {'creationflags': 0x08000000} if sys.platform == 'win32' else {}
            self.proc = subprocess.Popen(args, stdout=log, stderr=log, stdin=subprocess.DEVNULL, **kw)
            self.model = model_path
            for _ in range(240):
                if self.proc.poll() is not None:
                    self.error = 'llama-server stopped while loading; see logs/llama-server.log.'; return False
                try:
                    with urllib.request.urlopen(f'http://127.0.0.1:{self.port}/health', timeout=2) as r:
                        if r.status == 200:
                            self.error = ''; return True
                except Exception:
                    pass
                time.sleep(0.5)
            self.error = 'llama-server did not get ready in 2 minutes.'; return False

    def stop_locked(self):
        if self.proc and self.proc.poll() is None:
            self.proc.terminate()
            try:
                self.proc.wait(10)
            except Exception:
                self.proc.kill()
        self.proc = None

    def stop(self):
        with self.lock:
            self.stop_locked()

    def ask_json(self, system, user, schema, max_tokens=160):
        body = {'messages': [{'role': 'system', 'content': system}, {'role': 'user', 'content': user + ' /no_think'}],
                'temperature': 0.2, 'max_tokens': max_tokens, 'chat_template_kwargs': {'enable_thinking': False},
                'response_format': {'type': 'json_schema', 'json_schema': {'name': 'answer', 'schema': schema}}}
        req = urllib.request.Request(f'http://127.0.0.1:{self.port}/v1/chat/completions', data=json.dumps(body).encode(),
                                     headers={'Content-Type': 'application/json'})
        with urllib.request.urlopen(req, timeout=120) as r:
            text = json.load(r)['choices'][0]['message']['content'] or ''
        text = re.sub(r'<think>.*?</think>', '', text, flags=re.S).strip()
        m = re.search(r'\{.*\}', text, re.S)
        return json.loads(m.group(0) if m else text)
