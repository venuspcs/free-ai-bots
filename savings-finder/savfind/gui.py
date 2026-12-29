"""Savings Finder window (PyQt6). AIME design: opens to About with the Donate section; Donate button always in the bottom right."""
import os, sys, time
from PyQt6.QtCore import Qt, QTimer, QUrl
from PyQt6.QtGui import QDesktopServices, QIcon, QPixmap, QAction, QGuiApplication
from PyQt6.QtWidgets import (QApplication, QCheckBox, QComboBox, QFormLayout, QHBoxLayout, QLabel, QLineEdit, QListWidget, QMainWindow,
                             QMessageBox, QPlainTextEdit, QProgressBar, QPushButton, QSizePolicy, QScrollArea, QSpinBox, QSystemTrayIcon, QMenu, QTabWidget,
                             QVBoxLayout, QWidget)
from . import APP_ID, APP_NAME, VERSION, DONATE_URL, SOURCE_URL, BUG_URL, SITE_URL, settings as S, models, autostart, polite, feeds
from .paths import asset, data_dir

COLORS = {
    'dark': dict(
        mode='dark', bg='#0d1117', panel='#161b22', panel2='#1f2630', line='#30363d', line_strong='#48535f',
        text='#e6edf3', dim='#9fb1be', accent='#2dd4bf', accent_dk='#14b8a6', on_primary='#04221d',
        warn='#f2c14e', bad='#ff7b72', sel_fg='#04221d', focus='#58a6ff',
        donate_bg='#f2b01e', donate_fg='#111827', donate_border='#d9970c',
    ),
    'light': dict(
        mode='light', bg='#f6f8fa', panel='#ffffff', panel2='#eaf0f4', line='#cbd5e1', line_strong='#94a3b8',
        text='#111827', dim='#475569', accent='#006e58', accent_dk='#005645', on_primary='#ffffff',
        warn='#8a5200', bad='#b3261e', sel_fg='#ffffff', focus='#0b5fff',
        donate_bg='#f2b01e', donate_fg='#111827', donate_border='#b87b00',
    ),
    'high': dict(
        mode='high', bg='#000000', panel='#000000', panel2='#121212', line='#ffffff', line_strong='#ffffff',
        text='#ffffff', dim='#e6e6e6', accent='#00ffff', accent_dk='#00d4d4', on_primary='#000000',
        warn='#ffd400', bad='#ff6b6b', sel_fg='#000000', focus='#ffd400',
        donate_bg='#ffd400', donate_fg='#000000', donate_border='#ffffff',
    ),
}
COLORS['normal'] = COLORS['dark']


def font_scale():
    try:
        return max(0.8, min(2.5, float(os.environ.get('FREEBOTS_FONT_SCALE', '1.0'))))
    except (ValueError, TypeError):
        return 1.0


def resolve_colors(pref):
    return COLORS.get(pref if pref in COLORS else 'dark', COLORS['dark'])


