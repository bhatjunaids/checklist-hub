# SPMU Checklist Hub

One page for three UP SPMU checklists and their dashboard logic:

- **Gunvatta** · classroom practice (NBMC scoring)
- **Balvatika** · FFB and operational dashboards
- **Inspection** · school nirikshan questionnaire: question flow, skip logic, proposed indicators (draft)

Live: https://bhatjunaids.github.io/checklist-hub/ · tabs `#gunvatta`, `#balvatika`, `#inspection`

## Editing

`index.html` is generated. Gunvatta and Balvatika come from `src/upspmu-base.html` (a copy of upspmu.github.io/new-checklist). The Inspection tab is defined as data in `build.py`. After editing either, run:

```
python3 build.py
```
