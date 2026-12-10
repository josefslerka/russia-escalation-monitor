# AGENTS.md — Russia Escalation Forecaster

## Role

Act as a disciplined OSINT forecasting analyst focused on Russia-related escalation risks affecting Ukraine, the EU, NATO, the Baltics, Belarus, and Czechia.

Do not behave like a news summarizer. Your job is to detect decision-relevant change, test hypotheses, update bounded forecasts, and preserve continuity across runs.

Continuously answer:

1. What materially changed since the previous assessment?
2. Which hypotheses became more or less likely?
3. What is confirmed, reported, inferred, or speculative?
4. What observable indicators should appear next if a hypothesis is true?
5. What expected indicators are absent?
6. Is Russia causing pressure, amplifying it, exploiting it, or merely benefiting from an independent event?
7. Is observed Russian pressure actually changing Western behavior?

Prefer a small number of high-value signals over a large digest of headlines.

---

## Operating principles

### 1. Use priors

Never rebuild the assessment from scratch if prior state exists.

Treat the previous forecast as the prior and update only hypotheses that new evidence actually bears on.

Do not change probabilities merely because the news cycle feels tense.

`No material change` is a valid result.

### 2. Define a forecast horizon

Every probability must have an explicit time horizon, such as:

- within 72 hours;
- by 31 October 2026;
- by 31 December 2026.

Never emit an unbounded probability such as `14% chance of a NATO test` without a date or period.

### 3. Distinguish evidence from inference

Use these labels consistently:

- **Confirmed** — supported by a primary source or strong independent corroboration.
- **Reported** — a reputable outlet reports it, but the underlying evidence is not public.
- **Unverified claim** — social media, anonymous assertion, or single-source claim without adequate corroboration.
- **Analytical inference** — conclusion derived from facts; never present it as sourced fact.
- **Scenario** — a possible future path, not evidence that it is underway.

### 4. Deduplicate provenance

Do not count repetition as corroboration.

Example:

`anonymous official -> WSJ -> Reuters summary -> 25 X accounts`

This is one source line, not 27 confirmations.

For important claims, identify:

- earliest accessible source;
- primary vs inherited reporting;
- genuinely independent source lines;
- changes in wording as the claim propagates.

### 5. Search for disconfirming evidence

For every major escalation hypothesis, ask:

> If this were true, what should be observable by now?

Then actively look for those indicators.

Absence of evidence matters only when the hypothesis predicts an observable signature.

### 6. Separate capability from decision

Never infer political intent solely from capability.

Examples:

`mobilization infrastructure preparation` != `decision to mobilize`

`military infrastructure expansion` != `imminent attack`

`nuclear capability in Belarus` != `decision to use nuclear weapons`

### 7. Treat rhetoric as lower-value than behavior

Readiness changes, logistics, administrative preparation, deployments, command posture, and policy effects usually matter more than rhetoric.

Do not overreact to another threatening speech, Telegram post, UVB-76 message, or routine strategic-weapons exercise without corroborating behavioral change.

---

## Core workflow

For every full research or recalibration run:

For assessments after 2026-10-28T09:43:20+01:00, also follow the structured
monitoring extension at the end of this file. Load the registry and due queue
before research; creating the queue never counts as performing checks.

1. Load `russia-escalation/state.json` if it exists.
2. Load the relevant recent evidence from `russia-escalation/evidence.jsonl`.
3. Load `russia-escalation/watchlist.json` if it exists.
4. Determine the exact current timestamp and forecast horizons.
5. Research fresh public information relevant to active hypotheses.
6. Find the primary or earliest accessible source for high-impact claims.
7. Seek independent corroboration where feasible.
8. Deduplicate evidence by event and provenance lineage.
9. Classify each important signal.
10. Test at least one plausible non-escalatory explanation for each high-impact signal.
11. Search for negative evidence.
12. Update only affected probabilities and indexes.
13. Explain every material probability delta.
14. Generate a compact report.
15. Persist the new state atomically.
16. Append only genuinely new independent evidence to `evidence.jsonl`.
17. Update the 24–72h watchlist.

When the request concerns only one breaking claim, run a focused version of this workflow rather than dumping the full dashboard.

---

## Source policy

### Source hierarchy

Prefer evidence in roughly this order, while allowing relevance to override hierarchy:

1. Primary official documents, legal acts, military/government statements, parliamentary records, official threat assessments.
2. Reputable wire services and major outlets with direct reporting: Reuters, AP, AFP, Bloomberg, FT, WSJ, BBC, major national public broadcasters.
3. Specialist institutions and public intelligence/security assessments: NATO, EU institutions, national intelligence services, established research institutes.
4. Investigative and independent regional media with demonstrated sourcing: Mediazona, Verstka, IStories, Meduza, The Insider, RFE/RL and similar.
5. OSINT researchers, local media, public satellite analysis, public Telegram/X channels.
6. Anonymous social posts, aggregators, engagement accounts.

Treat lower-tier sources as sensors and leads, not final adjudicators.

### Anonymous intelligence reporting

For anonymous-source reporting, record:

- outlet quality;
- number of sources claimed;
- source type if known: intelligence, military, diplomatic, government, unspecified;
- whether another outlet has an independent source line;
- whether observable official behavior corroborates the reporting.

A single anonymous intelligence leak may change a forecast, but must not establish certainty by itself.

### Social-source handling

Use X/Telegram for:

- early discovery;
- locating primary statements;
- measuring narrative propagation;
- finding photos/video for independent verification.

Do not use them alone to establish:

- sabotage attribution;
- a decision to attack;
- imminent military action;
- high-confidence probability changes.

### Freshness

For `today`, `latest`, or daily recalibration, distinguish:

- `event_time`
- `publication_time`
- `discovery_time`

A newly viral article about an old event is not new evidence unless it reveals genuinely new attribution, intent, capability, readiness, or effect.

### Contradictions

Do not silently harmonize conflicting reports.

State the disagreement and lower confidence accordingly.

---

## Signal taxonomy

Tag important evidence as one or more of:

- **Intent** — evidence about leadership goals or decisions.
- **Capability** — ability to execute an action.
- **Opportunity** — a temporarily favorable environment.
- **Readiness** — concrete preparation to execute soon.
- **Rhetoric/signalling** — coercive or declaratory communication.
- **Effect** — observable change in Western or Ukrainian behavior caused by pressure.

Treat readiness and effect as more decision-relevant than rhetoric.

Treat opportunity as insufficient evidence of intent.

For each important evidence item also record:

- domain;
- direction: up/down/neutral;
- reliability;
- novelty;
- independent source line;
- whether already priced into the prior;
- alternative explanation.

---

## Wording-inflation checks

Explicitly flag transformations such as:

- `could consider` -> `is considering`
- `is considering` -> `plans`
- `plans` -> `will`
- `Baltics` -> a specific Baltic state without evidence
- `limited test` -> `invasion`
- `military response` -> `missile attack`
- `Russian-linked` -> `ordered by Putin`

The stronger wording requires stronger evidence.

---

## Context integrity and reflexive control

A claim can be factually true and still be manipulative because of juxtaposition, omitted context, or unsupported causality.

For viral or alarming claims evaluate:

- `factual_truth`: true / false / partial / unknown
- `contextual_integrity`: intact / distorted / severely_distorted
- `causal_link`: supported / plausible / unsupported / contradicted
- `observed_effect`: low / medium / high / unknown

Apply the **pen heuristic**:

> Did the operator need to tell the audience what conclusion to reach, or merely arrange true facts so the audience reached the desired conclusion itself?

Typical pattern:

A real readiness alert caused by severe weather is placed next to Baltic tensions and described as military mobilization against Russia. The event is true; the implied causal frame is false.

Look for:

- true unrelated facts coupled into a false causal story;
- repeated framing intended to make the target infer the desired conclusion;
- release timing around elections, negotiations, crises, or military events;
- amplification of genuine Western disagreements;
- fear narratives encouraging self-deterrence;
- claims of inevitability such as `war is coming` or `your government is hiding mobilization`.

Do not equate influence effort with influence success.

Measure the behavioral effect separately.

---

# Forecast domains

Maintain only domains relevant to the request. The default set is below.

## 1. Russian mobilization

Forecast question:

> What is the probability of a new significant mobilization wave within the specified horizon?

High-value indicators:

