"""Presentation of saved editions for readers. The reports remain the source of record."""
from datetime import datetime
from html import escape
from itertools import groupby
import json
import re

from signals import COUNTRIES, safe_url


MONTHS = ('ledna', 'února', 'března', 'dubna', 'května', 'června', 'července',
          'srpna', 'září', 'října', 'listopadu', 'prosince')
MONTH_NAMES = ('Leden', 'Únor', 'Březen', 'Duben', 'Květen', 'Červen', 'Červenec',
               'Srpen', 'Září', 'Říjen', 'Listopad', 'Prosinec')
LEVELS = {'GREEN': 'Zelený', 'YELLOW': 'Žlutý', 'ORANGE': 'Oranžový', 'RED': 'Červený'}


def date_text(value):
    dt = datetime.fromisoformat(value)
    return f'{dt.day}. {MONTHS[dt.month - 1]} {dt.year}'


def edition_time(report, lang='cs'):
    dt = datetime.fromisoformat(report['time'])
    summer = dt.utcoffset().total_seconds() == 7200
    if lang == 'en':
        return f'{dt.day} {dt:%B %Y} · {dt:%H:%M} {"CEST" if summer else "CET"}'
    zone = 'SELČ' if summer else 'SEČ'
    return f'{date_text(report["time"])} · {dt:%H:%M} {zone}'


def edition(report, editors, lang='cs'):
    saved = report['judgment'] if lang == 'cs' else report['languages']['en']['judgment']
    copy = editors.get(report['id'], {}).get(lang)
    if copy:
        return copy
    # Extract only a complete sentence. Keep qualifiers and the whole original judgment in the report.
    first = re.split(r'(?<=[.!?])\s+(?=[A-ZÁČĎÉĚÍŇÓŘŠŤÚŮÝŽ])', saved, maxsplit=1)[0]
    if saved and saved != 'Otevřít úplné hodnocení':
        return {'title': first, 'lead': saved[len(first):].strip()}
    title = 'Daily assessment' if lang == 'en' else 'Denní hodnocení'
    return {'title': title, 'lead': ''}


def atlas_data(root, areas):
    # Keep the compact European inset self-contained, including when opened from disk.
    world = json.loads((root / 'site/assets/world-110m.geojson').read_text(), parse_float=lambda s: round(float(s), 2))
    features = []
    for feature in world['features']:
        geom = feature['geometry']
        polygons = geom['coordinates'] if geom['type'] == 'MultiPolygon' else [geom['coordinates']]
        visible = [p for p in polygons if any(-30 < x < 72 and 28 < y < 76 for x, y in p[0])]
        if visible:
            code = feature['properties']['id']
            features.append({'type': 'Feature', 'id': code, 'properties': {'name': COUNTRIES.get(code, '')},
                             'geometry': {'type': 'MultiPolygon', 'coordinates': visible}})
    json_text = json.dumps({'features': features, 'areas': areas}, ensure_ascii=False, separators=(',', ':'))
    # The inline element is data only. Escape anything that could close a script tag in HTML.
    return json_text.replace('<', r'\u003c')


def cover(state, reports, editors, annotations, root, trend_label):
    latest = reports[0]
    copy = edition(latest, editors)
    href = f'reports/{latest["id"]}.html'
    english = (f'<a class="reader-english" lang="en" hreflang="en" href="reports/{latest["id"]}.en.html">Read in English</a>'
               if 'en' in latest['languages'] else '')
    areas = sorted({a for ident in state.get('new_evidence_ids', []) for a in annotations['entries'].get(ident, {}).get('areas', [])
                    if a in COUNTRIES})
    country_names = ', '.join(sorted(COUNTRIES[a] for a in areas))
    accessible = 'Země v nových podkladech. ' + (country_names or 'Bez přiřazených zemí.')
    level = state['overall_level']
    reason = copy.get('level_reason', state['overall_level_basis'])
    lead = f'<p class="cover-lead">{escape(copy["lead"])}</p>' if copy.get('lead') else ''
    return f'''<section class="reader-cover" aria-labelledby="edition-title">
<div class="cover-story"><div class="edition-line"><span class="edition-kind">Denní zpráva</span><time datetime="{latest["time"]}">{edition_time(latest)}</time></div>
<h1 id="edition-title" class="{'long-headline' if len(copy['title']) > 100 else 'edition-headline'}">{escape(copy["title"])}</h1>{lead}
<div class="cover-actions"><a class="reader-primary" href="{href}">Číst denní zprávu <span aria-hidden="true">→</span></a>{english}</div></div>
<figure class="edition-map"><div class="inset-heading">Evropský výřez</div>
<canvas data-edition-map role="img" aria-label="{escape(accessible, quote=True)}" width="520" height="290">{escape(accessible)}</canvas>
<script type="application/json" id="edition-atlas">{atlas_data(root, areas)}</script><noscript><p>{escape(accessible)}</p></noscript>
<figcaption><span><i aria-hidden="true"></i> Země v nových podkladech</span><a href="signals.html">Otevřít mapu <span aria-hidden="true">↗</span></a></figcaption></figure></section>
<p class="freshness" data-assessment-time="{escape(state['assessment_time'])}" hidden></p>
<aside class="edition-status" aria-label="Celkové hodnocení"><div><span class="level-dot {level.lower()}" aria-hidden="true"></span><strong>{LEVELS[level]} stupeň</strong><span class="status-trend">{escape(trend_label)}</span></div>
<p>{escape(reason)}</p><a href="methodology.html#section-3">Význam stupně <span aria-hidden="true">↗</span></a></aside>'''


