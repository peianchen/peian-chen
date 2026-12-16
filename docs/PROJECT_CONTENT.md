# Project content guide

The portfolio contains 22 projects, with a Chinese and English page for each.
Each card links to a technical analysis in `content/engineering-*.json`. Each
entry has a title, a design decision and a check or worked example per language.
Never report a proposed check as an observed result. Keep private code, build
files, participant data, theses and defense material out of the public site.
The catalogue is not a list of equally mature products: research prototypes,
focused firmware/RTL modules, applications and coursework are labelled separately.

## Content sources

- `content/case_studies.json` contains the bilingual purpose, architecture, workflow,
  design decisions, results, interpretation, reader checks, limits, source notes
  and reviewed figure captions for each case.
- `content/project_briefs.json` adds a concise output/evidence brief, a specific
  three-step implementation walkthrough, direct implementation-reading links and
  two manually selected related projects. Every entry has both languages.
- `content/media-sources.json` records the selected media and hashes.
- `tools/build_case_studies.py` renders both languages, including the homepage
  summaries and evidence lines. Expanded cards use the case purpose and limits
  and the corresponding brief's output, not a separate copy of the text.

## December 2026 review

All 22 cases were revisited against implementation records, design documents,
figures or archived evaluations. The scope varies by project. Source notes
describe the basis for each result. The review did not repeat the experiments.
Examples of distinctions the pages preserve:

- Wearables: a screen value, a device sample, a pending upload and a confirmed
  record represent different stages. Synthetic fixtures are identified separately.
- Space systems: a mechanical photograph does not establish firmware configuration.
  The standalone heartbeat monitor and the later recovery prototype have separate
  test scopes. Direction averages describe simulations, not measured gravity.
- Electronics: isothermal electrical agreement does not imply a unique inverse
  temperature. Timing constraints and extracted delays are not silicon measurements.
- Coursework: report the dataset split, graph input or particular FPGA build
  with its result. Do not merge a teaching example with a photographed run.

Project links point to previously public documentation, not to implementation
files or downloads. The project input material and the detailed local review
ledger are not included in the publication.

The 2026-10-23 content pass cross-checked the public project READMEs and relevant
release, source and verification records. It did not rerun sensor experiments,
train models, flash devices or repeat course hardware tests. Historical figures
remain attached to their original scope or revision.

## Reading order

1. Identify what was built and what evidence is available.
2. Show the selected result, photograph or existing check record.
3. Explain a concrete technical case with inputs, processing and interpretation.
4. Provide architecture, operating workflow, analysis and reproduction guidance.
5. State limitations and link the sources.

Architecture illustrations are explanatory, not measured results. They appear
inside the architecture section rather than standing in for a project result.
Projects without suitable photographs use verifiable interfaces and code
descriptions; no unrelated screenshot or decorative image substitutes for proof.

## Publication boundaries

- Do not publish theses, defense decks, or images extracted from those materials.
- Keep research source code, mission parameters and unpublished raw data private.
- Distinguish photographs, UI captures, model output and hardware measurements.
- Do not merge evidence from different board or application generations.
- Never imply that compilation or a limited test suite establishes full system,
  sensor, clinical, environmental or flight qualification.
- Keep Chinese and English meanings aligned, including limitations and dates.

## Checks

```text
python tools/build_case_studies.py
python tools/check_site.py
python tools/check_design.py
node tools/check_interactions.cjs
```

The static checks cover all brief entries, bilingual rendering, walkthroughs,
related-project links, one evidence line per card, image hashes and local links.
The deployment workflow also checks that generation does not change the committed
site. Inspect desktop and mobile layouts before publication.