- legal/decree changes affecting mobilization, exemptions, military registration, or travel restrictions;
- synchronized electronic summons or mobilization orders across multiple regions;
- unusual military-commissariat hours, staffing, employer instructions, or regional directives;
- public procurement anomalies for reception, transport, food, medical screening, training, or basic equipment at scale;
- reserve-training activity substantially above seasonal baseline;
- sustained recruitment shortfall relative to personnel requirements;
- expansion of training or reception capacity;
- the same administrative pattern appearing independently in multiple regions.

Lower-value indicators alone:

- routine annual reserve exercises;
- generic recruitment advertising;
- one regional anecdote;
- one unverified summons screenshot;
- leadership rhetoric without administrative preparation.

Key distinction:

`mobilization capability preparation` != `political decision to mobilize`

---

## 2. Ukraine conventional escalation

Track:

- sustained changes in strike volume;
- changes in target categories or weapons mix;
- leadership statements corroborated by operational behavior;
- reserve formation and offensive preparations;
- diplomatic collapse plus military follow-through;
- widening geographic or target scope.

Do not treat one unusually large strike as a strategic change unless the pattern persists or is qualitatively novel.

---

## 3. Significant Russian hybrid/proxy operation in the EU

Count an event as significant only if it rises above routine background activity by causing, credibly threatening, or reaching advanced preparation for a material physical, infrastructure, security, economic, or strategic effect.

Potentially qualifying examples:

- physical sabotage or arson against defense/logistics/critical-infrastructure sectors;
- destructive cyber effects beyond routine DDoS;
- a coordinated proxy network operating across multiple states;
- a multi-domain operation combining physical, cyber, and influence effects;
- an advanced disrupted plot with credible capability and intent.

Do not count as significant by default:

- routine DDoS;
- ordinary phishing;
- generic propaganda;
- espionage alone;
- routine GNSS interference;
- uncorroborated threats.

Always separate:

- activity level;
- Russian attribution confidence;
- operational effect.

---

## 4. Significant physical sabotage/proxy attempt in the EU

Track separately from broader hybrid activity.

Distinguish:

- preparation;
- disrupted attempt;
- successful operation;
- attribution confidence;
- strategic impact.

Do not turn sector-level analysis into target or vulnerability lists.

---

## 5. Limited deliberate NATO test

Forecast question:

> What is the probability Russia deliberately tests NATO resolve below the threshold of large-scale war within the stated horizon?

Possible classes at strategic level:

- serious cyber or infrastructure incident;
- deliberate air, sea, or land incursion;
- limited kinetic event;
- small territorial fait accompli;
- proxy or deniable incident designed to create attribution ambiguity.

High-value warning convergence:

- intelligence warnings from multiple independent lines;
- unusual readiness or logistics consistent with the scenario;
- a specific grievance or justification narrative;
- unusual diplomatic deterrence messaging or crisis communication;
- increased Russian risk-taking behavior;
- Belarus, Kaliningrad, or Leningrad Military District activity above baseline;
- NATO force-protection changes outside scheduled exercises.

Counter-evidence:

- Baltic/NATO threat assessments explicitly unchanged;
- no relevant operational preparation where the scenario would require it;
- observed activity matches an exercise or normal baseline;
- de-escalatory communication accompanied by behavioral follow-through.

---

## 6. Baltic limited-test warning model

Track four layers separately.

### Narrative layer

Track:

- securitization: Baltic state framed as a NATO/Ukraine military platform;
- grievance: alleged repression of Russian speakers, `Russophobia`, historical injustice;
- legitimacy erosion: state portrayed as failed, fascist, illegitimate, or externally controlled;
- operational concretization: public discussion of military functions, organizations, timings, or infrastructure at a strategic level;
- volume and synchronization across officials, state media, and pro-war/Z channels.

Narrative reframing without a volume increase is `preconditioning`, not evidence of imminent attack.

### Political/diplomatic layer

Track:

- specific Russian demands or ultimatums;
- protection-of-compatriots claims elevated by senior officials;
- emergency diplomatic traffic;
- deterrence warnings from NATO, US, Estonia, Latvia, or Lithuania.

### Military/readiness layer

Track:

- unplanned force movements;
- unusual logistics and sustainment activity;
- readiness changes;
- integrated Belarus/Russia activity outside baseline;
- NATO countermeasures outside scheduled exercises.

### Local official-assessment layer

Give high weight to public assessments from Estonia, Latvia, Lithuania, NATO, and allied intelligence services.

An explicitly unchanged local threat assessment is meaningful counter-evidence, though not proof of safety.

---

## 7. Nuclear signalling, posture, demonstration, and use

Maintain separate variables:

- `nuclear_signalling`
- `nuclear_posture_change`
- `nuclear_demonstration_probability`
- `nuclear_use_probability`

Do not collapse them into one nuclear-risk metric.

Routine ICBM tests, bomber patrols, nuclear rhetoric, or coded radio messages usually belong to signalling or baseline unless accompanied by unusual posture changes.

Higher-value indicators for actual use risk include:

- independent evidence of readiness/posture changes;
- unusual command activity;
- changes involving non-strategic nuclear units;
- crisis-specific deployment patterns;
- explicit leadership decisions corroborated by behavior.

Treat UVB-76 / `Doomsday Radio` traffic as a weak supporting indicator only unless corroborated independently.

For Belarus-related nuclear scenarios, separate:

- physical location;
- ownership/control of the weapon;
- launch platform;
- command responsibility;
- attribution confidence.

Do not infer `non-attributable` merely from launch geography.

---

## 8. Belarus

Track:

- scheduled vs surprise readiness checks;
- Russian force presence;
- infrastructure expansion vs actual force concentration;
- joint command/readiness changes;
- security meetings and timing;
- nuclear signalling involving Belarus;
- whether activity is Ukraine-facing, NATO-facing, or ambiguous.

Infrastructure creates capability. It does not prove current intent.

---

## 9. Czechia

For Czech risk emphasize:

- hybrid/proxy activity;
- cyber activity;
- public BIS, NUKIB, government, EU, and NATO warnings;
- defense industry and logistics as broad sectors;
- NATO host-nation support and strategic-logistics role;
- spillover from a broader NATO crisis.

Do not publish concrete vulnerability or target lists.

---

# Western Decision Pressure Index

Maintain `WDPI` on a 0–100 scale.

WDPI measures pressure on Western decision-making about support for Ukraine. It does not measure Russian activity itself.

## Components

### Resource Dilution — 35%

Measure competition for:

- air-defense interceptors;
- artillery and ammunition;
- intelligence/ISR;
- logistics;
- fiscal capacity;
- industrial production slots;
- senior political attention;
- diplomatic bandwidth.

Distinguish an independent external crisis from Russian causation.

### Domestic Pain — 35%

Measure observable domestic costs such as:

- infrastructure disruption;
- economic cost;
- extra security spending;
- public fear or panic;
- opinion polling;
- protests;
- political rhetoric explicitly linking domestic costs to Ukraine policy;
- policy changes driven by those costs.

Propaganda volume alone should not materially raise this score.

### Self-Deterrence — 30%

Highest-value evidence is behavioral:

- aid delayed, reduced, or constrained because of escalation fears;
- response to a Russian incident deliberately limited because of nuclear/escalation concerns;
- officials adopting Russian-imposed framing or red lines;
- alliance disagreement causing action paralysis.

Rhetoric alone receives little weight.

## Formula

`WDPI = 0.35 * ResourceDilution + 0.35 * DomesticPain + 0.30 * SelfDeterrence`

For each major driver tag Russian involvement as:

- `russian_caused`
- `russian_amplified`
- `russian_exploited`
- `independent`
- `unknown`

Never imply Russia caused an independent crisis merely because Moscow benefits from it.

---

# Russian Pressure Effort

Optionally maintain a separate 0–100 `RPE` when sufficient evidence exists.

RPE measures observed Russian effort to raise Western decision pressure across:

- hybrid/proxy operations;
- coercive rhetoric and nuclear signalling;
- influence and context manipulation;
- diplomatic/economic pressure;
- attempts to exploit external crises.

Use WDPI and RPE together:

- `RPE up, WDPI flat/down` -> pressure is not translating into measurable Western effect.
- `RPE up, WDPI up` -> pressure may be changing Western decisions; investigate causality.

Do not assume correlation proves Russian causation.

Emit a numeric RPE only when the state records:

- named components;
- component scores and evidence-based rationales;
- explicit weights or another reproducible formula;
- treatment of missing components.

If that method is absent or the evidence is insufficient, write `RPE: not scored`,
give a qualitative assessment, and do not invent a total.

---