def qss(c, scale=None):
    sc = font_scale() if scale is None else scale
    fs_cap = max(11, round(12 * sc))
    fs_body = max(13, round(14 * sc))
    fs_sub = max(15, round(16 * sc))
    fs_hero = max(20, round(24 * sc))
    pad_v = max(6, round(8 * sc))
    pad_h = max(10, round(14 * sc))
    return f'''
QWidget {{ background: {c['bg']}; color: {c['text']}; font-family: system-ui, -apple-system, "Segoe UI", Roboto, sans-serif; font-size: {fs_body}px; }}
#topBar {{ background: {c['panel']}; border-bottom: 1px solid {c['line']}; }}
#appTitle {{ background: transparent; color: {c['text']}; font-size: {fs_sub}px; font-weight: 700; }}
#appVersion {{ background: transparent; color: {c['dim']}; font-size: {fs_cap}px; }}
QTabWidget::pane {{ border: 1px solid {c['line']}; background: {c['bg']}; }}
QTabBar::tab {{ background: {c['panel']}; color: {c['dim']}; padding: {pad_v}px {pad_h}px; border: 1px solid {c['line']}; border-top-left-radius: 6px; border-top-right-radius: 6px; }}
QTabBar::tab:selected {{ background: {c['panel2']}; color: {c['accent']}; font-weight: 600; border-bottom: 3px solid {c['accent']}; }}
QTabBar::tab:focus {{ border: 2px solid {c['focus']}; }}
QPushButton {{ min-width: 0px; background: {c['panel2']}; color: {c['text']}; border: 1px solid {c['line_strong']}; border-radius: 6px; padding: {pad_v}px {pad_h}px; font-weight: 500; }}
QPushButton:hover {{ border-color: {c['accent']}; color: {c['accent']}; background: {c['panel']}; }}
QPushButton:focus {{ border: 2px solid {c['focus']}; }}
QPushButton#themeToggle {{ font-weight: 600; }}
QPushButton#donateBtn {{ background: {c['donate_bg']}; color: {c['donate_fg']}; border: 2px solid {c['donate_border']}; border-radius: 8px; padding: {pad_v + 2}px {pad_h + 4}px; font-size: {fs_sub}px; font-weight: 700; }}
QPushButton#donateStatusBtn {{ background: {c['donate_bg']}; color: {c['donate_fg']}; border: 1px solid {c['donate_border']}; border-radius: 6px; padding: 4px 12px; font-weight: 700; }}
QLabel#donateCard {{ background: {c['panel']}; color: {c['text']}; border: 2px solid {c['donate_border']}; border-radius: 10px; padding: 16px; }}
QLabel#aboutTitle {{ font-size: {fs_hero}px; font-weight: 700; }}
QLabel#aboutVersion {{ color: {c['dim']}; }}
QLineEdit, QPlainTextEdit, QSpinBox, QComboBox, QListWidget {{ background: {c['panel']}; color: {c['text']}; border: 1px solid {c['line_strong']}; border-radius: 6px; padding: 6px 10px; }}
QLineEdit:focus, QPlainTextEdit:focus, QSpinBox:focus, QComboBox:focus, QListWidget:focus {{ border: 2px solid {c['focus']}; }}
QListWidget::item:selected {{ background: {c['accent']}; color: {c['sel_fg']}; }}
QProgressBar {{ border: 1px solid {c['line_strong']}; border-radius: 6px; text-align: center; }}
QProgressBar::chunk {{ background: {c['accent']}; }}
QStatusBar {{ background: {c['panel']}; color: {c['dim']}; border-top: 1px solid {c['line']}; }}
QScrollArea {{ border: none; }}
'''

def open_url(u):
    QDesktopServices.openUrl(QUrl(u))


def gb(n):
    return f'{n / 2**30:.1f} GB'