def issue_card(report, editors, archive=False):
    copy = edition(report, editors)
    href = f'reports/{report["id"]}.html'
    lead = f'<p>{escape(copy["lead"])}</p>' if copy.get('lead') else ''
    topic = f'<span class="issue-topic">{escape(copy["topic"])}</span>' if copy.get('topic') else ''
    date_label = date_text(report["time"])
    if archive:
        _, clock = edition_time(report).split(' · ')
        date_label += f' <span class="issue-clock">{clock}</span>'
    time = f'<time datetime="{report["time"]}">{date_label}</time>'
    search = ''
    english = ''
    if archive:
        dt = datetime.fromisoformat(report['time'])
        search = (f' data-archive-item data-search-text="{escape(report["judgment"], quote=True)} '
                  f'{report["id"][:10]} {dt.day}. {dt.month}."')
        if 'en' in report['languages']:
            english = f'<a class="archive-english" href="reports/{report["id"]}.en.html" lang="en" hreflang="en">English</a>'
    return f'''<article class="issue-card"{search}><div class="issue-meta">{time}{topic}{english}</div>
<div class="issue-copy"><h3><a href="{href}">{escape(copy["title"])}</a></h3>{lead}</div><span class="issue-arrow" aria-hidden="true">↗</span></article>'''


def recent_editions(reports, editors):
    cards = ''.join(issue_card(r, editors) for r in reports[1:4])
    if not cards:
        return ''
    return f'''<section class="recent-editions"><div class="reader-section-heading"><h2>Předchozí vydání</h2>
<a href="archive.html">Archiv zpráv <span aria-hidden="true">→</span></a></div><div class="edition-grid">{cards}</div></section>'''


def archive(reports, editors):
    options, sections = [], []
    for month, group in groupby(reports, key=lambda r: r['time'][:7]):
        year, number = month.split('-')
        label = f'{MONTH_NAMES[int(number) - 1]} {year}'
        options.append(f'<option value="{month}">{label}</option>')
        cards = ''.join(issue_card(r, editors, archive=True) for r in group)
        sections.append(f'<section class="archive-month" data-month="{month}"><h2>{label}</h2><div>{cards}</div></section>')
    return f'''<header class="archive-intro"><h1>Archiv zpráv</h1><p>Denní hodnocení od {date_text(reports[-1]['time'])}. Každé vydání zachycuje, co jsme věděli v den jeho uzávěrky.</p></header>
<div class="archive-filters"><label>Hledat ve zprávách<input type="search" data-archive-search placeholder="Téma, země nebo datum"></label>
<label>Měsíc vydání<select data-archive-month><option value="">Všechny měsíce</option>{''.join(options)}</select></label>
<output data-archive-count aria-live="polite">{len(reports)} zpráv</output></div>
<p data-archive-empty hidden>Tomuto výběru žádná zpráva neodpovídá. <button class="filter-reset" type="button" data-archive-reset>Zrušit filtry</button></p>
<div class="archive-editions">{''.join(sections)}</div>'''


def report_heading(report, editors, lang, original_text, archived):
    en = lang == 'en'
    copy = edition(report, editors, lang)
    label = ('Archived edition' if archived else 'Daily report') if en else ('Archivní vydání' if archived else 'Denní zpráva')
    brief = []
    for item in copy.get('brief', []):
        source_label, url = item['source']
        if not safe_url(url) or url not in original_text:
            raise ValueError(f'Editorial summary must cite a source in the saved report: {report["id"]}')
        brief.append(f'<div><h3>{escape(item["label"])}</h3><p>{escape(item["text"])}</p>'
                     f'<a href="{escape(url, quote=True)}" rel="noopener noreferrer">{escape(source_label)} ↗</a></div>')
    highlights = ('<section class="report-brief"><h2>' + ('In brief' if en else 'Zpráva v kostce') + '</h2><div>' + ''.join(brief) + '</div></section>') if brief else ''
    lead = f'<p class="report-lead">{escape(copy["lead"])}</p>' if copy.get('lead') else ''
    return f'''<header class="report-intro"><a class="back-link" href="../archive.html">← {"Report archive (Czech)" if en else "Archiv zpráv"}</a>
<div class="edition-line"><span class="edition-kind">{label}</span><time datetime="{report["time"]}">{edition_time(report, lang)}</time></div>
<h1 class="{'long-headline' if len(copy['title']) > 100 else 'edition-headline'}">{escape(copy["title"])}</h1>{lead}</header>{highlights}'''