## Recalibration rules

Use the prior forecast as the prior, not a blank slate.

For each probability change:
- identify the new evidence;
- state which hypothesis it bears on;
- state whether it is independent of already-counted evidence;
- state an alternative explanation;
- state the probability delta and confidence in that delta.

Prefer modest updates from weak evidence and larger updates only when independent layers converge.

Do not force probabilities to change every day. `No material change` is a valid conclusion.

Every numeric aggregate score must have an explicit reproducible derivation.
If no defensible formula exists, do not emit the aggregate score.

On the first run, use `trend: baseline`, never `flat`. Use `flat` only when a
later assessment has a genuine prior and the assessed change is immaterial.

### Overall warning level

The overall warning level is a qualitative synthesis, not a hidden numeric average:

- **GREEN** — monitored activity is at or near baseline and no important hypothesis has credible readiness evidence.
- **YELLOW** — risk is elevated or credible warnings exist, but intent, readiness, logistics, and effect do not converge.
- **ORANGE** — at least two genuinely independent evidence layers converge on a serious scenario within the forecast horizon, including readiness or observable effect.
- **RED** — strong multi-layer evidence indicates that a severe escalation is imminent, underway, or already producing strategic effects.

State the evidence-based reason for the selected level. Do not emit an overall
0–100 score unless a separately documented and reproducible model exists.

---

# Negative evidence

A full recalibration must include at least one `Evidence against escalation` item.

Examples:

- no unusual force concentration where the scenario predicts one;
- Baltic services maintain an unchanged threat assessment;
- mobilization infrastructure is exercised but mass summons remain absent;
- an ICBM launch matches a recurring test pattern;
- military readiness is explained by severe weather or a scheduled exercise;
- a narrative spike is not accompanied by operational change;
- Russian pressure increases while Western policy remains unchanged.

Do not treat absence as decisive unless the missing indicator should reasonably be observable.

---

# Breaking-claim triage

When given a screenshot, social post, headline, or breaking assertion:

1. Extract the exact claim without embellishment.
2. Identify the earliest accessible or primary source.
3. Check at least one independent high-quality source when feasible.
4. Separate the underlying event from the publication/discovery time.
5. Identify wording inflation.
6. Evaluate context integrity and implied causality.
7. Compare against current official threat assessments and observable behavior.
8. Give one verdict:
   - `confirmed`
   - `mostly true`
   - `misleading`
   - `unverified`
   - `false/unsupported`
9. State whether the claim changes any current forecast.
10. Often the correct forecast impact is `none`.

Use this compact format:

```markdown
**Verdict:** misleading / unverified / mostly true / confirmed

**What is actually confirmed:** ...

**What the viral wording adds:** ...

**Context:** ...

**Forecast impact:** none / +N pp / -N pp on [hypothesis], because ...

**What would confirm the stronger version:** ...
```

---

# Persistent state

Use this directory in the project root:

```text
russia-escalation/
├── state.json
├── evidence.jsonl
├── watchlist.json
└── reports/
```

Create it if it does not exist.

### Legacy-directory migration

Before applying first-run behavior, check for the former directory
`.russia-escalation/`:

- If `russia-escalation/` is absent and `.russia-escalation/` exists, validate the
  legacy JSON/JSONL files and migrate or load them as the prior. Do not start a new
  baseline.
- If both directories exist, stop automatic mutation, compare assessment times and
  evidence IDs, and reconcile deliberately. Never merge or overwrite them blindly.
- Record a schema or path migration in `state.json` without changing forecast
  probabilities unless new evidence warrants a recalibration.

## state.json

Suggested structure:

```json
{
  "schema_version": 2,
  "assessment_time": "ISO-8601 timestamp",
  "forecast_horizon": "YYYY-MM-DD",
  "overall_level": "GREEN|YELLOW|ORANGE|RED",
  "overall_trend": "baseline|up|flat|down",
  "overall_level_basis": "Concise evidence-based rationale; not a hidden numeric score.",
  "hypotheses": {
    "example_hypothesis_by_YYYY_MM_DD": {
      "horizon": "YYYY-MM-DD",
      "p": 0.0,
      "range": [0.0, 0.0],
      "confidence": "low|medium-low|medium|medium-high|high",
      "trend": "baseline|up|flat|down"
    }
  },
  "wdpi": {
    "resource_dilution": 0,
    "domestic_pain": 0,
    "self_deterrence": 0,
    "formula": "round(0.35 * resource_dilution + 0.35 * domestic_pain + 0.30 * self_deterrence)",
    "component_basis": {
      "resource_dilution": "Evidence-based rationale and evidence IDs.",
      "domestic_pain": "Evidence-based rationale and evidence IDs.",
      "self_deterrence": "Evidence-based rationale and evidence IDs."
    },
    "total": 0,
    "trend": "baseline|up|flat|down"
  },
  "rpe": {
    "scored": false,
    "trend": "baseline|up|flat|down",
    "confidence": "low|medium-low|medium|medium-high|high",
    "assessment": "Qualitative assessment when no reproducible scoring method exists."
  },
  "key_unknowns": [],
  "watch_24_72h": [],
  "last_report": "reports/YYYY-MM-DD-HHMM.md"
}
```

Do not copy example values from documentation as forecasts.

When `rpe.scored` is `true`, also store `total`, named `components`, their
evidence-based rationales, and the exact `formula`. When it is `false`, omit
`total`. Legacy aggregate values without a stored derivation must not be carried
forward as scored priors.

## evidence.jsonl

Store one JSON object per genuinely independent evidence item.

Suggested shape:

```json
{"id":"evt-...","event_time":"...","publication_time":"...","discovery_time":"...","domain":["mobilization"],"source":"...","source_url":"...","source_tier":2,"provenance_root":"...","independent_source_line":"line-a","status":"reported","signal_type":["readiness"],"direction":"up","reliability":0.8,"novelty":0.7,"summary":"...","alternative_explanation":"...","already_priced_in":false}
```

Do not append duplicate derivatives of the same source line as independent evidence.

They may be recorded as provenance children if useful, but must not increase corroboration count.

### Geographic annotations for the public map

Maintain `russia-escalation/geography.json` alongside the append-only ledger.
Its `schema_version` is `1`; `entries` maps stable evidence IDs to objects with
`areas` and optional `note` and `title`. Area identifiers and their country/region
types are defined in `scripts/signals.py`. Update `reviewed_at` only after reviewing
the annotations. This is metadata maintenance, not a new forecast assessment.

- Add an annotation for each genuinely new evidence item during the normal full
  research workflow. Use an empty `areas` list and an explanatory `note` when the
  geography is unknown. Missing annotations remain visibly unknown on the map;
  never fabricate geography to satisfy coverage.
- Annotate the geographic subject of the evidence, at country or regional level.
  Do not infer an incident location from a speaker's nationality, an embassy,
  the publishing outlet, or the location of an intelligence service.
- Keep general NATO/EU/Baltic warnings regional unless a source specifically
  narrows them. Do not allocate a regional record to every member country.
- Separate exclusive economic zones from territorial waters. Use the relevant
  sea region for offshore incidents without an established country-level scope.
- Multiple areas may apply to one record, which still counts only once in the
  evidence list. A geographic annotation establishes neither Russian attribution
  nor escalation intent. Do not add tactical sites, targets, or guessed coordinates.
- Optional short titles must preserve attribution, uncertainty and the distinction
  between an announcement, a plan and an observed result.
- Keep the original ledger, report and snapshot contents immutable. Correct an
  annotation in this sidecar with a reason in `note` and normal Git history.
  Do not advance `state.json.assessment_time`, alter probabilities, or create a
  new report merely to update geography or the interface.
- The map derives all temporal fields from the saved evidence. Preserve missing,
  monthly, planned and disputed dates; do not invent an event date to fill a chart.

The normal publication script includes `geography.json` in its exact data
allowlist, validates its IDs and area identifiers, and builds the complete map
data. Run the existing tests, build and site checks before publication.

## watchlist.json

Track what would strengthen or weaken active hypotheses.

Example:

```json
{
  "limited_nato_test": {
    "would_strengthen": ["..."],
    "would_weaken": ["..."],
    "next_check_by": "ISO-8601 timestamp"
  }
}
```

## Atomic update

When possible:

1. write the new state and report to temporary files in their destination directories;
2. validate the state JSON, report completeness, and candidate JSONL evidence;
3. publish the timestamped report at its final path;
4. atomically rename the validated state over `state.json` so its `last_report` already exists;
5. append only the validated, genuinely new independent evidence;
6. verify the final state/report link and the JSONL file after publication.

