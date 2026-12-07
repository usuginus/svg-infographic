# Changelog

All notable changes to this project are recorded here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions follow the policy in [CONTRIBUTING.md](CONTRIBUTING.md#compatibility).

## [Unreleased]

## [1.7.0] - 2026-12-08

### Added
- Funnel, milestone, hub-and-spoke, kanban, and staircase layouts for selection, decisions, relationships, task status, and cumulative capabilities.
- `Slide.card_cycle()` for rounded stage cards linked by thin clockwise arcs.
- `Slide.cycle()` for recurring processes with clockwise arrow segments and an optional highlighted stage.
- `Slide.matrix()` for two-way lookups and `Slide.layer_stack()` for layered system diagrams.
- `Slide.legend()` for color keys and `Slide.callout()` for annotations that fit their text. Updated the public API signature record.
- `Slide.checklist()` for completion criteria and `Slide.glossary()` for terms and definitions.
- Twenty-six line icons for devices, development workflows, communication, documents, and logistics.

## [1.6.0] - 2026-12-08

### Added
- Codex directory listing metadata with English and Japanese descriptions, an SVG icon, and desktop execution requirements. CONTRIBUTING.md explains how to package the plugin for submission.

### Changed
- Japanese briefing slides use short headings that identify each slide’s role and subject.

## [1.5.0] - 2026-12-06

### Added
- Codex marketplace installation from the GitHub repository using the shared infographic skill.
- `svgparts.__all__` and `CHECK_KINDS`, which define the public API and the kinds of problems `check()` reports.
- Tests that record the public API signatures and keep the plugin and marketplace versions in step.
- This changelog and a compatibility policy in CONTRIBUTING.md.
- Named items for the parts' arguments (`Stat`, `FlowStep`, `ChainNode`, `Event`, `Step`, `Actor`, `Message`, `Action`, `Lane`, `LaneStep`, `TreeNode`, `Bar`, `RoadmapRow`). Plain tuples still work, and optional fields can be left out.
- `swimlane` steps take an icon as an optional fifth field.
- Type hints on the public functions and methods, and a lint step (ruff) in CI.
- README.ja.md, a Japanese intro image, and a note in the issue forms that Japanese is welcome.

### Changed
- The skill now guides writing and paraphrasing for each target language, preserving source meaning and checking spacing and hierarchy at the final display size.
- `wrap()` keeps katakana words whole, avoids starting a line with hiragana (a particle or the rest of a word), prefers a break after punctuation when the line is at least 70% full, and keeps a particle on the same line as the closing bracket before it.

## [1.4.0] - 2026-11-06

### Added
- Icons in boxes (`box(..., icon=)`), table rows (`row_icons`), sequence actors, tree nodes, `rule_row`, and `before_after`.
- Per-row highlight colors in `table(highlight={row: color})`.
- `tint()`: elements drawn with an accent color also get its light background.

### Changed
- Table headers have a shaded row.
- The README images explain the skill and are drawn with it.

## [1.3.0] - 2026-11-06

### Added
- `swimlane`, `before_after`, `tree`, and `roadmap`.
- Color themes: `Slide(..., theme={"PRIMARY": "#7C3AED"})`.
- `box()` wraps a long title to two lines.

### Fixed
- `check()` measures the vertical extent of text from the baseline, so fonts with a large line height (Noto Sans CJK) no longer report overlapping text.

## [1.2.0] - 2026-11-06

### Added
- `sequence`, `rule_row`, and `action_list`.

## [1.1.0] - 2026-11-06

### Added
- `check()`: measures the SVG in a headless browser and reports layout problems. `render()` runs it.
- `wrap()` and `paragraph()`; descriptions in `flow`, `chain` / `node`, and `timeline` can be a string.
- `SVGPARTS_CHROME_ARGS`, and Noto Sans CJK JP in the font stack.
- Unit tests and a GitHub Actions workflow.

### Changed
- ASCII text widths come from a measured per-character table.

### Fixed
- `Slide.render()` always saves the SVG, so a stale file is never rendered.

## [1.0.0] - 2026-11-05

### Added
- The svg-infographic skill and the svgparts parts library.

[Unreleased]: https://github.com/usuginus/svg-infographic/compare/v1.7.0...HEAD
[1.7.0]: https://github.com/usuginus/svg-infographic/releases/tag/v1.7.0
[1.6.0]: https://github.com/usuginus/svg-infographic/releases/tag/v1.6.0
[1.5.0]: https://github.com/usuginus/svg-infographic/releases/tag/v1.5.0
[1.4.0]: https://github.com/usuginus/svg-infographic/releases/tag/v1.4.0
