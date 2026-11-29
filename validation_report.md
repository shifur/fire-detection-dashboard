# NASA FIRE storytelling package validation

**Status: PASS** — 61 checks passed and 0 publication-dependent checks were skipped.

## Scientific validation

- Discovery counts and the parallel Stream A/Stream B interpretation match the preserved research-meeting overview.
- Current footprint-overlap rows reproduce Tagagawik TP53/FP252/TN0/FN0 for both sensors and M0–M8.
- Tobatokh fixed n=14 and coverage-expanded n=15 are validated separately; precision, recall, specificity, F1, and accuracy were independently recalculated.
- All 20 frozen detector, fusion, geometry, and reference artifacts still match the preserved SHA-256 manifest.
- M0–M8 thresholds and missing-evidence descriptions were checked against the frozen Phase 7 configuration and current experiment code during the source audit.

## Interface and presentation validation

- Dashboard contains seven working chapter anchors, a verified three-satellite timeline, local KaTeX, one primary figure per case, an interactive M0–M8 selector, and no missing local links.
- Headless Chromium rendered 25 KaTeX equation nodes with no `katex-error` elements.
- PowerPoint contains exactly six slides; every shape is inside the 16:9 canvas; each slide has the requested verified public dashboard hyperlink and no QR code.
- Six refreshed high-resolution PNG previews and the contact sheet were visually inspected for hierarchy, clipping, density, and table readability.
- The mandatory six-page landscape PDF was assembled from those current previews, rasterized again, and visually inspected page by page.
- The GitHub Pages bundle passed a local confidentiality scan and link audit; raw datasets, credentials, frozen source code, and controlled pixel traces are excluded.
- The public dashboard and corrected robustness analysis return HTTP 200 at `https://shifur.github.io/fire-detection-dashboard/` and passed unauthenticated Chromium checks on desktop and mobile layouts.
- All six PowerPoint slides contain visible public hyperlink objects; the six PDF pages contain matching URI annotations. No QR codes are present.

## Checks

