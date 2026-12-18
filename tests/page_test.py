#!/usr/bin/env python3
"""
page_test.py — opens the landing page in headless Chrome and checks that
every demo card renders with working links. Fails on any script error,
any console error, any request to another site (the page must work offline),
or a failed check below.
    pip install playwright      # uses the installed Google Chrome if there is one
    python tests/page_test.py
"""
import functools, http.server, json, os, sys, threading
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def serve():
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Quiet, directory=ROOT))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def launch(p):
    try:
        return p.chromium.launch(channel='chrome', args=['--no-sandbox'])
    except Exception:
        return p.chromium.launch(args=['--no-sandbox'])


# The scenario runs in the page once it has loaded. It returns
# [[ok, "what was checked"], ...].
SCENARIO = r"""
(async () => {
const w = ms => new Promise(r => setTimeout(r, ms));
const $ = s => document.querySelector(s);
const until = async (f, ms = 5000) => { const end = Date.now() + ms; while (Date.now() < end) { try { if (f()) return true; } catch {} await w(50); } return false; };
const out = [];
const check = (ok, what) => out.push([!!ok, what]);
const setInput = (sel, v) => { const el = $(sel); el.value = v; el.dispatchEvent(new Event('change')); };
const cards = [...document.querySelectorAll('a')].filter(a => /Open/.test(a.textContent));
check(cards.length >= 6, `${cards.length} "Open" buttons rendered`);
const slugs = ['morse-key-demo', 'packet-inspector-demo', 'wireless-address-demo', 'bus-protocol-demo', 'telemetry-demo', 'rssi-demo', 'espsdr-demo'];
for (const s of slugs) check(cards.some(a => a.href.endsWith('/' + s + '/')), `${s} has an Open link`);
for (const s of ['intro-emf-lab', 'signal-modulation-lab', 'analog-circuits-lab', 'digital-logic-lab', 'control-systems-lab', 'rf-propagation-lab']) check(cards.some(a => a.href.endsWith('/' + s + '/')), `${s} has an Open link`);
const sims = [...document.querySelectorAll('#sim-grid .card')];
check(sims.length === 6 && sims.every(c => !c.classList.contains('wide')), 'six simulation cards, in a normal grid');
check(sims.every(c => !c.querySelector('.num-tag')), 'simulation cards are not numbered');
const sml = sims.find(c => c.querySelector('a[href$="/signal-modulation-lab/"]'));
check(sml && /in testing/.test(sml.textContent) && !sml.querySelector('.chip.demo'), 'the modulation lab shows "in testing" and no demo-mode chip');
const acl = sims.find(c => c.querySelector('a[href$="/analog-circuits-lab/"]'));
check(acl && /in testing/.test(acl.textContent) && !acl.querySelector('.chip.demo'), 'the analog circuits lab shows "in testing" and no demo-mode chip');
for (const s of ['digital-logic-lab', 'control-systems-lab']) {
  const c = sims.find(x => x.querySelector(`a[href$="/${s}/"]`));
  check(c && !/in testing/.test(c.textContent) && !c.querySelector('.chip.demo'), `${s} has no "in testing" chip and no demo-mode chip`);
}
const wl = [...document.querySelectorAll('#wireless-grid .card')];
const bus = wl.findIndex(c => c.querySelector('a[href$="/bus-protocol-demo/"]')), tel = wl.findIndex(c => c.querySelector('a[href$="/telemetry-demo/"]'));
check(bus >= 0 && bus === tel - 1 && wl[bus].querySelector('.chip.demo'), 'Bus Protocols sits just before Telemetry, with a demo-mode chip');
check(![...document.body.innerText.matchAll(/jammer/gi)].length, 'no card still says "jammer"');
const term = document.querySelector('#term-body');
check(term && term.textContent.trim().length > 0, 'the hero terminal shows a session');
return out;
})()
"""


def main():
    srv = serve()
    base = 'http://127.0.0.1:%d/' % srv.server_address[1]
    problems = []
    with sync_playwright() as p:
        b = launch(p)
        pg = b.new_page(viewport={'width': 1360, 'height': 1000})
        pg.on('pageerror', lambda e: problems.append('script error: %s' % e))
        pg.on('console', lambda m: m.type == 'error' and problems.append('console error: %s' % m.text))
        pg.on('dialog', lambda d: d.accept())

        def request(r):
            host = urlparse(r.url).hostname
            if host not in ('127.0.0.1', 'localhost', None):
                problems.append('request to another site: %s' % r.url)
        pg.on('request', request)
        pg.on('response', lambda r: r.status >= 400 and not r.url.endswith('/favicon.ico')
              and problems.append('HTTP %d: %s' % (r.status, r.url)))
        pg.goto(base, wait_until='networkidle')
        fonts = pg.evaluate("document.fonts.ready.then(() => [...document.fonts].filter(f => f.status === 'loaded').map(f => f.family + ' ' + f.weight))")
        results = pg.evaluate(SCENARIO)
        b.close()
    srv.shutdown()
    print('  %s  fonts loaded locally: %s' % ('ok  ' if fonts else 'FAIL', ', '.join(sorted(set(fonts))) or 'none'))
    if not fonts:
        problems.append('no font loaded from fonts/')
    for ok, what in results:
        print('  %s  %s' % ('ok  ' if ok else 'FAIL', what))
        if not ok:
            problems.append(what)
    for pr in problems:
        print('  FAIL  ' + pr)
    print('\n%d problem(s)' % len(problems) if problems else '\npage checks passed')
    sys.exit(1 if problems else 0)


if __name__ == '__main__':
    main()