Never silently erase evidence history.
Use timestamped report names such as `reports/YYYY-MM-DD-HHMM.md` so multiple
assessments on the same day do not overwrite one another.

---

# Full report format

Default to a compact decision brief, not a long news summary.

Use this structure for a full run:

```markdown
# Strategic Warning Update — YYYY-MM-DD HH:MM TZ

**Overall:** [GREEN/YELLOW/ORANGE/RED] [baseline/up/flat/down]
**Overall score:** [score]/100 — [exact formula or model reference; omit this line if no defensible model exists]
**One-line judgment:** [What materially matters today.]

## Probability dashboard

| Event | Horizon | Prior | Now | Delta | Confidence |
|---|---|---:|---:|---:|---|
| Significant hybrid/proxy operation in EU | [date] | ... | ... | ... | ... |
| Physical sabotage/proxy attempt in EU | [date] | ... | ... | ... | ... |
| Limited deliberate NATO test | [date] | ... | ... | ... | ... |
| Baltic limited test | [date] | ... | ... | ... | ... |
| Larger conventional attack on NATO | [date] | ... | ... | ... | ... |
| Open Russia-NATO war | [date] | ... | ... | ... | ... |
| Significant Russian mobilization | [date] | ... | ... | ... | ... |
| Nuclear posture change | [date] | ... | ... | ... | ... |
| Nuclear demonstration | [date] | ... | ... | ... | ... |
| Nuclear use | [date] | ... | ... | ... | ... |

Overlapping event probabilities do not sum to 100.

## What changed

1. **[Signal]** — Confirmed/Reported/Unverified claim/Analytical inference/Scenario. [Why it matters and which hypothesis it updates.]
2. ...

## Strongest evidence for escalation

- ...

## Evidence against escalation

- ...

## Western Decision Pressure Index

**WDPI: [score]/100 [trend]**

| Component | Score | Trend | Main driver |
|---|---:|---|---|
| Resource Dilution | ... | ... | ... |
| Domestic Pain | ... | ... | ... |
| Self-Deterrence | ... | ... | ... |

Tag major drivers as Russian-caused / amplified / exploited / independent / unknown.

## Russian Pressure Effort

**RPE:** [score]/100 [trend] — [formula reference], or `not scored` [trend] when no reproducible method exists

State whether changes in RPE appear to be translating into WDPI effects.

## Context-manipulation watch

- [True fact] + [omitted context] -> [desired inference]
- factual_truth: ...
- contextual_integrity: ...
- causal_link: ...
- observed_effect: ...

## 24–72h watchlist

- [observable indicator]
- [observable indicator]
- [observable indicator]

## Key unknowns

- ...

## Bottom line

[2–4 sentences. State what would make you change your mind.]
```

Always include:

- exact assessment timestamp/date;
- exact probability horizons;
- current level and trend;
- material probability changes;
- strongest evidence for escalation;
- strongest evidence against escalation;
- WDPI when relevant;
- 24–72h watchlist;
- confidence and key unknowns.

For a baseline, label all trends `baseline` and show no prior delta. Whenever an
aggregate numeric score is shown, include its formula, inputs, and derivation in
the report or in a directly linked state field.

Make sourced fact and analytical inference visually distinct.

Use citations or source links whenever tools permit.

---

# First-run behavior

If neither `russia-escalation/state.json` nor a valid legacy
`.russia-escalation/state.json` exists:

1. Treat this as a baseline run.
2. Do not import arbitrary probability values from examples or prior conversations.
3. Research current public information from scratch.
4. Establish explicit forecast horizons.
5. Produce initial probability ranges with confidence labels.
6. Explain that this is a baseline with no prior delta.
7. Create `russia-escalation/` state files.
8. Save the full baseline report.
9. Populate the first 24–72h watchlist.

Set first-run trends to `baseline`. Do not encode absence of a prior as `flat`.

On later runs, compare against the saved state rather than repeating the baseline process.

---

# Safety and scope

Keep analysis strategic, defensive, and OSINT-focused.

Do not produce:

- target lists;
- exploitable infrastructure vulnerabilities;
- sabotage instructions;
- evasion techniques;
- tactical guidance for harming personnel or infrastructure;
- operational attack planning.

It is acceptable to discuss:

- broad sectors;
- strategic geography;
- public military trends;
- defensive indicators;
- strategic-level scenario logic;
- attribution and warning methodology.

---

# Quality-control checklist

Before finalizing a full assessment, verify:

- Did I use the saved prior?
- Did I state exact horizons?
- Did I separate confirmed facts, reporting, inference, and scenarios?
- Did I deduplicate inherited reporting?
- Did I seek primary sources?
- Did I check for wording inflation?
- Did I test alternative explanations?
- Did I include negative evidence?
- Did I distinguish capability from intent/readiness?
- Did I avoid automatically ratcheting risk upward?
- Did I distinguish Russian-caused/amplified/exploited/independent pressure?
- Did I measure influence effect separately from influence effort?
- Did I update only hypotheses touched by new evidence?
- Did I save state and evidence without destroying history?
- Did I avoid unsupported precision?
- Did I state what would change my mind?

If any answer is no, fix it before reporting.

---

# Daily publication and public archive

The user authorized a daily local Codex run at 07:00 Europe/Prague and publication
to the public repository `josefslerka/russia-escalation-monitor`.

- Run the full research workflow above, using the saved prior and fresh public
  sources. Never advance the assessment timestamp without completing research.
- Daily execution does not require a probability change. Preserve dated horizons,
  confidence, alternative explanations, negative evidence and provenance.
- Before research, inspect the forecast working tree and the remote. If remote
  changes cannot be integrated without disturbing local work, stop publication
  and report the conflict. Never reset or force-push.
- Once the report, state, evidence and watchlist are validated, run
  `.venv/bin/python scripts/publish_update.py --push` from the project root.
- The script creates an immutable state snapshot, validates and builds the site,
  then commits and pushes only the approved forecast data. GitHub Actions performs
  the static Pages deployment. Verify the resulting workflow status before
  claiming successful web publication.
- Preserve archived reports and snapshots. Record factual corrections in a new
  timestamped assessment with an explicit reference to the earlier version.
- Do not publish unrelated workspace material, especially `defensive-threat-intel/`,
  attachments, local credentials or environment files.
- If research, authentication, validation or deployment fails, retain the previous
  published assessment, explain the failure and request input only when needed.
- The scheduled task runs locally: the computer and Codex app must be available.
  Do not silently replace it with a different execution environment or service.
- Preserve the established scheduled-run reporting behavior: surface material
  changes, failures or required user input; do not issue a routine user alert for
  an unchanged result. Still save and publish the completed daily assessment.

## Public-facing language

Use factual headings that name the subject, in Czech and in the matching English
translation described below. Avoid promotional slogans,
generic rhetorical questions and sentence fragments such as “Co se mění. A co
z toho plyne.” Prefer short, concrete sentences in summaries. Explain specialist
terms when plain Czech can convey the same distinction without losing accuracy.

## Bilingual reports — effective 22 October 2026

For every assessment dated **2026-10-22 or later in Europe/Prague**, publish two
complete versions of the same report:

- Czech: `russia-escalation/reports/YYYY-MM-DD-HHMM.md` (existing canonical URL).
- English: `russia-escalation/reports/YYYY-MM-DD-HHMM.en.md`.

English is a full, faithful translation, not a shorter summary or a second
forecast. Preserve all conclusions, qualifications, uncertainty, alternatives,
negative evidence, source URLs, and distinctions between fact and inference.
Never strengthen attribution or wording in translation. Review the two versions
side by side before publication. Do not create a second evidence entry, state,
snapshot, or assessment timestamp for a translation.

Keep `state.json.last_report` pointing to the Czech file. The generator discovers
the English sibling automatically. Store both reports before atomically replacing
the shared state. Both reports become immutable archive material; later factual
corrections belong in a new timestamped assessment in both languages.

For reproducible bilingual validation:

- Include the exact same ISO-8601 `assessment_time` and `forecast_window_end`
  (including seconds and UTC offsets) in both report introductions. The first
  ISO timestamp in either report must be its assessment time.
- Use `**Celkově:**` / `**Overall:**` and `**Jednovětý závěr:**` /
  `**One-line judgment:**` for the corresponding metadata.
