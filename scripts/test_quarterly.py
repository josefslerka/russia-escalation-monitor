"""Regression checks for the frozen quarterly probabilities and resolution bands."""
from copy import deepcopy
from datetime import datetime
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

    def test_supplement_covers_each_published_topic_once(self):
        source = Path(__file__).resolve().parents[1] / 'russia-escalation'
        original, supplement = quarterly.load_issues(source, self.evidence, self.bundle)
        protocol = json.loads((source / 'forecast-protocol-v2.json').read_text())
        anchor = json.loads((source / supplement['strategic_anchor']).read_text())
        questions = supplement['questions']
        self.assertEqual(len(original['questions']), 3)
        self.assertEqual(len(questions), 19)
        issued = datetime.fromisoformat(supplement['issued_at'])
        self.assertCountEqual([q['id'] for q in protocol['questions'] if datetime.fromisoformat(q['active_from']) <= issued],
                              list(supplement['parent_fixed_topics'].values()) +
                              [topic for q in questions for topic in q['related_fixed']])
        self.assertCountEqual([key.split('_by_')[0] for key in anchor['hypotheses']],
                              [topic for q in questions for topic in q['related_strategic']])
        p = {q['id']: q['outcomes'][0]['p'] for q in original['questions'] + questions}
        for narrower, broader in (
            ('ozbrojeny-utok-pobalti', 'ozbrojeny-utok-nato'),
            ('omezeny-test-pobalti', 'omezeny-test-nato'),
            ('vetsi-konvencni-utok', 'ozbrojeny-utok-nato'),
            ('belorusko-pozemni-vstup', 'belorusko-prima-ucast'),
            ('natlakova-jaderna-demonstrace', 'jaderna-zkouska'),
            ('mobilisation', 'nucena-mobilizacni-vlna'),
            ('fyzicka-sabotaz-eu', 'hybridni-operace-eu'),
            ('hybridni-operace-cesko', 'hybridni-operace-eu'),
        ):
            with self.subTest(narrower=narrower):
                self.assertLessEqual(p[narrower], p[broader])

    def test_supplement_cannot_replace_an_issued_question(self):
        source = Path(__file__).resolve().parents[1] / 'russia-escalation'
        supplement = json.loads((source / quarterly.SUPPLEMENT_FILE).read_text())
        supplement['questions'][0]['id'] = self.issue['questions'][0]['id']
        with TemporaryDirectory() as name:
            folder = Path(name)
            (folder / quarterly.FILE).parent.mkdir()
            (folder / quarterly.FILE).write_text(json.dumps(self.issue))
            (folder / quarterly.SUPPLEMENT_FILE).write_text(json.dumps(supplement))
            with self.assertRaisesRegex(ValueError, 'reuses a published question ID'):
                quarterly.load_issues(folder, self.evidence, self.bundle)
