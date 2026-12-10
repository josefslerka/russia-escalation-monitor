"""Publish the frozen first-quarter issue separately from the weekly/monthly series."""
from datetime import date, datetime, time, timedelta
from html import escape
import json
from math import isclose, isfinite
from zoneinfo import ZoneInfo

from forecast_methods import available
from signals import safe_url

STEM = 'quarterly-2027-q1'
FILE = 'quarterly/2027-q1.json'
PUBLIC_FILE = 'data/' + FILE
PAGES = {'cs': STEM + '.html', 'en': STEM + '.en.html'}
TITLE = {'cs': 'Výhled na leden až březen 2027', 'en': 'Outlook for January to March 2027'}


def distribution(values):
    return all(type(p) in (float, int) and isfinite(p) and 0 <= p <= 1 for p in values) and isclose(sum(values), 1)


def load_issue(folder, evidence, bundle):
    path = folder / FILE
    if not path.exists():
        return None
    issue = json.loads(path.read_text())
    start = date.fromisoformat(issue['start_date'])
    end = date.fromisoformat(issue['end_date_inclusive'])
    days = (end - start).days + 1
    cutoff, issued, review = (datetime.fromisoformat(issue[k]) for k in ('source_cutoff', 'issued_at', 'review_cutoff'))
    if days <= 0 or any(t.tzinfo is None for t in (cutoff, issued, review)) or cutoff > issued:
        raise ValueError('Invalid quarterly issue dates')
    runs = {run['id']: run for run in bundle['monitoring-runs.jsonl']}
    run = runs[issue['monitoring_run_id']]
    if datetime.fromisoformat(run['finished_at']) > cutoff:
        raise ValueError('Quarterly research extends beyond its evidence cutoff')
    checks = {c['id'] for c in bundle['coverage.jsonl'] if c['run_id'] == run['id'] and
              datetime.fromisoformat(c['checked_at']) <= cutoff}
    requested_ids = {i for q in issue['questions'] for i in q['evidence_ids']}
    evidence_ids = {row['id'] for row in evidence if row['id'] in requested_ids and available(row, cutoff)}
    questions = issue['questions']
    if not questions or len({q['id'] for q in questions}) != len(questions):
        raise ValueError('Missing or duplicate quarterly question')
    for q in questions:
        zone = ZoneInfo(q['zone'])
        if not issued < datetime.combine(start, time.min, zone) or review < datetime.combine(end + timedelta(days=1), time.min, zone):
            raise ValueError('Quarterly estimate must precede its window and be reviewed afterwards')
        if not q['check_ids'] or not set(q['check_ids']) <= checks or not set(q['evidence_ids']) <= evidence_ids:
            raise ValueError('Unknown quarterly research or evidence reference')
        for field in ('question', 'basis', 'qualifies', 'audit', 'missing'):
            if not all(q[field].get(lang, '').strip() for lang in PAGES):
                raise ValueError('Missing bilingual quarterly contract text')
        if not q['sources'] or not set(q['sources']) <= issue['sources'].keys():
            raise ValueError('Missing quarterly source')
        outcomes = q['outcomes']
        ps = [item['p'] for item in outcomes]
        scenarios = q['scenarios']
        if not distribution(ps) or not distribution([s['weight'] for s in scenarios]):
            raise ValueError('Invalid quarterly probability distribution')
        if any(len(s['probabilities']) != len(ps) or not distribution(s['probabilities']) for s in scenarios):
            raise ValueError('Invalid quarterly scenario')
        for index, p in enumerate(ps):
            if not isclose(p, sum(s['probabilities'][index] * s['weight'] for s in scenarios), abs_tol=1e-10):
                raise ValueError('Quarterly estimate differs from its weighted scenarios')
        if q['type'] == 'binary':
            if [x['key'] for x in outcomes] != ['yes', 'no']:
                raise ValueError('Invalid quarterly binary outcomes')
        elif q['type'] == 'day_bands':
            next_day = 0
            for band in outcomes:
                if band['min_days'] != next_day or type(band['max_days']) is not int or band['max_days'] < next_day:
                    raise ValueError('Quarterly day bands must cover each possible count once')
                next_day = band['max_days'] + 1
            if next_day != days + 1:
                raise ValueError('Quarterly day bands do not cover the calendar window')
            for d, url in q['reference_days'].items():
                if date.fromisoformat(d) > cutoff.astimezone(zone).date() or not safe_url(url):
                    raise ValueError('Invalid quarterly reference day')
        else:
            raise ValueError('Unknown quarterly outcome type')
    for s in issue['sources'].values():
        if not safe_url(s['url']) and not s['url'].startswith('forecasts.html#fixed-'):
            raise ValueError('Invalid quarterly source link')
    return issue


