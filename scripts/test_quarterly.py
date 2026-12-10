"""Regression checks for the frozen quarterly probabilities and resolution bands."""
from copy import deepcopy
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import quarterly


class QuarterlyIssueTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        source = Path(__file__).resolve().parents[1] / 'russia-escalation'
        cls.issue = json.loads((source / quarterly.FILE).read_text())
        cls.evidence = [json.loads(line) for line in (source / 'evidence.jsonl').read_text().splitlines()]
        cls.bundle = {name: [json.loads(line) for line in (source / name).read_text().splitlines()]
                      for name in ('monitoring-runs.jsonl', 'coverage.jsonl')}

    def validate(self, issue):
        with TemporaryDirectory() as name:
            folder = Path(name)
            path = folder / quarterly.FILE
            path.parent.mkdir()
            path.write_text(json.dumps(issue))
            return quarterly.load_issue(folder, self.evidence, self.bundle)

    def test_issue_precedes_all_three_local_calendar_windows(self):
        changed = deepcopy(self.issue)
        changed['issued_at'] = '2026-12-31T23:00:00+01:00'
        with self.assertRaisesRegex(ValueError, 'precede'):
            self.validate(changed)

    def test_day_bins_cannot_skip_or_double_count_a_boundary_day(self):
        for first_day in (9, 11):
            with self.subTest(first_day=first_day):
                changed = deepcopy(self.issue)
                q = next(q for q in changed['questions'] if q['type'] == 'day_bands')
                q['outcomes'][1]['min_days'] = first_day
                with self.assertRaisesRegex(ValueError, 'day bands'):
                    self.validate(changed)

    def test_frozen_percentages_must_match_their_stated_inputs(self):
        changed = deepcopy(self.issue)
        q = changed['questions'][0]
        q['outcomes'][0]['p'] += 0.01
        q['outcomes'][1]['p'] -= 0.01
        with self.assertRaisesRegex(ValueError, 'weighted scenarios'):
            self.validate(changed)
