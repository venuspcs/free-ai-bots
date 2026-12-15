"""News Aggregator: a free standalone bot by Veteran Prepper (veteranprepper.org). GPL-3.0-or-later."""
VERSION = '1.0.1'
APP_ID = 'io.github.venuspcs.NewsAggregator'
APP_NAME = 'News Aggregator'
DONATE_URL = 'https://github.com/sponsors/venuspcs'
SOURCE_URL = 'https://github.com/venuspcs/cyberdeck-os'
BUG_URL = 'https://github.com/venuspcs/cyberdeck-os/issues/new'
SITE_URL = 'https://www.veteranprepper.org'
USER_AGENT = f'NewsAggregator/{VERSION} (free desktop bot; +https://www.veteranprepper.org)'


def _use_certifi():
    """The bundled Python has no CA list of its own and a fresh Windows may not have every root cert yet, so also trust certifi's list."""
    import os, ssl
    try:
        import certifi
        ca = certifi.where()
    except Exception:
        return
    os.environ.setdefault('SSL_CERT_FILE', ca)
    orig = ssl.create_default_context
    def ctx(*a, **k):
        c = orig(*a, **k)
        if not k.get('cafile') and not k.get('capath') and not k.get('cadata'):
            try: c.load_verify_locations(cafile=ca)
            except Exception: pass
        return c
    ssl.create_default_context = ctx
    ssl._create_default_https_context = ctx


_use_certifi()