def content(issue, lang):
    en = lang == 'en'
    def label(cs, english):
        return english if en else cs

    def pct(p):
        value = f'{100*p:g}'
        return value+'%' if en else value.replace('.', ',')+' %'

    def stamp(key):
        raw = issue[key]
        local = datetime.fromisoformat(raw).astimezone(ZoneInfo('Europe/Prague'))
        if en:
            shown = f'{local:%Y-%m-%d, %H:%M} {local.tzname()}'
        else:
            shown = f'{local.day}. {local.month}. {local.year}, {local:%H:%M} ' + ('SELČ' if local.dst() else 'SEČ')
        return f'<time datetime="{escape(raw)}">{shown}</time>'

    def anchor(url, name):
        return f'<a href="{escape(url, quote=True)}">{escape(name)}</a>'

    def outcome_name(item):
        if 'key' in item:
            return {'yes': label('Ano', 'Yes'), 'no': label('Ne', 'No')}[item['key']]
        return f'{item["min_days"]}–{item["max_days"]} ' + label('dní', 'days')

    heading = escape(TITLE[lang])
    sections, rows = [], []
    for q in issue['questions']:
        question = escape(q['question'][lang])
        options = q['outcomes']
        if q['type'] == 'binary':
            short = pct(options[0]['p'])
        else:
            top = max(options, key=lambda x:x['p'])
            short = outcome_name(top) + ' (' + pct(top['p']) + ')'
        rows.append(f'<tr><th scope="row"><a href="#{escape(q["id"])}">{question}</a></th><td><strong>{short}</strong></td></tr>')
        estimates = ' · '.join(f'{outcome_name(o)} <strong>{pct(o["p"])}</strong>' for o in options)
        conf = {'low':label('nízká','low'), 'medium-low':label('střední až nižší','medium-low')}[q['confidence']]
        sources = ' · '.join(anchor(issue['sources'][k]['url'], issue['sources'][k]['label']) for k in q['sources'])
        scenarios = []
        for s in q['scenarios']:
            chances = ' · '.join(f'{outcome_name(o)} {pct(p)}' for o,p in zip(options, s['probabilities']))
            scenarios.append(f'<li>{escape(s["label"][lang])} ({label("váha", "weight")} {pct(s["weight"])}). {chances}.</li>')
        historical = ''
        if q.get('reference_days'):
            days = ' · '.join(anchor(url, d) for d,url in sorted(q['reference_days'].items()))
            historical = f'<details><summary>{label("Ověřené provozní dny před vydáním", "Verified operating days before issue")}</summary><p>{days}</p></details>'
        sections.append(f'''<section id="{escape(q['id'])}"><h2>{question}</h2><p>{estimates}</p>
<p>{label('Důvěra v odhad', 'Confidence in the estimate')} {conf}.</p><p>{escape(q["basis"][lang])}</p>
<details><summary>{label('Jak vznikla pravděpodobnost', 'How we estimated the probability')}</summary><p>{label('Výsledkem je vážený průměr dvou scénářů. Váhy i odhady v obou scénářích jsou analytický úsudek.', 'The estimate is a weighted mean of two scenarios. Their weights and conditional probabilities are judgments.')}</p><ul>{''.join(scenarios)}</ul></details>
<h3>{label('Jak rozhodneme v dubnu', 'How we will resolve this in April')}</h3>
<p>{escape(q['qualifies'][lang])}</p><p>{escape(q['audit'][lang])}</p><p>{escape(q['missing'][lang])}</p>
<p class="note">{sources}</p>{historical}</section>''')
    return f'''<article class="method report quarterly"><h1>{heading}</h1>
<p>{label('První vydání', 'First issue')} · {stamp('issued_at')}<br>{label('Uzávěrka podkladů', 'Evidence cutoff')} · {stamp('source_cutoff')}</p>
<p>{escape(issue['period_note'][lang])}</p><div class="table-wrap"><table><thead><tr><th scope="col">{label("Otázka", "Question")}</th><th scope="col">{label("První odhad", "Initial estimate")}</th></tr></thead><tbody>{''.join(rows)}</tbody></table></div>
{''.join(sections)}<section id="vyhodnoceni"><h2>{label('Dubnové vyhodnocení', 'April adjudication')}</h2>
<p>{label('Uzávěrka pro důkazy a konečný výsledek', 'Deadline for evidence and the final outcome')} · {stamp('review_cutoff')}.</p>
<p>{escape(issue['review_note'][lang])}</p><p>{escape(issue['scoring_note'][lang])}</p>
<p>{anchor(PUBLIC_FILE, label('Původní záznam, odhady a pravidla (JSON)', 'Original issue, probabilities and rules (JSON)'))}</p></section></article>'''