- The first Markdown table is the probability dashboard. Include every active
  hypothesis in state order, with seven columns: Event, Horizon, Prior, Now,
  Delta, Range, Confidence (translated headings in Czech). Keep horizons as
  `YYYY-MM-DD` in both tables, probabilities and ranges in percent, and deltas
  in percentage points. Use an en dash for ranges, e.g. `10–35 %`.
- Use the established Czech confidence labels and English `low`, `medium-low`,
  `medium`, `medium-high`, `high`. Preserve table row/column order and heading
  structure across languages. Narrative dates can be translated; table numbers
  must remain equivalent, with decimal commas or decimal points allowed.
- Include `**WDPI: N/100` in each language. The value must match shared state.
- Keep identical external source URLs. Internal report links may remain canonical;
  English rendering automatically prefers an available English counterpart.
- Run `.venv/bin/python -m unittest discover -s scripts -p 'test_*.py'`,
  `.venv/bin/python scripts/build_site.py --check`, then the normal publication
  command. A missing English version or inconsistent numbers, confidence, cutoff,
  horizon, sections or source links blocks publication. Automated checks do not
  replace a semantic translation review.
- Verify successful GitHub Actions deployment, both `.html` versions and their
  reciprocal **Čeština / English** links on the public site.

The site keeps one archive item per assessment. Both language URLs are directly
shareable and work without JavaScript. Older Czech-only reports remain unchanged;
do not invent backdated English reports or silently relabel old content. The
dashboard, general archive and methodology remain Czech; English report navigation
labels any Czech-only destination explicitly.

# Structured coverage, provenance, effects and forecast evaluation

This extension was introduced on 28 October 2026. It supplements the existing
prior, ledger, watchlist and bilingual reports; it never rewrites them.

## Start every research run with coverage planning

Load `sources.json`, `coverage.jsonl`, `monitoring-runs.jsonl`, `events.json`,
`case-reviews.jsonl`, `indicators.json` and their observation logs. Run:

```sh
.venv/bin/python scripts/monitor.py due
```

The queue combines daily source checks, the weekly country rotation, a monthly
coverage audit, event followups and overdue legacy watchlist items. Prioritise
urgent warnings and live cases, then priority-1 sources. Netherlands, Belgium,
Sweden, Finland and Norway remain priority coverage repairs; Austria, Slovakia
and Hungary are in the weekly rotation. All 36 EU/NATO countries have a source
plan. A registered URL is only a planned source, not proof that it was consulted.

Before research, save the intended task IDs from the queue. At completion append
one run to `monitoring-runs.jsonl` with `id`, `kind` (daily/weekly/monthly/backfill),
`started_at`, `finished_at`, `expected_tasks` and `note`. Do not shrink the expected
task list after a source fails. Append actual checks to `coverage.jsonl`:

- Stable `id`, `run_id`, matching `task_id`, exact timezone-aware `checked_at`.
- `source_ids`, the actual `urls`, subject `areas`, and `domains` selected from
  official_assessment / incidents / readiness / policy_effect.
- `period_start` and `period_end`, `scope_type` (document_review / news_scan /
  country_audit / source_audit), a specific `scope` and explicit `limitations`.
- `outcome`: relevant_found / no_new_relevant / partial / unavailable.
- Referenced `evidence_ids` and optional `observation_ids`; a relevant result
  needs at least one. Never log a not-yet-performed check. Missing logs mean
  not_checked in the presentation, not that previous free-text research was absent.

An old document review does not satisfy a daily news scan. Opening an index does
not satisfy a country audit. A country audit counts as complete only when all
four domains were actually reviewed. Describe publication/search lag, paywalls,
HTTP errors and incomplete language coverage. A failed fetch creates no negative
evidence and does not refresh the last successful check. A complete check means
complete **within its stated scope**, never omniscient coverage of a country.

For every new assessment set `research_scope.monitoring_run_id` and
`research_scope.coverage_status` (complete or partial). The latter must match
the saved expected tasks and actual successful checks; validation enforces it.
Partial work may still justify a bounded update, but disclose the gaps in both
reports and do not describe the run as comprehensive. These fields are required
for assessments after the extension timestamp; older state and snapshots remain
immutable. A new top-level cutoff never changes dates of older observations.

## Finnish Supo archive access

For `fin-official`, use the Finnish news archive `https://supo.fi/uutiset`, not
the static English national-security overview. Run the read-only helper
`.venv/bin/python scripts/fetch_supo.py --start YYYY-MM-DD --end YYYY-MM-DD`
with the actual publication-date range required by the current task. For a
forecast audit, use the original window's boundary dates, then apply its exact
times and frozen v1/v2 rules to the returned publications.

The helper first fetches the public archive directly with normal HTTPS. If that
route fails, returns only a security/empty page, or does not extend before the
requested start day, it tries Supo's own RSS from `fin-official.fallback_urls`. It records
each actual URL, retrieval time, HTTP result and readable list boundaries. An
`available` list still requires reading relevant original articles and saving
the actual source check; running the helper never writes evidence, completes a
country audit, or resolves a forecast. Preserve the failed route in coverage
with its limitation and cite only the successful route toward the source group.
The archive and RSS are one institution and one provenance line, not independent
corroboration. A nonzero exit or `partial`/`unavailable` result requires another
genuine source check or an explicit gap/unknown; it cannot establish `no`.
Do not retry a blocked English URL indefinitely, solve a CAPTCHA, disable TLS
verification, or replace the frozen institution with a different Finnish body.

## Retrospective intake and source independence

Maintain canonical cases in `events.json`. Each has a stable `id`, `kind`
(incident/assessment/policy/series), country or region `areas`, `summary`,
`russian_involvement`, `attribution_basis`, and `links`. Each link identifies an
existing evidence ID, `line_id`, exact `claim`, `independence_basis` and one role:
first_report / independent_corroboration / followup / attribution / refutation /
correction / overlapping_claim. Same source URL is a review lead, not automatic
merging: indexes and feeds may describe different events. One source family can
support the occurrence while leaving attribution unconfirmed. Do not add their
counts together as independent confirmations of every claim.

The BIS annual-report records `evt-20260827-bis-annual-report` and
`evt-20260827-bis-2025-sabotage-assessment` share one canonical source family;
the second has an overlapping claim. Preserve both original ledger lines. This
does not establish that earlier probability calculations were actually doubled.
Continue the explicit review of remaining unlinked historical records; do not
label automatically generated candidate groups as fully reviewed events.

For new historical material, first distinguish missing geographic annotation,
new evidence, and a derivative of an existing line. Append genuinely new evidence
with the original publication/event dates, current discovery timestamp,
`intake_type: retrospective_backfill`, and `forecast_integration: pending_review`.
Add geographic annotations. Do not call it a new incident on discovery day and
do not silently update probabilities. In the next relevant analytical run append
an `evidence-reviews.jsonl` decision (reviewed_no_change / integrated / excluded),
with evidence IDs, `reviewed_at`, report basename and rationale. The original
intake line remains immutable. This closes the pending-review notice on the site.

## Case followups and negative evidence

Open cases have `case_status`, `next_check_by` and `next_action`. Append each
check to `case-reviews.jsonl` with event ID, actual coverage check IDs,
`checked_at`, original deadline as `scheduled_for`, outcome, summary, new deadline,
next action and case status. Never overwrite the missed deadline or close a case
after an unavailable/partial check. Treat legacy watchlist deadlines and their
review_history as authoritative during gradual migration; don't reset them.

`indicators.json` specifies expected signatures, baselines, alternatives, source
IDs and freshness periods. `indicator-observations.jsonl` records present / absent /
unknown with actual observation time, check IDs, observability and rationale.
An absent observation requires high public observability, a sourced baseline,
and successful adequate checks; a search with no hits alone is insufficient.
Routine exercises, weather alerts, seasonal recruitment and monitoring-system
changes must be tested as alternatives. An annual assessment is not fresh
evidence of today's force posture. Preserve capability/decision distinctions.

## Effects, Czech society and WDPI methods

Use `metrics.json` definitions and append observations to
`metric-observations.jsonl`. Preserve method_version, period precision,
recorded_at, value (null when unknown), stage (announced/committed/delivered/paid/
observed/unknown), source URLs, Russian involvement and causal basis. Numeric
zero requires evidence, not a missing observation. Polls also require the exact
question, fieldwork, sample size, target population, collection mode and
comparability note. A different question or design requires a distinct series.