class Window(QMainWindow):
    def __init__(self, engine, minimized=False):
        super().__init__()
        self.e = engine; self.s = engine.settings; self.quitting = False
        self.setWindowTitle(APP_NAME)
        scr = QGuiApplication.primaryScreen().availableGeometry()   # fit small/scaled screens so the bottom-right Donate button is never off-screen
        self.resize(min(980, scr.width() - 40), min(720, scr.height() - 40))
        self.move(scr.center() - self.rect().center())
        icon = asset('icon.png')
        if icon: self.setWindowIcon(QIcon(icon))
        self.setMinimumSize(300, 420)
        self.c = resolve_colors(self.s.get('theme', 'dark'))
        root_w = QWidget(); root_l = QVBoxLayout(root_w); root_l.setContentsMargins(0, 0, 0, 0); root_l.setSpacing(0)
        top_bar = QWidget(); top_bar.setObjectName('topBar')
        tb_l = QHBoxLayout(top_bar); tb_l.setContentsMargins(16, 8, 16, 8); tb_l.setSpacing(8)
        if icon:
            sm = QLabel(); sm.setPixmap(QPixmap(icon).scaled(24, 24, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
            sm.setStyleSheet('background: transparent;'); tb_l.addWidget(sm)
        tl = QLabel(APP_NAME); tl.setObjectName('appTitle'); tb_l.addWidget(tl)
        vl = QLabel('v' + VERSION); vl.setObjectName('appVersion'); tb_l.addWidget(vl)
        tb_l.addStretch(1)
        self.theme_btn = QPushButton('Dark Mode' if self.c['mode'] == 'light' else 'Light Mode')
        self.theme_btn.setObjectName('themeToggle')
        self.theme_btn.clicked.connect(self.toggle_theme)
        tb_l.addWidget(self.theme_btn)
        root_l.addWidget(top_bar)
        self.tabs = QTabWidget(); self.tabs.setUsesScrollButtons(True); self.tabs.tabBar().setElideMode(Qt.TextElideMode.ElideNone)
        root_l.addWidget(self.tabs, 1)
        self.setCentralWidget(root_w)
        self.build_about(); self.build_news(); self.build_topics(); self.build_sources(); self.build_schedule(); self.build_settings()
        self.tabs.setCurrentIndex(0)   # opens to About (donations), like AIME
        don = QPushButton('\u2764 Donate'); don.setObjectName('donateStatusBtn')
        don.clicked.connect(lambda: self.tabs.setCurrentIndex(0)); self.statusBar().addPermanentWidget(don)   # always visible, bottom right
        self.sb = QLabel(''); self.statusBar().addWidget(self.sb)
        self.tray = None
        if QSystemTrayIcon.isSystemTrayAvailable():
            self.tray = QSystemTrayIcon(self.windowIcon(), self); m = QMenu()
            for text, fn in (('Open window', self.show_normal), ('Open my deals page', self.open_page), ('Refresh now', lambda: self.e.request_refresh(force=True)), ('Quit', self.quit)):
                a = QAction(text, m); a.triggered.connect(fn); m.addAction(a)
            self.tray.setContextMenu(m); self.tray.activated.connect(lambda r: self.show_normal() if r == QSystemTrayIcon.ActivationReason.Trigger else None)
            self.tray.setToolTip(APP_NAME); self.tray.show()
        self.timer = QTimer(self); self.timer.timeout.connect(self.tick); self.timer.start(1000)
        if not minimized or not self.tray:
            self.show()
        QTimer.singleShot(0, lambda: self.tabs.setCurrentIndex(0))     # always land on About, even if focus moved a tab
        QTimer.singleShot(800, self.first_launch)

    def toggle_theme(self):
        nxt = 'dark' if self.c.get('mode') == 'light' else 'light'
        self.s['theme'] = nxt
        if hasattr(self, 'theme'):
            self.theme.blockSignals(True); self.theme.setCurrentText(nxt); self.theme.blockSignals(False)
        S.save(self.s)
        self.apply_theme()

    def apply_theme(self):
        self.c = resolve_colors(self.s.get('theme', 'dark'))
        if hasattr(self, 'theme_btn'):
            lbl = 'Dark Mode' if self.c['mode'] == 'light' else 'Light Mode'
            self.theme_btn.setText(lbl); self.theme_btn.setToolTip('Switch to ' + lbl)
        app = QApplication.instance()
        if app is not None:
            app.setStyleSheet(qss(self.c))

    # ---------- About ----------
    def build_about(self):
        w = QWidget(); v = QVBoxLayout(w)
        icon = asset('icon.png')
        if icon:
            logo = QLabel(); logo.setPixmap(QPixmap(icon).scaled(128, 128, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
            logo.setAlignment(Qt.AlignmentFlag.AlignCenter); v.addWidget(logo)
        v.setContentsMargins(16, 16, 16, 16); v.setSpacing(12)
        t = QLabel(APP_NAME); t.setObjectName('aboutTitle'); t.setAlignment(Qt.AlignmentFlag.AlignCenter); v.addWidget(t)
        ver = QLabel(f'Version {VERSION}'); ver.setObjectName('aboutVersion'); ver.setAlignment(Qt.AlignmentFlag.AlignCenter); v.addWidget(ver)
        don = QLabel('<h3>\u2764 Help me keep this free \u2014 Sponsor Now</h3>'
                     f'<p>{APP_NAME} is free and open source, built by one disabled Navy veteran with no company behind it. '
                     'Every model test, bug fix and new feature costs real money in AI tools and test hardware. '
                     'If it saves you time, please chip in. Even $3 keeps the next version coming.</p>')
        don.setObjectName('donateCard'); don.setWordWrap(True); don.setTextFormat(Qt.TextFormat.RichText); don.setAlignment(Qt.AlignmentFlag.AlignCenter); v.addWidget(don)
        give = QPushButton('\u2764  Help me keep this free - Sponsor Now'); give.setObjectName('donateBtn'); give.setMinimumHeight(42); give.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Fixed)
        give.clicked.connect(lambda: open_url(DONATE_URL)); v.addWidget(give)
        intro = QLabel('Pick the things you want to save on: categories like tools, groceries or electronics, or specific items. '
                       'The app looks through free public deal feeds, coupons and sales, and a small AI that runs on this computer sums each one up. '
                       'No accounts, no subscriptions, no paid services, no tracking. Bookmark your deals page and it keeps itself up to date.')
        intro.setWordWrap(True); intro.setAlignment(Qt.AlignmentFlag.AlignCenter); v.addWidget(intro)
        lic = QLabel('License: GPL-3.0-or-later'); lic.setAlignment(Qt.AlignmentFlag.AlignCenter); v.addWidget(lic)
        for text, u in (('Veteran Prepper website', SITE_URL), ('Source code', SOURCE_URL), ('Report a bug', BUG_URL)):
            b = QPushButton(text); b.clicked.connect(lambda _=False, u=u: open_url(u)); v.addWidget(b)
        self.about_hw = QLabel('Checking this computer...'); self.about_hw.setWordWrap(True); self.about_hw.setAlignment(Qt.AlignmentFlag.AlignCenter); v.addWidget(self.about_hw)
        v.addStretch(1)
        sc = QScrollArea(); sc.setWidgetResizable(True); sc.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff); sc.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff); sc.setWidget(w); self.tabs.addTab(sc, 'About')

    # ---------- News ----------
    def build_news(self):
        w = QWidget(); v = QVBoxLayout(w)
        self.n_status = QLabel(); self.n_status.setWordWrap(True); v.addWidget(self.n_status)
        self.n_link = QLabel(); self.n_link.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse); v.addWidget(self.n_link)
        row = QHBoxLayout()
        for text, fn in (('Open my deals page', self.open_page), ('Copy bookmark link', lambda: QGuiApplication.clipboard().setText(self.e.url())),
                         ('Refresh now', lambda: self.e.request_refresh(force=True))):
            b = QPushButton(text); b.clicked.connect(fn); row.addWidget(b)
        self.pause_b = QPushButton('Pause schedule'); self.pause_b.setCheckable(True); row.addWidget(self.pause_b)
        self.pause_b.toggled.connect(self.toggle_pause); v.addLayout(row)
        self.n_err = QLabel(); self.n_err.setWordWrap(True); v.addWidget(self.n_err); v.addStretch(1)
        self.tabs.addTab(w, 'Deals')

    def toggle_pause(self, on):
        if on:
            self.e.stop_ev.set(); self.pause_b.setText('Resume schedule')
        else:
            self.e.stop_ev.clear(); self.e.start(serve=False); self.pause_b.setText('Pause schedule')

    def open_page(self):
        open_url(self.e.url())

    # ---------- Topics ----------
    def build_topics(self):
        w = QWidget(); h = QHBoxLayout(w)
        self.t_list = QListWidget(); h.addWidget(self.t_list, 1)
        right = QVBoxLayout(); f = QFormLayout()
        self.t_name = QLineEdit(); self.t_query = QLineEdit(); self.t_ex = QLineEdit(); self.t_on = QCheckBox('Look for deals on this pick')
        self.t_kind = QComboBox(); self.t_kind.addItems(['Category', 'Item']); self.t_max = QLineEdit(); self.t_max.setPlaceholderText('optional, e.g. 150')
        self.t_query.setPlaceholderText('words to search for, e.g. cordless drill')
        self.t_ex.setPlaceholderText('words to hide, separated by commas, e.g. refurbished, used')
        f.addRow('Name', self.t_name); f.addRow('Type', self.t_kind); f.addRow('Search words', self.t_query); f.addRow('Hide deals with', self.t_ex); f.addRow('Highest price \u0024', self.t_max); f.addRow('', self.t_on)
        right.addLayout(f); row = QHBoxLayout()
        for text, fn in (('Save pick', self.save_topic), ('Add pick', self.add_topic), ('Remove pick', self.del_topic),
                         ('Move up', lambda: self.move_topic(-1)), ('Move down', lambda: self.move_topic(1))):
            b = QPushButton(text); b.clicked.connect(fn); row.addWidget(b)
        right.addLayout(row); right.addWidget(QLabel('Changes refresh your deals page right away.')); right.addStretch(1); h.addLayout(right, 2)
        self.t_list.currentRowChanged.connect(self.show_topic); self.fill_topics(); self.tabs.addTab(w, 'My picks')

    def fill_topics(self, sel=0):
        self.t_list.clear()
        for t in self.s['picks']:
            self.t_list.addItem(('' if t.get('enabled', True) else '(off) ') + t['name'])
        if self.s['picks']:
            self.t_list.setCurrentRow(min(sel, len(self.s['picks']) - 1))
        if hasattr(self, 'src_topic'):
            self.src_topic.blockSignals(True); self.src_topic.clear(); self.src_topic.addItems([t['name'] for t in self.s['picks']]); self.src_topic.blockSignals(False); self.show_sources()

    def show_topic(self, i):
        if 0 <= i < len(self.s['picks']):
            t = self.s['picks'][i]; self.t_name.setText(t['name']); self.t_query.setText(t.get('query', '')); self.t_ex.setText(t.get('exclude', '')); self.t_on.setChecked(t.get('enabled', True)); self.t_kind.setCurrentIndex(0 if t.get('kind') == 'category' else 1); self.t_max.setText(str(t['max_price']) if t.get('max_price') else '')

    def changed(self, sel=None):
        S.save(self.s); self.e.reload_settings(); self.s = self.e.settings
        if sel is not None: self.fill_topics(sel)
        self.e.request_refresh(force=True)

    def save_topic(self):
        i = self.t_list.currentRow()
        if i < 0 or not self.t_name.text().strip(): return
        t = self.s['picks'][i]; t.update(name=self.t_name.text().strip(), query=self.t_query.text().strip(), exclude=self.t_ex.text().strip(), enabled=self.t_on.isChecked(), kind='category' if self.t_kind.currentIndex() == 0 else 'item',
                 max_price=self._num(self.t_max.text()))
        self.changed(i)

    @staticmethod
    def _num(t):
        try: return max(0.0, float(t.strip().lstrip('\u0024') or 0))
        except ValueError: return 0.0

    def add_topic(self):
        self.s['picks'].append({'name': 'New pick', 'kind': 'item', 'query': '', 'exclude': '', 'max_price': 0, 'feeds': [], 'enabled': True}); S.save(self.s); self.fill_topics(len(self.s['picks']) - 1)

    def del_topic(self):
        i = self.t_list.currentRow()
        if i >= 0 and QMessageBox.question(self, APP_NAME, f'Remove the pick "{self.s["picks"][i]["name"]}"?') == QMessageBox.StandardButton.Yes:
            self.s['picks'].pop(i); self.changed(max(0, i - 1))

    def move_topic(self, d):
        i = self.t_list.currentRow(); j = i + d
        if 0 <= i < len(self.s['picks']) and 0 <= j < len(self.s['picks']):
            ts = self.s['picks']; ts[i], ts[j] = ts[j], ts[i]; S.save(self.s); self.e.reload_settings(); self.s = self.e.settings; self.fill_topics(j)

    # ---------- Sources ----------
    def build_sources(self):
        w = QWidget(); v = QVBoxLayout(w)
        self.gn = QCheckBox('Search Google News (free RSS) for deals on each pick'); self.gn.setChecked(self.s.get('use_google_news', True)); v.addWidget(self.gn)
        self.sd = QCheckBox('Search Slickdeals (free RSS) for each pick'); self.sd.setChecked(self.s.get('use_slickdeals', True)); v.addWidget(self.sd)
        self.gen = QCheckBox('Also read these general deal feeds (one address per line) and keep what matches your picks:'); self.gen.setChecked(self.s.get('use_general_feeds', True)); v.addWidget(self.gen)
        self.gen_feeds = QPlainTextEdit(); self.gen_feeds.setPlainText('\n'.join(self.s.get('general_feeds', []))); self.gen_feeds.setMaximumHeight(90); v.addWidget(self.gen_feeds)
        row = QHBoxLayout(); row.addWidget(QLabel('Pick')); self.src_topic = QComboBox(); row.addWidget(self.src_topic, 1); v.addLayout(row)
        v.addWidget(QLabel('Extra RSS or Atom deal feeds for this pick only, one web address per line:'))
        self.src_feeds = QPlainTextEdit(); v.addWidget(self.src_feeds, 1)
        row = QHBoxLayout()
        b = QPushButton('Save sources'); b.clicked.connect(self.save_sources); row.addWidget(b)
        b = QPushButton('Check these feeds'); b.clicked.connect(self.check_feeds); row.addWidget(b); v.addLayout(row)
        self.src_out = QLabel(); self.src_out.setWordWrap(True); v.addWidget(self.src_out)
        v.addWidget(QLabel('The bot reads feeds politely: it names itself, waits between requests to the same site, remembers what it read for 30 minutes, and never signs in.'))
        self.src_topic.currentIndexChanged.connect(self.show_sources)
        self.src_topic.addItems([t['name'] for t in self.s['picks']]); self.show_sources(); self.tabs.addTab(w, 'Sources')

    def show_sources(self, *_):
        i = self.src_topic.currentIndex()
        if 0 <= i < len(self.s['picks']):
            self.src_feeds.setPlainText('\n'.join(self.s['picks'][i].get('feeds', [])))

    def save_sources(self):
        i = self.src_topic.currentIndex()
        if i >= 0:
            self.s['picks'][i]['feeds'] = [l.strip() for l in self.src_feeds.toPlainText().splitlines() if l.strip()]
        self.s['use_google_news'] = self.gn.isChecked(); self.s['use_slickdeals'] = self.sd.isChecked(); self.s['use_general_feeds'] = self.gen.isChecked()
        self.s['general_feeds'] = [l.strip() for l in self.gen_feeds.toPlainText().splitlines() if l.strip()]; self.changed(); self.src_out.setText('Saved. Your deals page is refreshing.')

    def check_feeds(self):
        out = []
        for u in [l.strip() for l in self.src_feeds.toPlainText().splitlines() if l.strip()][:10]:
            try:
                out.append(f'OK, {len(feeds.parse(polite.fetch(u), u))} deals: {u}')
            except Exception as ex:
                out.append(f'Problem: {u}: {ex}')
        self.src_out.setText('\n'.join(out) or 'No feeds to check.')

    # ---------- Schedule ----------
    def build_schedule(self):
        w = QWidget(); f = QFormLayout(w)
        self.sch = QComboBox(); self.sch_vals = [60, 180, 360, 720]
        self.sch.addItems(['Every hour', 'Every 3 hours', 'Every 6 hours', 'Every 12 hours'])
        self.sch.setCurrentIndex(self.sch_vals.index(self.s['schedule_minutes']) if self.s['schedule_minutes'] in self.sch_vals else 1)
        self.q1 = QLineEdit(self.s.get('quiet_start', '')); self.q2 = QLineEdit(self.s.get('quiet_end', ''))
        self.q1.setPlaceholderText('e.g. 22:00'); self.q2.setPlaceholderText('e.g. 06:00')
        self.ror = QCheckBox('Also refresh when I reload my deals page (at most every 5 minutes)'); self.ror.setChecked(self.s.get('refresh_on_reload', True))
        self.per = QSpinBox(); self.per.setRange(3, 30); self.per.setValue(self.s.get('per_pick', 10))
        self.slen = QComboBox(); self.slen.addItems(['short', 'medium']); self.slen.setCurrentText(self.s.get('summary_length', 'short'))
        self.keep = QSpinBox(); self.keep.setRange(1, 60); self.keep.setValue(self.s.get('keep_days', 7))
        f.addRow('Check for deals', self.sch); f.addRow('Quiet hours start', self.q1); f.addRow('Quiet hours end', self.q2); f.addRow('', self.ror)
        f.addRow('Deals per pick', self.per); f.addRow('Summary length', self.slen); f.addRow('Keep deals for (days)', self.keep)
        b = QPushButton('Save schedule'); b.clicked.connect(self.save_schedule); f.addRow('', b)
        f.addRow('', QLabel('The schedule runs while Savings Finder is open (it can sit in the tray).'))
        self.tabs.addTab(w, 'Schedule')

    def save_schedule(self):
        import re
        for q in (self.q1, self.q2):
            if q.text().strip() and not re.match(r'^([01]?\d|2[0-3]):[0-5]\d$', q.text().strip()):
                QMessageBox.warning(self, APP_NAME, 'Quiet hours use 24-hour time, like 22:00.'); return
        self.s.update(schedule_minutes=self.sch_vals[self.sch.currentIndex()], quiet_start=self.q1.text().strip(), quiet_end=self.q2.text().strip(),
                      refresh_on_reload=self.ror.isChecked(), per_pick=self.per.value(), summary_length=self.slen.currentText(), keep_days=self.keep.value())
        S.save(self.s); self.e.reload_settings(); self.s = self.e.settings; self.statusBar().showMessage('Schedule saved.', 4000)

    # ---------- Settings ----------
    def build_settings(self):
        w = QWidget(); f = QFormLayout(w)
        self.tier = QComboBox(); self.tier_keys = ['auto'] + models.ORDER
        self.tier.addItems(['Automatic (picked for this computer)'] + [f"{models.TIERS[k]['label']}: {models.TIERS[k]['model']}, {gb(models.TIERS[k]['size'])}" for k in models.ORDER])
        self.tier.setCurrentIndex(self.tier_keys.index(self.s.get('model_tier', 'auto')))
        self.m_state = QLabel(); self.m_state.setWordWrap(True); self.prog = QProgressBar(); self.prog.setVisible(False)
        row = QHBoxLayout()
        for text, fn in (('Download model', self.download), ('Cancel download', self.cancel_download), ('Delete model', self.delete_model)):
            b = QPushButton(text); b.clicked.connect(fn); row.addWidget(b)
        self.useai = QCheckBox('Use AI summaries'); self.useai.setChecked(self.s.get('use_ai', True))
        self.port = QSpinBox(); self.port.setRange(1024, 65000); self.port.setValue(self.s.get('port', 8782))
        self.login = QCheckBox('Start Savings Finder when I log in (in the tray)'); self.login.setChecked(self.s.get('start_at_login', False))
        self.tray_cb = QCheckBox('Closing the window keeps it running in the tray'); self.tray_cb.setChecked(self.s.get('close_to_tray', True))
        self.theme = QComboBox(); self.theme.addItems(['light', 'dark', 'high']); cur = self.s.get('theme', 'dark'); self.theme.setCurrentText('dark' if cur == 'normal' else cur)
        f.addRow('AI model', self.tier); f.addRow('', self.m_state); f.addRow('', self.prog); f.addRow('', row); f.addRow('', self.useai)
        f.addRow('Deals page port', self.port); f.addRow('', self.login); f.addRow('', self.tray_cb); f.addRow('Theme (high = high contrast)', self.theme)
        b = QPushButton('Save settings'); b.clicked.connect(self.save_settings); f.addRow('', b)
        f.addRow('', QLabel(f'Your data folder: {data_dir()}'))
        self.tabs.addTab(w, 'Settings')

    def save_settings(self):
        old_port = self.s.get('port')
        self.s.update(model_tier=self.tier_keys[self.tier.currentIndex()], use_ai=self.useai.isChecked(), port=self.port.value(),
                      start_at_login=self.login.isChecked(), close_to_tray=self.tray_cb.isChecked(), theme=self.theme.currentText())
        try:
            autostart.set_enabled(self.s['start_at_login'])
        except Exception as ex:
            QMessageBox.warning(self, APP_NAME, f'Could not change start at login: {ex}')
        S.save(self.s); self.e.reload_settings(); self.s = self.e.settings
        self.apply_theme()
        msg = 'Settings saved.' + (' The new port is used after you restart the app.' if old_port != self.s['port'] else '')
        self.statusBar().showMessage(msg, 6000)

    def download(self):
        self.save_settings(); self.e.start_download(self.e.tier())

    def cancel_download(self):
        if self.e.download: self.e.download.cancel()

    def delete_model(self):
        t = self.e.tier()
        if QMessageBox.question(self, APP_NAME, f"Delete the {models.TIERS[t]['model']} model? You can download it again later.") == QMessageBox.StandardButton.Yes:
            self.e.llm.stop(); models.delete(t)

    # ---------- first launch ----------
    def first_launch(self):
        hw = self.e.hw(); g = hw.get('gpus') or []
        gtxt = ', '.join(f"{x['name']} ({x['vram_gb']} GB)" for x in g) or 'none found (CPU only)'
        t = self.e.tier(); m = models.TIERS[t]
        self.about_hw.setText(f"This computer: {hw['cpu']['name']} ({hw['cpu']['arch']}, {hw['cpu']['threads']} threads), {hw['ram_gb']} GB RAM, GPU: {gtxt}. "
                              f"AI model: {m['model']} ({m['label']} tier).")
        if self.e.model_ready() or self.s.get('model_prompted'):
            return
        if not self.s.get('use_ai', True):
            return
        # First launch: download the model that fits this computer automatically (no prompt).
        self.s['model_prompted'] = True; S.save(self.s)
        self.e.start_download(t)
        self.about_hw.setText(self.about_hw.text() + f" Downloading the AI model now ({gb(m['size'])}); your deals work while it downloads.")

    # ---------- refresh ----------
    def tick(self):
        st = self.e.status()
        nr = time.strftime('%I:%M %p', time.localtime(st['next_run'])).lstrip('0') if st['last_run'] else 'soon'
        lr = time.strftime('%I:%M %p', time.localtime(st['last_run'])).lstrip('0') if st['last_run'] else 'not yet'
        self.n_status.setText(f"<b>{st['message']}</b><br>Last update: {lr} &middot; Next: {nr} &middot; {st['stories']} deals saved<br>"
                              f"AI: {models.TIERS[st['tier']]['model']} " + ('(ready)' if st['model_ready'] else '(not downloaded)'))
        self.n_link.setText(f'Your deals page (bookmark it): {self.e.url()}')
        bad = st['errors']
        self.n_err.setText(('Feed problems:\n' + '\n'.join(f"{x['topic']}: {x['error']}" for x in bad[:8])) if bad else '')
        d = st['download']
        if d and d['state'] == 'running':
            self.prog.setVisible(True); self.prog.setMaximum(100); self.prog.setValue(int(100 * d['done'] / max(1, d['total'])))
            self.m_state.setText(f"Downloading {models.TIERS[d['tier']]['model']}: {gb(d['done'])} of {gb(d['total'])}"); self.sb.setText('Downloading AI model...')
        else:
            self.prog.setVisible(False)
            if d and d['state'] == 'error':
                self.m_state.setText('Download failed: ' + d['error'])
                if self.s.get('model_prompted'): self.s['model_prompted'] = False; S.save(self.s)
            elif d and d['state'] == 'done' and not getattr(self, '_dl_done', False):
                self._dl_done = True; self.e.request_refresh(force=True)
            if not (d and d['state'] == 'error'):
                self.m_state.setText(f"{models.TIERS[st['tier']]['model']}: " + ('installed' if st['model_ready'] else 'not downloaded yet'))
            self.sb.setText(st['message'])

    def show_normal(self):
        self.show(); self.raise_(); self.activateWindow()

    def closeEvent(self, ev):
        if self.tray and self.s.get('close_to_tray', True) and not self.quitting:
            ev.ignore(); self.hide()
            if not getattr(self, '_told', False):
                self._told = True; self.tray.showMessage(APP_NAME, 'Still running in the tray, so your deals keep updating.')
            return
        self.quit()

    def quit(self):
        self.quitting = True; self.e.shutdown(); QApplication.instance().quit()


def run(engine, minimized=False):
    app = QApplication.instance() or QApplication(sys.argv)
    app.setApplicationName(APP_NAME); app.setDesktopFileName(APP_ID); app.setQuitOnLastWindowClosed(False)
    app.setStyleSheet(qss(resolve_colors(engine.settings.get('theme', 'dark'))))
    w = Window(engine, minimized)
    if not w.tray:
        app.setQuitOnLastWindowClosed(True)
    return app.exec()
