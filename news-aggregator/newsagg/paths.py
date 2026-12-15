import os, sys
from . import APP_ID


def data_dir():
    """Per-user app folder. Flatpak gives each app its own XDG_DATA_HOME; Windows uses %LOCALAPPDATA%."""
    if os.environ.get('NEWSAGG_DATA'):
        d = os.environ['NEWSAGG_DATA']
    elif sys.platform == 'win32':
        d = os.path.join(os.environ.get('LOCALAPPDATA') or os.path.expanduser('~'), 'VeteranPrepper', 'NewsAggregator')
    else:
        base = os.environ.get('XDG_DATA_HOME') or os.path.expanduser('~/.local/share')
        d = os.path.join(base, 'news-aggregator')
    os.makedirs(d, exist_ok=True)
    for sub in ('models', 'cache', 'logs'):
        os.makedirs(os.path.join(d, sub), exist_ok=True)
    return d


def app_root():
    """Folder holding the installed app files (llama-server, assets)."""
    if getattr(sys, 'frozen', False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def asset(*parts):
    for root in (os.path.join(app_root(), 'assets'), '/app/share/news-aggregator/assets'):
        p = os.path.join(root, *parts)
        if os.path.exists(p):
            return p
    return ''