| Check | Status | Detail |
|---|---|---|
| dashboard_exists | PASS | 63,143 bytes |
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
| ppt_public_dashboard_links | PASS | {'missing': [], 'links_by_slide': [['https://shifur.github.io/fire-detection-dashboard/'], ['https://shifur.github.io/fire-detection-dashboard/#chapter-2'], ['https://shifur.github.io/fire-detection-dashboard/#chapter-3'], ['https://shifur.github.io/fire-detection-dashboard/#chapter-5'], ['https://shifur.github.io/fire-detection-dashboard/#chapter-6'], ['https://shifur.github.io/fire-detection-dashboard/', 'https://shifur.github.io/fire-detection-dashboard/']]} |
| ppt_no_relative_or_internal_links | PASS | [['https://shifur.github.io/fire-detection-dashboard/'], ['https://shifur.github.io/fire-detection-dashboard/#chapter-2'], ['https://shifur.github.io/fire-detection-dashboard/#chapter-3'], ['https://shifur.github.io/fire-detection-dashboard/#chapter-5'], ['https://shifur.github.io/fire-detection-dashboard/#chapter-6'], ['https://shifur.github.io/fire-detection-dashboard/', 'https://shifur.github.io/fire-detection-dashboard/']] |
| ppt_no_qr_codes | PASS | [] |
| ppt_counts_and_methods | PASS |  |
| ppt_case_dates | PASS |  |
| ppt_t300_timeline | PASS |  |
| ppt_tob_n14_n15 | PASS |  |
| ppt_forward_research | PASS |  |
| ppt_equation_images | PASS | posterior and entropy rendered as embedded images |
| six_slide_visual_preview | PASS | ['slide_01.png', 'slide_02.png', 'slide_03.png', 'slide_04.png', 'slide_05.png', 'slide_06.png'] |
| presentation_pdf_exists | PASS | 1,024,906 bytes |
| pdf_six_landscape_pages | PASS | {'pages': 6, 'landscape': True} |
| pdf_matches_latest_powerpoint_previews | PASS | PPTX, six PNG previews, and PDF hashes agree with pdf_build_manifest.json |
| pdf_visual_inspection | PASS | PDF pages rasterized at 120 dpi and inspected as a six-page contact sheet; order, orientation, and readability passed |
| pdf_public_link_annotations | PASS | {'expected': [['https://shifur.github.io/fire-detection-dashboard/'], ['https://shifur.github.io/fire-detection-dashboard/#chapter-2'], ['https://shifur.github.io/fire-detection-dashboard/#chapter-3'], ['https://shifur.github.io/fire-detection-dashboard/#chapter-5'], ['https://shifur.github.io/fire-detection-dashboard/#chapter-6'], ['https://shifur.github.io/fire-detection-dashboard/', 'https://shifur.github.io/fire-detection-dashboard/']], 'actual': [['https://shifur.github.io/fire-detection-dashboard/'], ['https://shifur.github.io/fire-detection-dashboard/#chapter-2'], ['https://shifur.github.io/fire-detection-dashboard/#chapter-3'], ['https://shifur.github.io/fire-detection-dashboard/#chapter-5'], ['https://shifur.github.io/fire-detection-dashboard/#chapter-6'], ['https://shifur.github.io/fire-detection-dashboard/', 'https://shifur.github.io/fire-detection-dashboard/']]} |
| pdf_no_qr_codes | PASS | The PDF is generated from the six QR-free slide previews; only URI annotations are added |
| github_pages_package_exists | PASS | {'site': 'triple_validation_discovery/fire_positive_execution/external_meeting_current_footprint_20261127/github_pages/fire-detection-dashboard', 'zip': 'triple_validation_discovery/fire_positive_execution/external_meeting_current_footprint_20261127/github_pages/fire-detection-dashboard-deployment.zip'} |
| github_pages_privacy_and_link_audit | PASS | {'files_audited': 130, 'sensitive_findings': [], 'missing_local_links': []} |
| github_pages_title | PASS |  |
| github_pages_publication_state | PASS | {'authorized': True, 'verified': True} |
| github_pages_zip_integrity | PASS | {'bad_member': None, 'missing_required': []} |
| github_pages_http_smoke | PASS | Local HTTP checks returned 200 for the home page, corrected robustness dashboard, KaTeX runtime, PPTX, PDF, and contact sheet |
| public_browser_validation | PASS | {'title': True, 'sevenChapters': True, 'sevenNavigationAnchors': True, 'nineMethodButtons': True, 'methodInteraction': True, 'expandableInteraction': True, 'equationsRendered': True, 'figuresLoaded': True, 'scientificTablesPresent': True, 'noInternalPaths': True, 'desktopNoHorizontalOverflow': True, 'mobileNoHorizontalOverflow': True, 'mobileFiguresLoaded': True} |
| public_url_verified | PASS | Unauthenticated HTTP 200 and browser validation passed: https://shifur.github.io/fire-detection-dashboard/ |
| public_robustness_url_verified | PASS | Unauthenticated HTTP 200: https://shifur.github.io/fire-detection-dashboard/robustness/ |
| public_repository_verified | PASS | Public repository: https://github.com/shifur/fire-detection-dashboard |

## Artifact hashes

- Dashboard: `38ec242072473b7a4307d0d2f20e88ef4d9be2dbaafe76748aa3fdcfe4cd4772`
- PowerPoint: `1722f4e100d5d07f2c5e6220d28f911d2da86776c2d795d5e4aa530de245b135`
- Six-page PDF: `72a37188cc38472fae08cca6fec38adb873320d5056d7e7d462bad24a327d396`
- Contact sheet: `e2a877598a5b1eb233e226e1417f46f6570770108a53caf996ecd46e37029a12`
- Pre-stakeholder-revision dashboard backup: `aa62d1c57b616c0943286d5028e2154130407a8cbbed50bb65423372f6cdc1a5`
- Pre-stakeholder-revision PowerPoint backup: `19d323390c214d125ab72ded4907f0680eeae72ef4c5ce7fc319fd25929ce105`
