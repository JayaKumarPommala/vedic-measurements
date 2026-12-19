# Vedic Measurements

**From the Jīva to the Cosmos** is a Sanskrit sourcebook and numerical study of the Jīva, paramāṇu, time, distance, π and the yojana.

[**Visit the website**](https://jayakumarpommala.github.io/vedic-measurements/) · [History of π](https://jayakumarpommala.github.io/vedic-measurements/#pi) · [Read the study on GitHub](study.md) · [Annual chart](Ujjain_Shadow.png) · [Calculation script](Ujjain_Shadow.py) · [Site builds](https://github.com/JayaKumarPommala/vedic-measurements/actions/workflows/pages.yml)

| Part | Reading guide |
| --- | --- |
| I | [The self and its proposed size](study.md#first) · Chapters 1–3 |
| II | [The thread, the atom and the composite](study.md#thread) · Chapters 4–6 |
| III | [Time, angle and distance](study.md#time) · Chapters 7–10 |
| IV | [Testing the shadow at Ujjain](study.md#gnomon) · Chapters 11–15 |
| Appendices | [75 source readings](study.md#sanskrit) · [365 days at Ujjain](study.md#calendar) · [Methods and references](study.md#methods) |

The website includes a collapsible contents page, links to individual verses and months, day and night themes, and adjustable type. Press `/` to search, with or without Latin diacritics, or type in Devanagari. Press Escape to close search. All search and display preferences stay in the browser.

## Edit and publish

Edit [study.md](study.md) on `main`. Keep the explicit section IDs so existing links remain valid. Update the chart and calculation script together if the model changes. The HTML template, illustration generator and reader assets live in [template.html](template.html), [art.py](art.py) and [static](static).

[GitHub Actions](.github/workflows/pages.yml) builds and checks the edition on pushes to `main` other than README-only edits. The workflow also supports manual runs. It keeps the static output on [gh-pages](https://github.com/JayaKumarPommala/vedic-measurements/tree/gh-pages). Make changes on `main` because the next build replaces generated files.

GitHub Pages serves the root of `gh-pages`. After updating that branch, the workflow requests a Pages build and checks that the public HTML identifies the exact source commit. Manually run **Publish reading edition** on `main` to repeat the build.

## Build locally

Use Python 3.10 or newer with lxml and Pandoc 3.1 or newer. On Ubuntu 24.04 run

```sh
sudo apt-get install pandoc python3-lxml
/usr/bin/python3 build.py
```

Open `dist/index.html` or serve the contents of `dist/` from any static web host. All scripts, illustrations and fonts use relative paths. The build checks chapter and reading counts, unique IDs, internal links, local assets, formula conversion, quotations and daily table rows.

## Reproduce the calculations

```sh
python3 Ujjain_Shadow.py
python3 Ujjain_Shadow.py --daily
python3 Ujjain_Shadow.py --plot
```

Only chart generation requires Matplotlib. The computed shadow distances depend on the stated model and digit length. They do not establish a physical size for the Jīva.

The local fonts include Cormorant Garamond, DM Sans and Noto. Their respective Open Font Licenses are included in [static/fonts](static/fonts).

Each [Read A01](study.md#a01) style link in its own paragraph marks where the site displays the corresponding Appendix A text, transliteration and explanation. Multiple readings may share a line separated by a middle dot. The downloadable Markdown also includes the passages in expandable sections. The build checks that each reading appears in context and matches the appendix. The [circle readings](study.md#g67) include Sanskrit, Prakrit and Malayalam.