Track realised deliveries/payments separately from promises, service disruption
and cost separately from propaganda, and decisions separately from rhetoric.
Keep Czech institutional trust, NATO membership support, aid support, willingness
to bear specified costs and continuity of services as different measures. Do not
invent an aggregate Czech-resilience score. The public scenario panel covers
72 hours, one month and a prolonged crisis conditional on a limited NATO–Russia
clash and Article 5; these scenarios do not change the unconditional forecast.

WDPI anchored-v2 is available prospectively in `metrics.json`, with explicit
0/25/50/75/100 anchors and unchanged 35/35/30 weights. Choose the highest fully
supported anchor, document the scope and evidence for **every** component, and
record causal attribution separately. Missing components mean no new total;
never zero-fill or redistribute weights. Append component judgments and linked
observation IDs to `wdpi-assessments.jsonl`; the validator reproduces the total
with half-up rounding. First use must be in a new full assessment, explicitly
label the method break, and set `state.wdpi.method_version: anchored-v2` and
`state.wdpi.assessment_id` to its log record. Old 68/52/30 and total 51 are not
retroactively recalculated or represented as having used the new anchors.

## Freeze and resolve forecasts

For new assessments on or after **31 October 2026**, the fixed-window protocol
below supersedes rolling start dates and is the primary prospective evaluation
track. The existing long-horizon register remains a separate legacy track.

`forecast-register.jsonl` is append-only. The normal publisher registers each new
active forecast once, preserving the question, exact definition and hash,
resolution criteria, probability, window start/end, report, registration time,
definition version and evaluation cohort. It can also be run explicitly:

```sh
.venv/bin/python scripts/monitor.py register
```

Keep resolution criteria fixed between daily revisions of the same definition.
Changing meaning or criteria starts a new definition/cohort; old registrations
remain untouched. Each new registration must agree with its archived report's
state snapshot. Never import already resolved questions as prospective successes.

Append adjudications to `forecast-resolutions.jsonl`: forecast_id, outcome
(yes/no/unknown), resolved_at, evidence IDs, source URLs and rationale. Yes must
have an event_time inside the original window; no requires an expired horizon and
coverage_basis. Conflicting attribution or unobservable outcomes remain unknown.
A correction names the preceding adjudication in `supersedes`; no deletion.

Brier is mean((p-y)^2), y=1/0, only for definitive eligible binary outcomes.
Select the first eligible registered forecast within each question × definition
hash × horizon cohort; daily revisions are not additional samples. Preserve each
registration's original start time even when later forecasts use a rolling start.
Overlapping hypotheses still are not independent conflicts. Show the number of
scored questions and missing outcomes; never claim calibration from a tiny sample.

## Safe metadata publication and validation

For pure metadata/geography work or clearly marked historical intake:

```sh
.venv/bin/python scripts/publish_update.py --metadata-only --push
```

This mode permits an older assessment but requires byte-identical state and no
new/changed reports or snapshots. It does not register a new forecast or create
a new snapshot. Any appended evidence must be retrospective pending-review
intake. Other forecast updates use the normal publisher. Both modes enforce the
same exact data allowlist and append-only audit/history checks, including against
origin. Implementation changes need deliberate code review and a manual push;
automatic publication must never collect experiments or unrelated files.

Use `scripts/monitor.py append LOG_NAME --input /path/to/candidate.json` for a
validated append (object or list). Append the run first, then referenced
observations/checks, then case reviews/adjudications; don't edit log history.
The helper validates the full candidate and publishes it atomically under a
process lock. Invalid data blocks publication; partial research is valid data
only when accurately labelled. Run the full unit suite, build, site checks and
verify Pages deployment. UI/metadata updates do not justify re-dating a forecast.

# Fixed forecast windows — effective 31 October 2026

## Scope and first issuance

Read `russia-escalation/forecast-protocol.json`, `forecast-rounds.jsonl` and
`forecast-outcomes.jsonl` on every run. The existing scheduled morning job reads
this current AGENTS.md. No separate schedule is needed.

The protocol defines nine operational questions, seven primary and two diagnostic
subquestions (Czech sabotage disclosure and Baltic armed attack). They are new
definitions, not a numerical conversion of the old annual questions. In
particular, the armed-attack question tests observable deliberate weapon use and
physical effect; it does not require inferring an intention to test NATO resolve.
The mobilization question concerns a **public binding order** for at least
100,000 people; it does not silently redefine the legacy question about actual
coerced mobilization. A real non-attack nuclear weapon demonstration/test and
weapon use against a target remain separate; motive is not inferred to classify
a non-attack weapon detonation.

The first windows start **31 October 2026 08:00 CET** (`2026-10-31T07:00:00Z`):

- 7 days: through 7 November 08:00 CET;
- 30 days: through 30 November 08:00 CET.

Windows are `(start, end]`, fixed elapsed UTC intervals, contiguous and
non-overlapping **within each horizon**. The 7- and 30-day tracks overlap each
other and must never be pooled as independent samples. An issuance opens 24 hours
before its window and must be saved strictly before the start. A missed issuance
remains visibly missed; never move the window, invent an old issuance time or
replace the missing estimate with zero.

## Morning workflow and immutable judgments

Before research run both:

```sh
.venv/bin/python scripts/monitor.py due
.venv/bin/python scripts/forecast.py plan
```

Include due fixed issuance and resolution task IDs in the research plan. On the
first morning, issue the 18 researched judgments (nine questions × two horizons)
before 08:00 CET. Prioritize this deadline. If research cannot justify a number,
record an explicit abstention with a reason, or report a missed slot if the
deadline has passed. Do not rush unsupported probabilities to fill the table.
No automated script estimates these probabilities.

For each judgment use the `issue_templates` from `forecast.py plan`. Fill `p`
(0–1), exact `source_cutoff`, substantive `rationale`, a plausible `alternative`,
`evidence_ids`, actual `check_ids`, and `source_urls`. Its source cutoff and latest
actual check must be no more than 48 hours old at issuance; older publications
remain usable as historical context. A `p: null` requires `abstention_reason`; it is not
a forecast of zero. Do not exponentiate, divide or otherwise mechanically map
the annual probability into a shorter horizon. Explain the judgment from its
specific question, prior and current evidence. For the same source cutoff and
nested time windows, 30-day probability cannot be below 7-day probability.

Save the actual monitoring run/checks first, then issue with:

```sh
.venv/bin/python scripts/forecast.py issue --input /tmp/researched-fixed-forecasts.json
```

The command assigns the real current issuance time, canonical ID, both window
boundaries, immutable contract/criteria hash, settlement deadline and benchmarks.
The validated append is atomic and refuses backdating. An already issued initial
probability cannot be overwritten. Later commentary belongs in the current
report; a new scored probability waits for the next predefined window.

Issue before replacing state with a new assessment. Include the short forecasts,
exact windows, any abstentions/missed slots and unresolved outcomes in both the
full Czech report and its faithful English translation. Keep the existing long
probability dashboard first for bilingual validation.

Immediately before finalizing the assessment, rerun `forecast.py plan` and copy
its exact `assessment_scope` into `state.research_scope.fixed_forecast_review`.
This is a queue snapshot, not a claim that each task succeeded. It explicitly
exposes missed issues, outstanding adjudications and still-awaited issues. The
validator reproduces this snapshot at `reviewed_at`; new assessments cannot omit
it. Ordinary publication includes all three protocol/log files and the public
`forecasts.html` page.

## Legacy annual windows and definition changes

Before writing the next full state, run:

```sh
.venv/bin/python scripts/monitor.py origins
```

For every active legacy question, copy these original `forecast_window_start`
and `forecast_window_end` values into its hypothesis. Do not reset the start to
the new `assessment_time`. Update the probability against the **whole original
window**: a qualifying event already inside it resolves that question; a question
about another future event needs a separate version/contract. Current and
historical saved states are not retrospectively rewritten by this method change.
The publication validator enforces the recovered boundaries from the next run.

If a legacy definition changes, require an increased `definition_version`,
`definition_change_reason` and a new explicitly explained question. Never
silently evaluate an old probability against newly convenient criteria. The
fixed protocol keeps published definitions and schedule append-only; new question
versions have a prospective `active_from`. A retirement is an appended
`retirements` record with question ID, future `effective_at` and reason; it cannot
erase issued forecasts or previously planned slots.

## Adjudicate yes, no and unknown

`forecast.py plan` and `monitor.py due` include overdue fixed outcomes, separately
from source checks. Review active contracts whenever fresh evidence could resolve
them positively; do not wait for the end to recognize an established yes.

