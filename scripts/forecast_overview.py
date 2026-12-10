"""Reader-facing view of the issued fixed windows at the saved evaluation cutoff."""
from collections import defaultdict
from html import escape
from zoneinfo import ZoneInfo

from forecasting import instant
from reader import MONTHS, edition_time
from signals import safe_url


PRAGUE = ZoneInfo('Europe/Prague')
HORIZONS = {7: '7 dní', 30: '30 dní'}
FINAL = {'yes', 'no', 'void'}
STATUS = {
    'open': 'Otevřeno', 'yes': 'Potvrzeno', 'no': 'Podmínky nesplněny',
    'unknown': 'Zatím nelze rozhodnout', 'void': 'Uzavřeno bez výsledku',
    'awaiting_issue': 'Čeká na vydání', 'missed': 'Odhad nebyl včas vydán',
    'abstained': 'Vydáno bez číselného odhadu', 'settling': 'Čekáme na hlášení',
    'awaiting_resolution': 'Čeká na vyhodnocení',
    'awaiting_final_resolution': 'Konečné rozhodnutí je po termínu',
}
QUESTIONS = {
    'eu-sabotage-disclosure': 'Připíší sledované úřady Rusku závažnou fyzickou sabotáž v EU nebo zmařený pokus o ni?',
    'cze-sabotage-disclosure': 'Připíší české úřady Rusku závažnou sabotáž v Česku nebo zmařený pokus o ni?',
    'nato-armed-attack': 'Zaútočí ruské ozbrojené síly úmyslně na člena NATO?',
    'baltic-armed-attack': 'Zaútočí ruské ozbrojené síly úmyslně na některý z pobaltských států NATO?',
    'rus-mobilisation-order': 'Nařídí Rusko nucenou mobilizaci alespoň 100 000 lidí?',
    'belarus-combat-entry': 'Zapojí se běloruské jednotky do pozemních bojů proti Ukrajině?',
    'nuclear-demonstration': 'Provede Rusko demonstrační nebo zkušební jaderný výbuch?',
    'nuclear-use': 'Použije Rusko jadernou zbraň proti vojenskému nebo obydlenému cíli?',
}
GRID = {
    'v1': 'Potvrdí Ukrenergo nouzová omezení elektřiny po ruských útocích alespoň ve třech oblastech v jednom dni?',
    'v2': 'Potvrdí Ukrenergo nouzová omezení elektřiny po ruských útocích?',
}


def question(row):
    topic, _, version = row['question_id'].rpartition('-')
    if version in GRID:
        if topic == 'ukraine-grid-emergency':
            return GRID[version]
        return QUESTIONS.get(topic, row['label'])
    return row['label']


def pct(value):
    return f'{value * 100:g}'.replace('.', ',') + ' %'


def stamp(value):
    local = instant(value).astimezone(PRAGUE)
    return f'<time datetime="{escape(value, quote=True)}">{edition_time({"time": local.isoformat()})}</time>'


def period_label(row):
    start, end = (instant(row[key]).astimezone(PRAGUE) for key in ('window_start', 'window_end'))
    if (start.year, start.month) == (end.year, end.month):
        return f'{start.day}.–{end.day}. {MONTHS[end.month - 1]} {end.year}'
    first_year = f' {start.year}' if start.year != end.year else ''
    return f'{start.day}. {MONTHS[start.month - 1]}{first_year} – {end.day}. {MONTHS[end.month - 1]} {end.year}'


def period_hours(row):
    def clock(key):
        dt = instant(row[key]).astimezone(PRAGUE)
        return dt.strftime('%H:%M') + (' SELČ' if dt.dst() else ' SEČ')
    start, end = clock('window_start'), clock('window_end')
    if start == end:
        return f'Začátek i konec v {start}.'
    return f'Začátek v {start}, konec v {end}.'


def record_link(row, label):
    return f'<a href="#{escape(row["id"], quote=True)}">{escape(label)}</a>'


def pending_question(row, contract, issues):
    probability = 'Bez čísla' if row['p'] is None else pct(row['p'])
    status = '' if row['status'] == 'open' else f'<small>{STATUS[row["status"]]}</small>'
    note = '<p>Dílčí otázka. V souhrnném skóre se počítá pouze širší otázka.</p>' if not row['primary_score'] else ''
    basis = ''
    if row['issued_at']:
        original = issues[row['id']]
        reason = original.get('abstention_reason') or original['rationale']
        basis = f'<strong>Zdůvodnění při vydání</strong><p>{escape(reason)}</p><p>Vydáno {stamp(row["issued_at"])}.</p>'
    return f'''<details class="forecast-question"><summary>
<span class="forecast-value">{probability}</span><span>{escape(question(row))}{status}</span></summary>
<div class="forecast-answer"><strong>Co se započítá</strong><p>{escape(contract['definition'])}</p>{note}{basis}
{record_link(row, 'Původní záznam a podklady')}</div></details>'''


