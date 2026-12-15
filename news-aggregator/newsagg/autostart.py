import os, sys
from . import APP_ID


def _cmd():
    if os.environ.get('FLATPAK_ID'):
        return f'flatpak run {APP_ID} --minimized'
    if getattr(sys, 'frozen', False) or sys.platform == 'win32':
        exe = sys.executable.replace('python.exe', 'pythonw.exe')
        launcher = os.environ.get('NEWSAGG_LAUNCHER')
        return f'"{launcher}" --minimized' if launcher else f'"{exe}" -m newsagg --minimized'
    return f'{sys.executable} -m newsagg --minimized'


def set_enabled(on):
    if sys.platform == 'win32':
        import winreg
        k = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r'Software\Microsoft\Windows\CurrentVersion\Run', 0, winreg.KEY_SET_VALUE)
        if on:
            winreg.SetValueEx(k, 'NewsAggregator', 0, winreg.REG_SZ, _cmd())
        else:
            try:
                winreg.DeleteValue(k, 'NewsAggregator')
            except FileNotFoundError:
                pass
        winreg.CloseKey(k); return True
    d = os.path.join(os.environ.get('XDG_CONFIG_HOME_HOST') or os.path.expanduser('~/.config'), 'autostart')
    p = os.path.join(d, APP_ID + '.desktop')
    if on:
        os.makedirs(d, exist_ok=True)
        with open(p, 'w') as f:
            f.write(f'[Desktop Entry]\nType=Application\nName=News Aggregator\nExec={_cmd()}\nIcon={APP_ID}\nX-GNOME-Autostart-enabled=true\n')
    elif os.path.exists(p):
        os.remove(p)
    return True