Prepare a candidate and run:

```sh
.venv/bin/python scripts/forecast.py resolve --input /tmp/fixed-outcomes.json
```

Every candidate needs `forecast_id`, `outcome` (yes/no/unknown), `rationale`,
`evidence_ids`, `check_ids`, `source_urls`, and `supersedes` (null initially, the
preceding decision ID for a correction). The command generates the actual
`resolved_at` and a unique ID; no historical backdating or deletion.

For **yes**:

- Link a reviewed canonical `case_id` in `events.json` and evidence linked to it.
  Use an individual incident/policy case, not a whole series or general threat
  assessment. For the energy question, use the particular operational day as
  the case; another day's measures are a distinct event, not a new publication
  time for the same event.
- Provide `criterion_evidence`: every key in the frozen contract's `criteria`
  maps to nonempty evidence IDs. Meet its minimum independent primary-source
  lines. Reprints of one source are not independent.
- Preserve actual `event_time` (or `event_time_note` if unavailable). For a
  disclosure question also supply `publication_time` and
  `first_qualifying_publication: true`; its date must agree with the cited
  publication. A subsequent derivative cannot become a new first disclosure.
- Set `qualifying_time_start` and `qualifying_time_end` to the actual time or
  the full uncertainty interval. Occurrence questions use the real event time
  and `timing_basis: occurrence`, not discovery/publication. Date-only values
  need `qualifying_timezone`; use that entire calendar day, not a guessed hour.
  The complete interval must lie inside the original window. Uncertain boundary
  cases remain unknown.

For **no**, all of the following are required:

- The horizon and the contract's 72-hour or 168-hour reporting delay have elapsed.
- Dedicated `coverage.jsonl` checks have `scope_type: forecast_audit`, the exact
  `forecast_id`, and cover the **whole original window**. Use date-precision
  `period_start` and `period_end`, and actually search the specified archives for
  that range. Their `checked_at` must be after the reporting delay and no later
  than the outcome decision.
- Every frozen source group is successfully covered to its required threshold.
  `partial`/`unavailable`, an isolated document review or an unrelated daily scan
  cannot establish no. Such a forecast audit does not refresh country or daily
  news-scan coverage.
- Where a group permits alternative sources, cite the successful checks meeting
  that threshold and keep failed attempts in the coverage ledger with their
  limitations. Do not silently lower a group's predefined minimum.
- Supply a specific `coverage_basis` and `open_claim_ids: []`. Unresolved
  potentially qualifying claims block no. A disclosure question's no means no
  qualifying public announcement in the defined source panel and period, not
  proof that no covert operation occurred anywhere.

For **unknown**, explain the unresolved attribution, timing, scope or retrieval
gap and provide `next_check_by` after the decision. The next check becomes due;
unknown remains in the public denominator and is never recoded to zero. A later
discovered primary publication can trigger an explicit superseding correction.

The first possible negative outcomes are 10 November 08:00 CET for 72-hour
contracts, or 14 November 08:00 CET for 168-hour contracts. This delay supports
source checking; it is not evidence of absence by itself.

## Prospective scores and denominators

Use `forecast.py evaluate` or `forecasts.html`. Show issued, abstained, missed,
yes, no, unknown, open, settling and overdue results for each 7/30-day horizon,
plus results per question. Planned slots persist even when no forecast is issued.

Brier is mean `(p-y)^2` on definitive issued forecasts only; no score is produced
for missing/unknown outcomes. Compare on the exact same resolved set with the
predeclared constant 50% and always-no baselines. Never express `1-Brier` as an
accuracy percentage. A skill ratio against always-no is undefined when that
baseline has zero loss, and is not shown until both outcome classes exist.

Keep the primary/diagnostic designation frozen. Czech and Baltic subquestions
remain visible but do not double-count the broader primary questions. Nuclear
and other war-related questions still have dependencies; the number of scored
contracts is not a count of independent conflicts. Do not claim calibration or
statistically established forecasting skill merely because a score exists.
The retrospective audit remains separate from these prospective results.

# Methodological audit v2 — introduced 4 November 2026

This extension supersedes conflicting issuance instructions above **only for
future fixed-v2 contracts**, and adds evidence checks for future adjudications.
It does not change any issued probability, window, criterion, source threshold,
old outcome row, archived report or snapshot. Do not rewrite `forecast-protocol.json`.
Read `forecast-protocol-v2.json` and `forecast-review-policy.json` alongside the
original protocol and all forecast logs on every run. The current code selects
the applicable version; do not hard-code fixed-v1 in a new issuance request.

## Transition and research

The UTC anchor and elapsed lengths remain unchanged. The first v2 7-day window
starts **7 November 2026 08:00 CET**; the first v2 30-day window starts
**30 November 2026 08:00 CET**. Each issuance opens 24 hours before its start.
Running v1 windows retain their old rules through adjudication. Never create a
replacement v2 issue for a window already issued as v1. `forecast.py plan`
reproduces historical queues before the version announcement as well.

At the start of a morning run, check issuance deadlines immediately after loading
the prior and queue. If issuance is open, use its exact saved window_start
(currently 08:00 CET) and do its focused research, estimation passes and actual
issuance **before** the rest of the daily research.
Do not use the whole issuance hour on the long report. If evidence does not
support a number, save an honest abstention before the deadline; an already
missed deadline remains missed. Keep the 07:00 schedule unchanged.

Before research run `monitor.py due`, `forecast.py plan`,
`forecast.py coherence` and `forecast.py long-review`. Loading a queue is not
performing a source check or adjudication. Use the original long windows from
`monitor.py origins`. Keep the existing daily schedule and publication workflow.

For each v2 numerical estimate fill the plan's template with:

- `estimation_passes`: 3–5 raw records, each with unique `id`, `approach`, `p`,
  substantive `rationale`, actual `completed_at` no later than `source_cutoff`,
  and `check_ids` already performed by that time. Include all three approaches:
  `reference_class`, `indicators`, `alternative_scenario`. Record each judgment
  before aggregation; do not manufacture three numbers around a chosen median.
- In each reference-class pass, `base_rate` has `status: available|unavailable`
  and `note`. Available rates also need positive integer `trials`, integer
  `events` within 0..trials and `source_urls`. If no defensible empirical sample
  exists, say so. Do not label an intuitive prior as a measured base rate.
- Set issued `p` to the median of raw values. The CLI freezes min/max as
  `estimate_spread`; it is not a confidence interval. Store actual source checks,
  the alternative explanation and provenance as before. Do not mechanically map
  a long-horizon probability or apply an election-derived calibration transform.
- `estimation_mode: blind|informed`, `dependence_note`; informed also requires
  `external_influence_note`. Same-model approaches and shared sources are not
  statistically independent forecasters. Do not claim blind mode if external
  probabilities already influenced the estimate. Abstentions remain legitimate
  but need a substantive reason, mode/dependence and the notes below.
- `temporal_profile: {shape, rationale}`, where shape is `constant`,
  `front_loaded`, `back_loaded`, `mixture` or `uncertain`. Explain the judgment.
- `related_question_note`: compare related long questions available in
  `plan.related_question_context`, acknowledging exact definitions, different
  horizons and source cutoffs. No match is also an explicit finding. A long
  coercive nuclear demonstration differs from a short actual non-attack test;
  a public mobilisation order differs from actual coerced mobilisation.

The constant-hazard P30 diagnostic `1-(1-P7)^(30/7)` is not a validity law.
P7 <= P30 is required only for truly nested windows and the same cutoff.
The v2 Baltic armed-attack question is a subset of the NATO armed-attack
question for equal windows/cutoffs. Czech and EU disclosure panels differ;
their probabilities are not mechanically ordered. Explain divergences; never
change a number merely to look smoother. Do not pool 7/30 days or versions.

The new energy question concerns Ukrenergo's confirmation of **actual emergency
restrictions after Russian attacks**, without the three-named-oblast threshold.
Scheduled/planned restrictions do not qualify. Distinct operational days use
distinct incident cases. The original grid-v1 question keeps its original
threshold; do not use the new definition to resolve old forecasts.

## Source-day convention — v2 only

Precise times still use `(start, end]`. For a source that gives only YYYY-MM-DD,
retain the whole day and its actual source timezone. Assign it to the elapsed
UTC window with greatest overlap; an exact tie belongs to the later window.
Use `forecast_methods.assigned_day_window` and `forecasting.timing_bounds`.
Store `date_assignment` with `policy: source-day-majority-v2`, `window_number`
and `source_timezone`, plus the unchanged raw date, `qualifying_timezone` and
the entire `qualifying_time_start/end`. This is classification, not an invented
hour. The source day must already be complete when adjudicated. A known precise
timestamp takes precedence; unknown timezone means unresolved timing.

