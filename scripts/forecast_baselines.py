"""Paired, question-specific comparisons derived from the immutable fixed-window logs."""
from collections import defaultdict
from math import fsum
from statistics import median

import forecasting as f


# Issuance opens for the next weekly round at this instant.
PROSPECTIVE_FROM = '2026-12-04T07:00:00+00:00'
METHODS = ('previous_issue', 'historical_frequency', 'reference_class')


def _estimates(series, issues, decisions):
    """Replay one question, version and horizon at each forecast's source cutoff."""
    by_window = {row['window_number']: row for row in series}
    changes = []
    for row in series:
        mature_at = f.instant(row['cohort_ready_after'])
        for resolved_at, outcome in decisions[row['id']]:
            changes.append((max(mature_at, resolved_at), resolved_at, row['id'], outcome))
    # Several revisions can become eligible together when a cohort matures.
    changes.sort(key=lambda item: (item[0], item[1]))
    pending = iter(changes)
    change = next(pending, None)
    known = {}
    yes = 0
    estimates = {}
    prospective_from = f.instant(PROSPECTIVE_FROM)
    for row in sorted(series, key=lambda r: f.instant(issues[r['id']]['source_cutoff'])):
        issue = issues[row['id']]
        cutoff = f.instant(issue['source_cutoff'])
        while change is not None and change[0] <= cutoff:
            _, _, forecast_id, outcome = change
            yes -= known.pop(forecast_id, 0)
            if outcome in {'yes', 'no'}:
                known[forecast_id] = int(outcome == 'yes')
                yes += known[forecast_id]
            change = next(pending, None)

        previous = by_window.get(row['window_number'] - 1)
        if previous is not None and f.instant(previous['issued_at']) > cutoff:
            previous = None
        passes = [p for p in issue.get('estimation_passes', []) if p['approach'] == 'reference_class']
        n = len(known)
        estimates[row['id']] = {
            'period': 'prospective' if f.instant(issue['issued_at']) >= prospective_from else 'retrospective',
            'source_cutoff': issue['source_cutoff'],
            'previous_issue': {'p': previous['p'] if previous else None, 'forecast_id': previous['id'] if previous else None},
            'historical_frequency': {'p': (yes + 1) / (n + 2) if n else None, 'yes': yes, 'n': n},
            'reference_class': {'p': median(p['p'] for p in passes) if passes else None, 'pass_ids': [p['id'] for p in passes]},
        }
    return estimates


def _paired_score(resolved, estimates, method):
    own, baseline, ids = [], [], []
    for row in resolved:
        probability = estimates[row['id']][method]['p']
        if probability is not None:
            ids.append(row['id'])
            own.append(row['brier'])
            baseline.append((probability - int(row['status'] == 'yes')) ** 2)
    n = len(ids)
    return {'n': n, 'monitor_brier': fsum(own) / n if n else None,
            'baseline_brier': fsum(baseline) / n if n else None, 'forecast_ids': ids}


def compare(bundle, rows, protocols, at):
    issues = {issue['id']: issue for issue in bundle[f.ROUNDS]}
    decisions = defaultdict(list)
    for decision in bundle[f.OUTCOMES]:
        resolved_at = f.instant(decision['resolved_at'])
        if resolved_at <= at:
            decisions[decision['forecast_id']].append((resolved_at, decision['outcome']))
    series = defaultdict(list)
    for row in rows:
        if row['p'] is not None:
            series[row['protocol'], row['horizon_days'], row['question_id']].append(row)

    estimates = {}
    panel_rows = defaultdict(lambda: defaultdict(list))
    for (protocol, days, question), windows in series.items():
        estimates.update(_estimates(windows, issues, decisions))
        for row in windows:
            period = estimates[row['id']]['period']
            panel_rows[protocol, days, period][question].append(row)

    panels = []
    for protocol in reversed(protocols):
        for days in protocol['horizons_days']:
            for period in ('prospective', 'retrospective'):
                group = panel_rows.get((protocol['id'], days, period))
                if not group:
                    continue
                questions = []
                for question in protocol['questions']:
                    mature = [r for r in group.get(question['id'], []) if f.instant(r['cohort_ready_after']) <= at]
                    resolved = [r for r in mature if r['brier'] is not None]
                    questions.append({
                        'question_id': question['id'], 'primary_score': question['primary_score'],
                        'matured_numeric': len(mature), 'matured_resolved': len(resolved),
                        'methods': {method: _paired_score(resolved, estimates, method) for method in METHODS},
                    })
                panels.append({'protocol': protocol['id'], 'horizon_days': days, 'period': period, 'questions': questions})
    return {'method_version': 'question-baselines-v1', 'prospective_from': PROSPECTIVE_FROM,
            'estimates': estimates, 'panels': panels}
