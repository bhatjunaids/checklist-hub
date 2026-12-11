# SPMU Checklist Hub

One page for three UP SPMU checklists and their dashboard logic:

- **Gunvatta** · classroom practice (NBMC scoring)
- **Balvatika** · FFB and operational dashboards
- **Inspection** · school nirikshan questionnaire: revised 11.12 sheet in Hindi and English: question flow, skip logic, proposed indicators (draft)

Live: https://bhatjunaids.github.io/checklist-hub/ · tabs `#gunvatta`, `#balvatika`, `#inspection`

## Editing

`index.html` is generated. Gunvatta and Balvatika come from `src/upspmu-base.html` — originally a copy of upspmu.github.io/new-checklist, now maintained here (Balvatika K2, K9 and the Kriyasheel categories were changed on 27 Nov 2026, so do not overwrite it with a fresh upspmu copy). The Inspection tab is in `inspection.py`, Hindi and English side by side. After editing either, run:

```
python3 build.py
```