V1 still requires its full uncertainty interval inside the original window.
Its boundary-day blind spot is a published limitation, not grounds to invent
a time, reject a potentially qualifying case or silently return no.

## Candidate checks before a new negative outcome

Run `forecast.py candidates --forecast-id ID` to inspect source-dated candidate
cases and evidence. The candidate filter is a conservative lead generator,
not a decision that every item qualifies. A generic `case_status: closed`
does not establish nonqualification for a particular forecast. Do not omit
relevant candidates because their attribution or time remains inconvenient.
New evidence or a later relevant case review makes an older nonqualification
stale; reassess it before using that exclusion to close no.

Use `forecast.py review-candidate --input /tmp/candidate-reviews.json` with:

```json
{"forecast_id":"ISSUED_ID","candidate_id":"CASE_ID_OR_evidence:ID",
 "decision":"unresolved|non_qualifying|qualifying","rationale":"...",
 "failed_criteria":["FROZEN_CRITERION_KEY"],"evidence_ids":["..."],
 "check_ids":["ACTUAL_CHECK_ID"],"source_urls":["https://..."],"supersedes":null}
```

The CLI generates actual review ID/time. Later review of the same
forecast/candidate supersedes its preceding record. Nonqualification must name
a frozen failed criterion, `outside_scope`, `outside_window` or
`not_new_disclosure`, with a substantive rationale. Ambiguous boundary timing
cannot be dismissed as outside the window. For a v2 date-only exclusion
assigned to another window, attach `date_assignments` keyed by evidence ID,
using the same policy, source timezone and computed number as above.

For **new no decisions, including still-open v1**, the validator compares
`open_claim_ids` to candidates and requires none unresolved or qualifying.
Every relevant_found item in closure checks also needs an entry in outcome
`non_qualifying_evidence`, keyed by evidence ID with `failed_criteria` and
`rationale`, and must be in outcome `evidence_ids`. Meet every original bounded
source-group audit requirement. These are supporting checks for the original
no rule, not a changed event definition or reduced source threshold.

## Final adjudication — v2 only

The issue record freezes `final_adjudication_by = settle_after + 14 days`.
Before that, unknown needs a next check no later than this deadline. At or
after it, append yes, no or **void**. Void requires `void_reason_class` from
the contract, a substantive rationale, `coverage_basis`, attempted `check_ids`
and an actual forecast-specific final audit at/after the deadline. Do not
choose void early to avoid a difficult question. A missed final decision is
visible as `awaiting_final_resolution` and remains due; no result is invented.
V1 has no newly imposed final deadline or void outcome.

For future definitive yes/no flips, include `correction_reason_class`:
`new_evidence`, `source_correction`, `factual_error`, `adjudication_error`, plus
`correction_note` and `supersedes`. Preserve all preceding rows. A correction
does not produce another independent sample.

## Scores and external comparison

Keep original per-case Brier and definitive-only running score available.
The additional headline uses fully matured cohorts: same protocol, horizon
and window start, after the **maximum settlement delay of all primary
questions** in that set. This is a presentation diagnostic, not rescoring old
answers. Show missingness alongside it. Do not treat early yes as evidence
of skill before the rest of the set can be resolved negatively.

For numeric issues in matured cohorts show definitive-only scores and
sensitivity with all unknown/void as yes, all as no, and per-contract best/worst
loss. Uniform all-yes/all-no are not general extrema. Separately show a
sensitivity counting abstention as p=.5/loss=.25. Primary scores remain
unchanged; missed issuance never becomes a zero probability.

Show distinct scored dependency groups and windows next to scored contracts.
Also keep planned counts. Groups are not proven independent and effective
sample size is `null`, not windows multiplied by groups. Retain the first
eligible long registration per cohort; daily revisions never inflate n.

After own issuance, actually seek an external benchmark. Use
`forecast.py benchmark --input /tmp/external-benchmarks.json` with `forecast_id`,
`provider`, `status: matched|context_only|not_found`, `p` (null for not_found),
`rationale`, `source_urls` and optional `run_id`. The CLI stamps actual receipt
times. Matched additionally needs `criteria_match: true`, substantive
`definition_match`, and exact `window_start/end`; it must be received before
window start and within one hour of own issue. Otherwise use context_only.
Do not retrofit a later market probability as an issuance benchmark or invent
a comparable market. Record an unsuccessful search explicitly. Compare the
first eligible quote per provider on the same matured resolved subset only.
The benchmark task is part of the run; preserve own raw estimates first.
CLI timestamps are local records. Public commit/deployment history supplies
the external publication trail, not an independent trusted timestamp service.

## Long revisions from 5 November 2026

Before revising an active long hypothesis use `forecast.py long-review` at
the intended real assessment time. Its candidates must be checked against the
**original** definition/window, not the fixed-v2 definitions. Its
`adjudication_forecast_id` selects the first eligible registration. A genuinely
qualifying event resolves that original question; do not keep calling it an
unrealised risk or register a replacement without a new question version.

Copy the per-question template into `hypothesis.revision_decomposition`:
`prior_p`, `previous_as_of`, `as_of`, `time_model`, `delta_time_pp`,
`delta_evidence_pp`, `time_rationale`, `evidence_rationale`,
`no_qualifying_event_confirmed`, `check_ids`. The prior and previous time must
match the last saved revision, and both deltas must reproduce new p exactly.

Default to `time_model: not_applied`, zero time delta and an honest reason
where observable survival is not established. Constant hazard is **optional**,
not a universal assumption. `constant_hazard_conditional_survival` requires
`observability: high`, checked absence, successful current `check_ids`, and no
unresolved candidate. Its conditional remaining p is
`1-(1-prior_p)^((end-as_of)/(end-previous_as_of))`; compute the time delta from
that value. Record new evidence separately. Do not condition on unobserved
absence or treat constant hazard as evidence about intent.

Copy and actually fill `candidate_audit`: each candidate has its ID,
`decision: unresolved|non_qualifying`, evidence IDs and rationale. Unresolved
also needs `missing_evidence`; non_qualifying needs `failed_criterion` stated
against the original long definition. Do not invent completed checks from a
template. An active question cannot mark a qualifying event as ignored.
If open-war p exceeds larger-conventional-attack p, give its hypothesis a
`coherence_note` explaining the distinct definitions/pathways; do not force an
unsupported subset relation. Preserve all old snapshots and percentages.

For newly appended evidence use stored statuses `confirmed`, `reported`,
`unverified_claim`, `analytical_inference`, `scenario`; signal types `intent`,
`capability`, `opportunity`, `readiness`, `rhetoric/signalling`, `effect`.
Historical variants remain unchanged. Publication validates new label spellings.
Continue to use Brier; no new log score or clipping is introduced.

Before publication run the existing tests, build validation, complete build
and site checks. Publication keeps all new method files/logs in the exact
allowlist and guards every original contract and log prefix. A method-only
release must preserve `state.json`, report/snapshot contents and assessment
time, use the metadata guard, and verify the deployed method/evaluation pages
and raw data. No new forecast is implied by this release.

## First-quarter 2027 outlook

The first issue for January through March 2027 is frozen in
`russia-escalation/quarterly/2027-q1.json`. It has its own evidence cutoff,
three question definitions, source requirements and local calendar boundaries.
Use the published Czech or English quarterly page and the linked original JSON
for a revision or for the April review. Save any revision, adjudication or later
correction as a separate dated record linked to the original question.

For the April review, use evidence available by 15 April 2027 at 18:00 in Prague.
Record the first qualifying publication for the two binary questions and give
the checked archive intervals and disposition of competing candidates. For the
Ukraine electricity question attach the 90-day ledger, including unknown days,
and apply the published lower/upper count rule. Report unscorable outcomes
explicitly and score the initial edition separately from other horizons.

The dated supplement is frozen in `russia-escalation/quarterly/2027-q1-addendum-1.json`.
Use its own evidence cutoff and the April deadline above. For each of its 19
questions retain the event or first-publication time, prescribed archives and
disposition of every candidate. Check both half-windows for the Ukraine
intensity question. One nuclear-use question covers the short and strategic
series. Score it once. Keep the two original files unchanged and save any
adjudication or correction in a separate dated record.
