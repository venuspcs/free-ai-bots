import argparse, json, logging, os, sys, time


def main():
    ap = argparse.ArgumentParser(prog='savings-finder', description='Savings Finder: free local deal-finding bot')
    ap.add_argument('--minimized', action='store_true', help='start in the tray')
    ap.add_argument('--headless', action='store_true', help='no window: serve the page and run the schedule')
    ap.add_argument('--run-once', action='store_true', help='fetch once, print status, exit')
    ap.add_argument('--hw', action='store_true', help='print the hardware check and picked tier')
    ap.add_argument('--download', metavar='TIER', help='download a model tier (lite|standard|plus|auto) and wait')
    ap.add_argument('--for', dest='secs', type=int, default=0, help='with --headless: stop after N seconds')
    a = ap.parse_args()
    from .paths import data_dir
    logging.basicConfig(filename=os.path.join(data_dir(), 'logs', 'savings-finder.log'), level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s')
    from .engine import Engine
    from . import models
    e = Engine()
    if a.hw:
        print(json.dumps({'profile': e.hw(), 'tier': e.tier(), 'llama_server': bool(e.server_path), 'installed': models.installed()}, indent=1)); return 0
    if a.download:
        d = e.start_download(None if a.download == 'auto' else a.download)
        while d.state == 'running':
            time.sleep(5); print(f'{d.state} {d.done_bytes}/{d.total}', flush=True)
        print('download', d.state, d.error); return 0 if d.state == 'done' else 1
    if a.run_once:
        e.run_once(); st = e.status(); st['errors'] = st['errors'][:10]; print(json.dumps(st, indent=1)); e.shutdown(); return 0
    if a.headless:
        e.start(); print('serving', e.url(), flush=True)
        if not e.model_ready() and e.settings.get('use_ai', True):
            e.start_download(e.tier())
        t0 = time.time()
        try:
            while not a.secs or time.time() - t0 < a.secs:
                time.sleep(1)
        finally:
            e.shutdown()
        return 0
    e.start()
    from .gui import run
    return run(e, a.minimized)


if __name__ == '__main__':
    sys.exit(main())