def settled_question(row):
    decision = row['outcome']
    title = question(row)
    if row['status'] == 'yes' and row['question_id'] in ('ukraine-grid-emergency-v1', 'ukraine-grid-emergency-v2'):
        where = ' nejméně ve třech oblastech v jednom dni' if row['question_id'].endswith('-v1') else ''
        title = f'Ukrenergo potvrdilo nouzová omezení dodávek elektřiny po ruských útocích{where}.'
    url = next((url for url in decision['source_urls'] if safe_url(url)), None)
    source = f'<a href="{escape(url, quote=True)}" rel="noopener noreferrer">Otevřít zdroj</a>' if url else ''
    return f'''<article class="forecast-verdict"><p class="verdict-status">{STATUS[row['status']]}</p>
<h4>{escape(title)}</h4><p>Původní odhad <strong>{pct(row['p'])}</strong></p>
<p>Vyhodnoceno {stamp(decision['resolved_at'])}</p>
<div class="forecast-result-links">{source}{record_link(row, 'Podklady k výsledku')}</div></article>'''


def window_content(rows, contracts, issues):
    first = rows[0]
    pending = sorted((r for r in rows if r['status'] not in FINAL),
                     key=lambda r: (r['p'] is None, -(r['p'] or 0)))
    settled = [r for r in rows if r['status'] in FINAL]
    items = ''.join(pending_question(r, contracts[r['question_id']], issues) for r in pending)
    results = ''.join(settled_question(r) for r in settled)
    return f'''<div class="forecast-period"><h2>{period_label(first)}</h2>
<p>{HORIZONS[first['horizon_days']]} · {period_hours(first)}</p></div>
<div class="forecast-spread"><aside class="forecast-settled"><h3>Co už víme</h3>
{results or '<p>V tomto období zatím nemá žádná otázka konečný výsledek.</p>'}</aside>
<section class="forecast-list"><h3>Sledované otázky</h3>
{items or '<p>Všechny otázky v tomto období už mají konečný výsledek.</p>'}</section></div>'''


def past_window(rows):
    first = rows[0]
    yes = sum(row['status'] == 'yes' for row in rows)
    no = sum(row['status'] == 'no' for row in rows)
    entries = []
    for row in rows:
        original = 'Bez čísla' if row['p'] is None else pct(row['p'])
        entries.append(f'<li>{record_link(row, question(row))}<span>{original}</span><strong>{STATUS[row["status"]]}</strong></li>')
    return f'''<details class="forecast-history"><summary><span>{period_label(first)}</span>
<span>{HORIZONS[first['horizon_days']]} · {yes}× ano · {no}× ne · celkem {len(rows)}</span></summary>
<div><p>Od {stamp(first['window_start'])} do {stamp(first['window_end'])}. U každé otázky je původní odhad a stav k uzávěrce.</p>
<ul>{''.join(entries)}</ul></div></details>'''


def overview(data, contracts, issues, quarterly_url=None):
    as_of = instant(data['as_of'])
    windows = defaultdict(list)
    for row in data['rows']:
        key = (row['horizon_days'], instant(row['window_start']), instant(row['window_end']), row['protocol'])
        windows[key].append(row)
    panels = []
    for days, label in HORIZONS.items():
        visible = []
        for (horizon, start, end, _), rows in sorted(windows.items()):
            if horizon != days or end <= as_of:
                continue
            body = window_content(rows, contracts, issues)
            if start > as_of:
                body = f'<details class="forecast-next"><summary>Příští období · {period_label(rows[0])}</summary>{body}</details>'
            visible.append(body)
        if not visible:
            visible.append(f'<p class="forecast-empty">Pro horizont {label} zatím není k této uzávěrce žádné probíhající ani připravované období.</p>')
        panels.append(f'<section id="odhady-{days}" class="forecast-panel" aria-label="Odhady na {label}">{"".join(visible)}</section>')
    past = sorted((rows for (_, _, end, _), rows in windows.items() if end <= as_of),
                  key=lambda rows: instant(rows[0]['window_end']), reverse=True)
    history = ''.join(past_window(rows) for rows in past[:3]) or '<p>První období ještě neskončilo.</p>'
    switches = ''.join(f'<a href="#odhady-{days}">{label}</a>' for days, label in HORIZONS.items())
    quarter = f'<a href="{escape(quarterly_url, quote=True)}">Leden–březen 2027</a>' if quarterly_url else ''
    return f'''<header class="forecast-intro"><p>Stav k uzávěrce · {stamp(data['as_of'])}</p>
<h1>Prognózy</h1><p>Odhady vydáváme před začátkem každého období. Jakmile známe výsledek, doplníme ho i se zdroji.</p></header>
<div class="forecast-tools"><nav class="forecast-horizons" aria-label="Délka prognózy">{switches}</nav>
<nav class="forecast-jumps" aria-label="Další části prognóz">{quarter}<a href="#predchozi-obdobi">Předchozí období</a><a href="#presnost">Přesnost a podklady</a></nav></div>
{''.join(panels)}
<section class="forecast-past" id="predchozi-obdobi"><h2>Jak dopadly starší odhady</h2>
<p>Poslední ukončená období včetně české a pobaltské podotázky. Některé výsledky čekají na ověření i po konci období.</p>
{history}<a class="forecast-all" href="#vsechna-vydani">Všechna období a jejich výsledky</a></section>'''
