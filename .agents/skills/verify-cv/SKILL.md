---
name: verify-cv
description: Verify and update this CV against public APRL and personal-site records, including team membership, archival publication status, and synchronized TeX, README, and PDF artifacts.
---

# Verify this CV

## Sources and evidence

- Team and degree status: https://team-aprl.github.io/team.html
- Archival publication venues/status and paper links: https://team-aprl.github.io/publications.html
- Funding roles and dates: https://team-aprl.github.io/projects.html
- Courses/materials: https://team-aprl.github.io/teaching.html
- Talks, slides, awards, and service: https://gisbi-kim.github.io/ and its `/data/profile-sections.json` dataset.
- Explicit user corrections outrank older web records. Preserve a discrepancy in the changelog/evidence if the public source has not caught up. Never infer presentation language from the venue or location.

Record the review date, source URL, named entries, and counting rules in `verification/team-roster.json`. It is a dated evidence snapshot, not a live database. Refresh only after inspecting current source content; the PDF revision date is not proof that every biographical fact was rechecked.

## Team counting

Count named members in Current Lab Members / Full-time Researchers. Exclude the PI, incoming/prospective placeholders, open positions, interns, UGRP participants, alumni, and collaborators from this total. Count integrated M.S./Ph.D. students once within doctoral researchers, not again as M.S. students. The advising table includes current students and confirmed incoming advisees. Exclude the postdoc. Keep incoming names, degree types and start terms under `incoming` in the snapshot and mark their periods as incoming in the CV. Public placeholders alone do not establish identities. At the start of the term, verify enrollment before moving anyone into current counts. Never publish contact details.

Run from the repository root:

```sh
python scripts/verify_cv.py
python scripts/verify_cv.py --live
```

The first command checks the saved roster against the TeX summary and advising table. The second also compares the named roster with the current public team page. A mismatch requires source review; do not overwrite the CV automatically. A network or parser failure means current membership remains unverified, not that the roster is empty. `--html path` checks a saved page for offline review.

## CV conventions

- Exclude preprints and non-archival workshop papers from Publications. An accepted archival paper may link to its arXiv version. Retain workshop awards and organizer roles in their appropriate sections.
- Use full conference/journal names and journal abbreviations. Retain latest-first display and stable category identifiers with the oldest entry numbered 1: J, C, B, DJ, DC, T (dissertations and theses).
- Verify dissertation/thesis titles and years against the author's original bibliography, personal publication page, and university library records. Prefer a working public thesis PDF; otherwise link the university catalog record.
- Keep `Giseop Kim`, `Leader/Director`, `Funded Projects`, approved links, and the approved section order. Update members and aggregate counts together.
- Add links only where the source supplies a corresponding public resource. TeX URLs must escape `&`, `%`, and `#`; verify the decoded PDF/README destinations. GitHub strips new-tab targets and PDF URI behavior depends on the viewer; do not claim to force new tabs.

## Date-sensitive checklist on every factual revision

1. Compare website and CV sections, including appointments, service and reviewer years, awards, current students, teaching, project end dates and upcoming talks. Check placeholders and open-ended dates against reliable records. Keep confirmed ongoing review assignments separate from invitations and editorial work.
2. Inspect every temporary publication label against the official final programme, APRL publications and publisher records where available. After a conference ends, remove stale pending wording for confirmed papers and any unused notation. Retain paper IDs, links and authors. A date alone does not prove publication, a DOI or page numbers. For journals verify the publication record separately.
3. For a temporary publication or talk label, append a TeX comment such as `% review-on: 2027-02-03` on the same single-line entry. Use the day after the event ends or the next evidence check for an undated item. Check from that date in Korea. Resolve the label and remove the comment, or document the reason and next review date if still pending.
4. Run `python scripts/check_dates.py` and the full verifier. The hourly workflow checks dates separately from service synchronization. Review alerts against current evidence before editing. Confirm that generated Markdown and PDF match the corrected records and contain no obsolete legend or status.

## Funded projects

Use the current `projects.html` from `team-aprl/team-aprl.github.io` on main. Run `python scripts/sync_projects.py /path/to/projects.html` then repeat with `--check`. The scheduled workflow does this hourly alongside service synchronization. Keep completed projects in the public archive. Explicit completion or the month after the end date in Korea moves a row to Completed Projects. Check extensions against the actual period. Review an unexpected drop in card count before reconciling a removal. Keep confidential projects at the public level of detail.

## Build and publication

Update `main.tex` and any dated evidence/changelog, then run `python scripts/build.py` (or `--date YYYY-MM-DD` for a specified revision). README is generated from the source, including navigation. Keep the existing XeLaTeX/font workflow; use an available toolchain without installing a new one unnecessarily.

Inspect changed PDF pages for clipped text, broken links, orphaned headings, unexpected blank space, and page-spanning entries. Resolve material build warnings and confirm README headings, tables, and links. Stage only intended paths; after an authorized push, verify the branch SHA and PDF blob SHA against the remote. Report verification and publication as separate results.
