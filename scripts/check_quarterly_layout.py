"""Check the built quarterly tables in headless Chrome at phone and desktop widths."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import re
import shutil
import subprocess
from tempfile import TemporaryDirectory
from threading import Thread

from quarterly import PAGES


SITE = Path(__file__).resolve().parents[1] / '_site'
FRAMES = ''.join(f'<iframe title="{lang} {width}px" width="{width}" height="734" src="/{page}"></iframe>'
                 for lang, page in PAGES.items() for width in (320, 390, 768, 1329))
CHECK = """<script>
window.addEventListener('load', () => {
  const issues = [];
  for (const frame of document.querySelectorAll('iframe')) {
    const doc = frame.contentDocument;
    const wrappers = doc.querySelectorAll('.quarterly .table-wrap');
    if (!wrappers.length) issues.push(frame.title + ' missing tables');
    for (const wrapper of wrappers) {
      if (wrapper.scrollWidth > wrapper.clientWidth + 1)
        issues.push(frame.title + ' horizontal overflow (' + wrapper.scrollWidth + 'px in ' + wrapper.clientWidth + 'px)');
      const bounds = wrapper.getBoundingClientRect();
      for (const row of wrapper.querySelectorAll('tr')) {
        const [question, estimate] = row.cells;
        if (question.clientWidth <= estimate.clientWidth) issues.push(frame.title + ' question column too narrow');
        for (const cell of row.cells) {
          const box = cell.getBoundingClientRect();
          const range = doc.createRange();
          range.selectNodeContents(cell);
          for (const rect of range.getClientRects()) {
            if (rect.left < Math.max(bounds.left, box.left) - 1 || rect.right > Math.min(bounds.right, box.right) + 1)
              issues.push(frame.title + ' clipped text: ' + cell.textContent);
          }
        }
      }
    }
  }
  document.querySelector('output').textContent = [...new Set(issues)].slice(0, 6).join(' | ') || 'pass';
});
</script>"""


class Preview(SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path != '/layout-check':
            return super().do_GET()
        self.send_response(200)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.end_headers()
        self.wfile.write(('<!doctype html><meta charset="utf-8"><output>pending</output>' + FRAMES + CHECK).encode())

    def log_message(self, *_):
        pass


def main():
    chrome = shutil.which('google-chrome') or shutil.which('chromium') or '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
    with TemporaryDirectory() as profile, ThreadingHTTPServer(('127.0.0.1', 0), partial(Preview, directory=SITE)) as server:
        Thread(target=server.serve_forever, daemon=True).start()
        try:
            run = subprocess.run([chrome, '--headless', '--disable-background-networking', '--no-first-run',
                                  f'--user-data-dir={profile}', '--dump-dom', f'http://127.0.0.1:{server.server_port}/layout-check'],
                                 capture_output=True, text=True, timeout=60, check=True)
        finally:
            server.shutdown()
    result = re.search(r'<output>(.*?)</output>', run.stdout)
    if not result or result[1] != 'pass':
        raise SystemExit(result[1] if result else 'Browser did not return a layout result')
    print('Quarterly tables fit at four widths in both languages.')


if __name__ == '__main__':
    main()
