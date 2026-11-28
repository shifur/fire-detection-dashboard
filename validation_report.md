# NASA FIRE storytelling package validation

**Status: PASS** — 53 checks passed and 3 publication-dependent checks were skipped.

## Scientific validation

- Discovery counts and the parallel Stream A/Stream B interpretation match the preserved research-meeting overview.
- Current footprint-overlap rows reproduce Tagagawik TP53/FP252/TN0/FN0 for both sensors and M0–M8.
- Tobatokh fixed n=14 and coverage-expanded n=15 are validated separately; precision, recall, specificity, F1, and accuracy were independently recalculated.
- All 20 frozen detector, fusion, geometry, and reference artifacts still match the preserved SHA-256 manifest.
- M0–M8 thresholds and missing-evidence descriptions were checked against the frozen Phase 7 configuration and current experiment code during the source audit.

## Interface and presentation validation

- Dashboard contains seven working chapter anchors, a verified three-satellite timeline, local KaTeX, one primary figure per case, an interactive M0–M8 selector, and no missing local links.
- Headless Chromium rendered 25 KaTeX equation nodes with no `katex-error` elements.
- PowerPoint contains exactly six slides; every shape is inside the 16:9 canvas; chapter links and the separate robustness link are present.
- Six refreshed high-resolution PNG previews and the contact sheet were visually inspected for hierarchy, clipping, density, and table readability.
- The mandatory six-page landscape PDF was assembled from those current previews, rasterized again, and visually inspected page by page.
- The GitHub Pages bundle passed a local confidentiality scan and link audit; raw datasets, credentials, frozen source code, and controlled pixel traces are excluded.
- The proposed public URL currently returns HTTP 404. Publication, external hyperlinks, and QR codes remain correctly deferred pending explicit approval and live verification.

## Checks

| Check | Status | Detail |
|---|---|---|
| dashboard_exists | PASS | 62,952 bytes |
| public_facing_title | PASS |  |
| seven_chapters | PASS | chapter-1 through chapter-7; former standalone synthesis chapter removed |
| forward_looking_opening | PASS |  |
| discovery_counts | PASS |  |
| streams_not_funnel | PASS |  |
| landsat_not_fusion_input | PASS |  |
| m0_m8_present | PASS |  |
| local_katex | PASS |  |
| katex_runtime_render | PASS | Headless Chromium DOM audit: 25 KaTeX nodes and zero katex-error nodes |
| bayesian_equations | PASS |  |
| excluded_old_mapping_narrative | PASS | [] |
| robustness_separate | PASS |  |
| tag_timing | PASS |  |
| tob_timing | PASS |  |
| strict_t300_timeline | PASS |  |
| case_location_dates | PASS |  |
| tob_denominators_separate | PASS |  |
| operational_disclaimer_removed | PASS |  |
| one_primary_figure_per_case | PASS | {'Tagagawik': 1, 'Tobatokh': 1} |
| dataset_expansion_message | PASS |  |
| entropy_average_wording | PASS |  |
| local_dashboard_links | PASS | [] |
| current_metric_rows | PASS | 22 fixed rows |
| tag_counts_all_methods | PASS |  |
| tob_fixed_positive_group | PASS |  |
| tob_fixed_restrictive_group | PASS |  |
| tob_coverage_n15 | PASS |  |
| metrics_recalculated | PASS | {'Tagagawik': (0.1737704918032787, 1.0, 0.0, 0.29608938547486036, 0.1737704918032787), 'Tobatokh_positive': (0.9285714285714286, 1.0, 0.0, 0.9629629629629629, 0.9285714285714286), 'Tobatokh_restrictive': (None, 0.0, 1.0, 0.0, 0.07142857142857142)} |
| frozen_manifest_before_after | PASS | 20 preserved artifacts |
| frozen_outputs_unchanged_now | PASS | {'missing': [], 'mismatches': []} |
| dashboard_backup | PASS | aa62d1c57b616c0943286d5028e2154130407a8cbbed50bb65423372f6cdc1a5 |
| presentation_backup | PASS | 19d323390c214d125ab72ded4907f0680eeae72ef4c5ce7fc319fd25929ce105 |
| exactly_six_slides | PASS | 6 |
| ppt_shapes_inside_canvas | PASS | [] |
| ppt_chapter_links | PASS | [] |
| ppt_secondary_links | PASS | {'slide3': ['../dashboard/index.html#chapter-3', '../dashboard/index.html#chapter-4'], 'slide6': ['../dashboard/index.html#chapter-7', '../../nasa_fire_storytelling_dashboard_20261124/index.html#uncertainty', '../dashboard/index.html#chapter-7']} |
| ppt_counts_and_methods | PASS |  |
| ppt_case_dates | PASS |  |
| ppt_t300_timeline | PASS |  |
| ppt_tob_n14_n15 | PASS |  |
| ppt_forward_research | PASS |  |
| ppt_equation_images | PASS | posterior and entropy rendered as embedded images |
| six_slide_visual_preview | PASS | ['slide_01.png', 'slide_02.png', 'slide_03.png', 'slide_04.png', 'slide_05.png', 'slide_06.png'] |
| presentation_pdf_exists | PASS | 1,022,831 bytes |
| pdf_six_landscape_pages | PASS | {'pages': 6, 'landscape': True} |
| pdf_matches_latest_powerpoint_previews | PASS | PPTX, six PNG previews, and PDF hashes agree with pdf_build_manifest.json |
| pdf_visual_inspection | PASS | PDF pages rasterized at 120 dpi and inspected as a six-page contact sheet; order, orientation, and readability passed |
| github_pages_package_exists | PASS | {'site': 'triple_validation_discovery/fire_positive_execution/external_meeting_current_footprint_20261127/github_pages/fire-detection-dashboard', 'zip': 'triple_validation_discovery/fire_positive_execution/external_meeting_current_footprint_20261127/github_pages/fire-detection-dashboard-deployment.zip'} |
| github_pages_privacy_and_link_audit | PASS | {'files_audited': 99, 'sensitive_findings': [], 'missing_local_links': []} |
| github_pages_title | PASS |  |
| github_pages_zip_integrity | PASS | {'bad_member': None, 'missing_required': []} |
| github_pages_http_smoke | PASS | Local HTTP checks returned 200 for the home page, robustness archive, KaTeX runtime, PPTX, PDF, and contact sheet |
| public_url_verified | SKIP | Proposed URL returned HTTP 404 on 2026-11-27; publication approval and deployment are still required |
| public_links_and_qr_in_slides | SKIP | Correctly deferred: no unverified public URL or QR code was added to the editable slides |
| public_links_in_pdf | SKIP | Correctly deferred: public PDF hyperlinks will be added only after the deployed URL is externally verified |

## Artifact hashes

- Dashboard: `80efb121b4bcafed6116a94ad81fd39973ff85ceee6ef22c050f1ef965dd8000`
- PowerPoint: `e5f73a8c9185c0e3796ad74650ca38f0467fd26ef7ed4c2b20f3601f101bae2f`
- Six-page PDF: `effb2f363837122c13b2f749073f5d9f4ce1473b54b8932a1bd1181a3c9385b6`
- Contact sheet: `2cd80cd74d96efc6e9f72c582fa5f9edec45d93aada501b82cf3c7e46776539c`
- Pre-stakeholder-revision dashboard backup: `aa62d1c57b616c0943286d5028e2154130407a8cbbed50bb65423372f6cdc1a5`
- Pre-stakeholder-revision PowerPoint backup: `19d323390c214d125ab72ded4907f0680eeae72ef4c5ce7fc319fd25929ce105`
