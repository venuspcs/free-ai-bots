import ctypes, os, platform, re, subprocess, sys


def ram_gb():
    try:
        if sys.platform == 'win32':
            class MS(ctypes.Structure):
                _fields_ = [('dwLength', ctypes.c_ulong), ('dwMemoryLoad', ctypes.c_ulong), ('ullTotalPhys', ctypes.c_ulonglong),
                            ('ullAvailPhys', ctypes.c_ulonglong), ('ullTotalPageFile', ctypes.c_ulonglong), ('ullAvailPageFile', ctypes.c_ulonglong),
                            ('ullTotalVirtual', ctypes.c_ulonglong), ('ullAvailVirtual', ctypes.c_ulonglong), ('ullAvailExtendedVirtual', ctypes.c_ulonglong)]
            m = MS(); m.dwLength = ctypes.sizeof(MS)
            ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
            return round(m.ullTotalPhys / 2**30, 1)
        with open('/proc/meminfo') as f:
            for line in f:
                if line.startswith('MemTotal:'):
                    return round(int(line.split()[1]) / 2**20, 1)
    except Exception:
        pass
    return 0.0


def cpu_info():
    name = platform.processor() or platform.machine()
    try:
        if sys.platform.startswith('linux'):
            with open('/proc/cpuinfo') as f:
                for line in f:
                    if line.lower().startswith(('model name', 'hardware')):
                        name = line.split(':', 1)[1].strip(); break
    except OSError:
        pass
    return {'name': name, 'arch': platform.machine().lower(), 'threads': os.cpu_count() or 1}


DEV_RE = re.compile(r'^\s*(\w+\d+):\s*(.+?)\s*\((\d+)\s*MiB,\s*(\d+)\s*MiB free\)', re.M)


def gpus(llama_server):
    """Ask the bundled llama-server which GPUs (Vulkan) it can use. Empty list = CPU only."""
    if not llama_server:
        return []
    try:
        kw = {'creationflags': 0x08000000} if sys.platform == 'win32' else {}
        out = subprocess.run([llama_server, '--list-devices'], capture_output=True, text=True, timeout=60, **kw)
        text = (out.stdout or '') + (out.stderr or '')
    except Exception:
        return []
    return [{'id': m[0], 'name': m[1], 'vram_gb': round(int(m[2]) / 1024, 1), 'free_gb': round(int(m[3]) / 1024, 1)} for m in DEV_RE.findall(text)]


def profile(llama_server=None):
    g = gpus(llama_server)
    return {'ram_gb': ram_gb(), 'cpu': cpu_info(), 'gpus': g, 'os': platform.system()}
