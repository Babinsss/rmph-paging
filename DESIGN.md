---
name: RMPH LAN Paging Console
description: Error-proofed unit-dose clinical dispatch system pairing a sticky medical-navy command shell, pinned crimson emergency bay, and hairline-partitioned safe preview vs. live PA controls.
colors:
  navy-shell: "#0f2942"
  navy-control: "#173756"
  navy-control-hover: "#1f476d"
  navy-control-border: "#2a537b"
  navy-shell-border: "#1d4063"
  navy-muted: "#c2d4e6"
  focus-on-navy: "#7dd3fc"
  pa-teal: "#0b6e6e"
  pa-teal-hover: "#085555"
  pa-teal-soft: "#eaf6f6"
  pa-teal-border: "#9fd3d3"
  selection-bg: "#c7e6e6"
  selection-ink: "#0b2438"
  interrupt-bg: "#fffbeb"
  interrupt-hover: "#fef3c7"
  interrupt-ink: "#92400e"
  interrupt-border: "#e7a428"
  warn-bg: "#fffbeb"
  warn-ink: "#92400e"
  warn-border: "#f5c26b"
  online-bg: "#ecfdf5"
  online-ink: "#065f46"
  online-border: "#86efac"
  online-dot: "#10b981"
  danger: "#b91c1c"
  danger-strong: "#c81e1e"
  danger-hover: "#991b1b"
  danger-soft: "#fff8f8"
  danger-tint: "#fef2f2"
  danger-border: "#f0b6b6"
  danger-ink: "#7f1d1d"
  tray-bg: "#eaf0f5"
  surface: "#ffffff"
  surface-alt: "#f6f8fb"
  surface-hover: "#f0f5fa"
  border: "#cfd9e4"
  border-subtle: "#e2e8f0"
  ink: "#111d2c"
  ink-secondary: "#415366"
  ink-muted: "#56687a"
  disabled-bg: "#eef2f6"
  disabled-ink: "#475569"
  disabled-border: "#cbd5e1"
typography:
  headline:
    fontFamily: '"Segoe UI", system-ui, -apple-system, BlinkMacSystemFont, sans-serif'
    fontSize: "1.0625rem"
    fontWeight: 650
    lineHeight: 1.25
    letterSpacing: "-0.01em"
  title:
    fontFamily: '"Segoe UI", system-ui, -apple-system, BlinkMacSystemFont, sans-serif'
    fontSize: "0.98rem"
    fontWeight: 700
    lineHeight: 1.3
    letterSpacing: "0em"
  body:
    fontFamily: '"Segoe UI", system-ui, -apple-system, BlinkMacSystemFont, sans-serif'
    fontSize: "1rem"
    fontWeight: 400
    lineHeight: 1.45
    letterSpacing: "0em"
  label:
    fontFamily: '"Segoe UI", system-ui, -apple-system, BlinkMacSystemFont, sans-serif'
    fontSize: "0.78rem"
    fontWeight: 600
    lineHeight: 1.2
    letterSpacing: "0.03em"
  mono:
    fontFamily: '"Cascadia Mono", Consolas, "Courier New", monospace'
    fontSize: "0.8rem"
    fontWeight: 600
    lineHeight: 1.25
    fontFeature: "tnum"
rounded:
  xs: "3px"
  sm: "4px"
  md: "6px"
spacing:
  2xs: "4px"
  xs: "6px"
  sm: "8px"
  md: "12px"
  lg: "16px"
  xl: "20px"
components:
  button-primary:
    backgroundColor: "{colors.pa-teal}"
    textColor: "{colors.surface}"
    rounded: "{rounded.sm}"
    padding: "6px 12px"
  button-primary-hover:
    backgroundColor: "{colors.pa-teal-hover}"
  button-secondary:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.ink}"
    rounded: "{rounded.sm}"
    padding: "6px 12px"
  button-secondary-hover:
    backgroundColor: "{colors.surface-hover}"
  button-interrupt:
    backgroundColor: "{colors.interrupt-bg}"
    textColor: "{colors.interrupt-ink}"
    rounded: "{rounded.sm}"
    padding: "6px 10px"
  button-interrupt-hover:
    backgroundColor: "{colors.interrupt-hover}"
  button-stop:
    backgroundColor: "{colors.danger-strong}"
    textColor: "{colors.surface}"
    rounded: "{rounded.sm}"
    padding: "6px 13px"
  button-stop-hover:
    backgroundColor: "{colors.danger-hover}"
  button-bar:
    backgroundColor: "{colors.navy-control}"
    textColor: "{colors.surface}"
    rounded: "{rounded.sm}"
    padding: "6px 12px"
  button-bar-hover:
    backgroundColor: "{colors.navy-control-hover}"
  button-disabled:
    backgroundColor: "{colors.disabled-bg}"
    textColor: "{colors.disabled-ink}"
    rounded: "{rounded.sm}"
  input-search:
    backgroundColor: "{colors.surface-alt}"
    textColor: "{colors.ink}"
    rounded: "{rounded.sm}"
    padding: "8px 40px 8px 34px"
  card-panel:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.ink}"
    rounded: "{rounded.md}"
    padding: "11px 13px"
  card-emergency:
    backgroundColor: "{colors.danger-soft}"
    textColor: "{colors.danger-ink}"
    rounded: "{rounded.md}"
    padding: "8px 12px"
  tab-category:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.ink-secondary}"
    rounded: "{rounded.sm}"
    padding: "5px 9px"
  tab-category-active:
    backgroundColor: "{colors.navy-shell}"
    textColor: "{colors.surface}"
---

# Design System: RMPH LAN Paging Console

## Overview

**Creative North Star: "Unit-Dose Clinical Dispatch"**

The RMPH LAN Paging Console is designed like an error-proofed hospital medication dispensing station rather than a consumer media player or generic SaaS dashboard. Every surface is organized around clinical broadcast safety: a deep medical-navy command header anchors global telemetry (`192.168.1.39` receiver health, master PA volume, library rescan, upload, and `Stop All`) permanently above a cool mineral-slate workspace tray holding crisp clinical-white operational panels.

Within the workspace, high-stakes actions are physically and chromatically partitioned so ward and reception operators on shared LAN PCs never confuse silent local auditioning with live ward-wide PA output. Emergency and Code alerts pin into a dedicated crimson dispatch bay at the top of the directory, while every clip row pairs a white neutral `Preview` control on the left of a `1px` vertical divider with teal queued `Play on PA` and amber priority `Play Now` interrupt controls on the right.

Density is calibrated for rapid scanning under time pressure: tabular rows, explicit column headers (`Local Preview` vs. `Live PA Dispatch`), tabular numerals for counts and timestamps, and zero decorative blur, gradients, or marketing chrome. Because the console serves directly over the hospital LAN on port `8085` with no external build pipeline or CDN fonts, all typography, inline `20x20` SVG iconography, and CSS tokens remain self-contained and immediately legible across desktop workstations, tablets, and mobile phones.

**Key Characteristics:**
- Deep medical-navy command bar (`#0f2942`) anchoring receiver telemetry, volume, utility tools, and `Stop All`, handing off to a slim sticky `.compact-live-bar` at `<= 960px`
- Cool mineral-slate workspace tray (`#eaf0f5`) separating clinical-white (`#ffffff`) and emergency-tinted (`#fff8f8`) panels via `1px` structural borders
- ISMP-inspired high-alert action separation dividing silent workstation `Preview` from live `Play on PA` (teal) and priority `Play Now` interrupt (amber) across a vertical hairline rule
- Pinned crimson `Emergency & Code Alerts` bay with a flush `2`-column container-responsive hairline grid so urgent alerts stay one click away regardless of active routine filters
- Explicit offline lockout styling (`#eef2f6` / `#475569` / `#cbd5e1`) on PA dispatch controls while keeping local browser `Preview` active and marking auditioned rows with a `PREVIEW` flag

## Colors

The palette pairs cool clinical neutrals and authoritative medical navy with strictly scoped semantic accents—clinical teal for queued live PA output, warm amber for destructive queue interruption and WebSocket reconnect warnings, and high-contrast crimson reserved exclusively for Emergency/Code dispatch, `Stop All`, upload errors, and offline alerts.

### Primary
- **Medical Navy Shell** (`#0f2942`): Sticky desktop command bar background, active category tab fill, `PREVIEW` row flag fill, and standard toast notification surface.
- **Navy Control Surface** (`#173756`): Volume control container and utility button (`Rescan`, `Upload Clip`) fill inside the dark command shell.
- **Navy Control Hover** (`#1f476d`): Hover state fill for utility buttons inside the command shell.
- **Navy Control Border** (`#2a537b`): Crisp outline border on `.btn-bar` utility buttons inside the dark command shell.
- **Navy Shell Border** (`#1d4063`): Command bar bottom divider, volume pill outline, and toast border.
- **Navy Muted Ink** (`#c2d4e6`): Library path/target IP subtitle text and volume speaker icon inside the command bar.
- **Focus on Navy** (`#7dd3fc`): High-contrast `:focus-visible` outline color for buttons and inputs inside `.command-bar`.
- **Clinical PA Teal** (`#0b6e6e`): Primary `Play on PA` and modal submit action fill, `PA` brand mark background, `PLAYING` / `LIVE` row flag, keyboard focus ring, and text caret.
- **PA Teal Hover** (`#085555`): Hover state and border stroke for primary live-PA buttons.
- **PA Teal Soft** (`#eaf6f6`): Highlighted background for currently broadcasting rows and the `Now Playing on PA` active readout card.
- **PA Teal Border** (`#9fd3d3`): Inset ring on playing rows and border on the `Now Playing on PA` active card.
- **Selection Teal Tint** (`#c7e6e6`): Text selection highlight (`::selection`) background across clinical surfaces.
- **Selection Ink** (`#0b2438`): High-contrast text color inside `::selection` highlights.

### Secondary
- **Interrupt Amber Wash** (`#fffbeb`): Rest fill for `Play Now` priority-interrupt buttons, signaling that clicking cuts off active PA audio.
- **Interrupt Amber Hover** (`#fef3c7`): Hover state fill for `Play Now` priority-interrupt buttons.
- **Interrupt Amber Ink** (`#92400e`): High-contrast text and lightning bolt icon color for `Play Now` controls.
- **Interrupt Amber Border** (`#e7a428`): Crisp perimeter stroke distinguishing `Play Now` from both `Preview` and queued `Play on PA`.
- **Reconnect Warning Wash** (`#fffbeb`): Fill for the `#wsReconnectBanner` WebSocket live-sync warning banner.
- **Reconnect Warning Ink** (`#92400e`): Text and warning icon color inside `#wsReconnectBanner`.
- **Reconnect Warning Border** (`#f5c26b`): Perimeter stroke for `#wsReconnectBanner`.
- **Telemetry Online Wash** (`#ecfdf5`): Background for the `PA Online` status pill and active `PLAYING` badge in the live rail.
- **Telemetry Online Ink** (`#065f46`): Label text for online telemetry badges.
- **Telemetry Online Border** (`#86efac`): Perimeter stroke for online telemetry badges.
- **Telemetry Online Dot** (`#10b981`): Circular status indicator dot (`8px` desktop, `9px` compact bar) when the `.39` receiver agent is connected.

### Tertiary
- **Emergency Crimson** (`#b91c1c`): Header bar for the pinned `Emergency & Code Alerts` bay, active urgent category tab fill, and error toast surface.
- **Master Stop Red** (`#c81e1e`): `Stop All` / compact `Stop` button fill, offline status dot, and offline alert icon stroke.
- **Danger Hover** (`#991b1b`): Hover state fill for `Stop All` and border stroke for `Stop All` and error toasts.
- **Emergency Bay Soft** (`#fff8f8`): Background for the pinned Emergency & Code bay and individual emergency tiles.
- **Danger Tint** (`#fef2f2`): Fill for the `PA Receiver Offline` status pill, offline rail alert banner, inline `#uploadError` alert, and unselected urgent category tabs.
- **Danger Border** (`#f0b6b6`): Outer border and flush internal grid dividers of the Emergency bay, plus offline banner, `#uploadError`, and urgent tab borders.
- **Danger Ink** (`#7f1d1d`): High-contrast crimson text for emergency clip titles, offline alert copy, inline upload error copy, and urgent category tabs.

### Neutral
- **Mineral Slate Tray** (`#eaf0f5`): Root workspace canvas behind all panels, giving white sheets clear spatial boundaries without heavy drop shadows.
- **Clinical White Surface** (`#ffffff`): Primary panel fill for the announcement directory, live rail cards, compact sticky live bar, modal dialog, secondary `Preview` button, and category tabs.
- **Cool Panel Alt** (`#f6f8fb`): Recessed fill for rail panel headers, modal header, category filter bar, search input at rest, queue/history items, and clip metadata tags.
- **Row Hover Wash** (`#f0f5fa`): Subtle cool hover state for directory clip rows and secondary buttons.
- **Structural Border** (`#cfd9e4`): Standard `1px` panel border, input border, secondary button border, and vertical action-group partition line.
- **Subtle Hairline** (`#e2e8f0`): Internal `1px` dividers between directory rows, panel headers, queue items, and metadata tags.
- **Clinical Ink** (`#111d2c`): Primary dark slate ink for headings, clip titles, and active readout titles.
- **Secondary Ink** (`#415366`): Column headers, clip counts, category tab labels, and `Now Playing` metadata.
- **Muted Ink** (`#56687a`): Empty-state copy, timestamps, file extension tags, and `/` shortcut hint.
- **Lockout Slate Fill** (`#eef2f6`): Background for disabled PA controls when the `.39` receiver is offline and for the `LOCAL ONLY` preview badge.
- **Lockout Slate Ink** (`#475569`): Legible muted text on disabled PA controls (`opacity: 1` preserved for readability).
- **Lockout Slate Border** (`#cbd5e1`): Border for disabled PA buttons when offline lockout is active and inset ring on `.track-row.is-previewing`.

### Named Rules
**The High-Alert Separation Rule.** Never style silent local `Preview`, queued `Play on PA`, and immediate `Play Now` interrupt buttons with the same color family. White (`#ffffff`) is reserved for silent workstation preview, teal (`#0b6e6e`) for queued live broadcast, and amber (`#fffbeb` / `#92400e` / `#e7a428`) for priority interruption.
**The Offline Lockout Rule.** When the PA receiver is offline, disable live PA controls with solid lockout slate (`#eef2f6` fill, `#475569` text, `#cbd5e1` border) at full `opacity: 1` rather than dimming the button—so operators can read the locked state at a glance while local `Preview` stays active.
**The Emergency Scope Rule.** Reserve crimson (`#b91c1c` / `#fff8f8` / `#f0b6b6`) strictly for Emergency/Code clips, `Stop All`, upload error banners, and receiver-offline/error states; never apply red to routine categories or neutral controls.

## Typography

**Display Font:** `"Segoe UI", system-ui, -apple-system, BlinkMacSystemFont, sans-serif` (system UI sans-serif; no external display webfont is loaded on this offline LAN host)
**Body Font:** `"Segoe UI", system-ui, -apple-system, BlinkMacSystemFont, sans-serif`
**Label/Mono Font:** `"Cascadia Mono", Consolas, "Courier New", monospace`

**Character:** Direct, high-legibility hospital workstation typography prioritizing instant character recognition on standard clinic monitors over editorial flourish. Semibold/bold sans-serif headings anchor spatial hierarchy while tabular monospace handles IP addresses, `E:\PAGING` paths, volume percentages, clip counts, and broadcast timestamps.

### Hierarchy
- **Headline** (`650` weight, `1.0625rem` / `17px`, `1.25` line-height, `-0.01em` tracking): Console application title (`RMPH LAN Paging Console`) in the top navy command bar.
- **Title** (`700` weight, `0.85rem`–`0.98rem`, `1.25`–`1.3` line-height): Section and panel headings—Announcement Directory (`0.98rem`), Modal title (`0.96rem`), Emergency & Code Alerts (`0.86rem`), and Live Rail headers (`0.85rem`).
- **Body** (`400`–`600` weight, `0.83rem`–`1rem`, `1.45` base line-height): Base document rhythm (`16px` / `1rem`), clip row titles (`0.91rem`, `600` weight), search input (`0.92rem` desktop, `1rem` at `<= 720px`), and empty/alert guidance (`0.81rem`–`0.9rem`).
- **Label** (`600`–`700` weight, `0.72rem`–`0.82rem`, `1.2` line-height, `0.03em` tracking on uppercase headers): Action buttons (`0.82rem` standard, `0.79rem` compact `.btn-sm`, `0.78rem` compact live bar buttons), category tabs (`0.78rem`), and uppercase directory column headers (`0.72rem`, `700` weight).
- **Mono** (`600`–`700` weight, `0.68rem`–`0.85em`, `tnum`): `code` paths/IPs (`0.85em`), volume readout (`0.8rem`), clip counters (`0.8rem`), bay count (`0.75rem`), `/` shortcut badge (`0.72rem`), file extension tags (`0.7rem`), and `LIVE`/`PLAYING`/`PREVIEW`/`IDLE` badges (`0.68rem`–`0.7rem`, uppercase).

### Named Rules
**The Tabular Telemetry Rule.** Apply `font-variant-numeric: tabular-nums` to every dynamic counter, percentage, status pill, timestamp, and category tab count (`--font-mono` or numeric containers) so live WebSocket state updates never cause horizontal layout jitter.

## Layout

The console uses a two-zone command-shell architecture capped at `1560px` max-width (`margin: 0 auto`) with safe-area inset padding (`env(safe-area-inset-*)`), a full-bleed navy command bar above an asymmetric two-column workspace (`grid-template-columns: minmax(0, 1fr) 360px`, `12px 16px` gap, `14px 20px 16px` padding), and spanning alert slots (`grid-column: 1 / -1`) for `#wsReconnectBanner` and `#offlineAlert`.

- **Desktop Single-Row Command Bar (`min-width: 1221px`):** Locks `.command-bar-inner` and `.command-controls` to `flex-wrap: nowrap` so brand identity, receiver status pill, volume slider, `Rescan`, `Upload Clip`, and `Stop All` sit on one horizontal row.
- **Desktop Viewport-Locked Shell (`min-width: 961px`):** Locks `html` and `body` to `100%` viewport height (`overflow: hidden`) with `.workspace` using `grid-template-rows: auto auto minmax(0, 1fr)` so `.ws-alert`, `.offline-alert`, the Emergency bay, and search/filter controls stay anchored while `.track-list` (`min-height: 220px; overflow-y: auto`) and `.dispatch-rail` (`height: 100%; overflow-y: auto`) scroll independently.
- **Compact Desktop / Small Laptop Rail (`961px–1220px`):** Narrows the right rail to `316px` (`minmax(0, 1fr) 316px`), tightens workspace padding to `12px 14px 14px` (`10px 14px` gap), tightens `.command-bar-inner` to `9px 14px`, and caps `.status-pill` at `240px`.
- **Tablet & Mobile Stacked Layout (`max-width: 960px`):** Releases viewport locking, switches `.command-bar` to `position: static`, and activates the slim sticky `.compact-live-bar` (`position: sticky; top: 0; z-index: 28`) carrying the live status dot + summary, optional queue badge, `Status` anchor (`#liveStatusRail`), and `Stop` button (`36px` min-height). Collapses `.workspace` to `1fr` (`12px 14px 24px` padding), caps `.track-list` at `460px` vertical scroll, and reflows `.dispatch-rail` (`scroll-margin-top: 58px`) into `repeat(auto-fit, minmax(280px, 1fr))`.
- **Container Queries (`@container`):** `.dispatch-directory` and `.emergency-bay` declare `container-type: inline-size`. At `@container (max-width: 820px)`, `.emergency-grid` collapses from `2` columns to `1fr`, stripping right borders and restoring bottom `#f0b6b6` dividers between stacked tiles. At `@container (max-width: 640px)`, `.directory-columns-head` and `.action-divider` hide, `.track-row` stacks to `1fr` (`10px 14px` padding), and `.track-actions` spans `100%` (`justify-content: space-between; flex-wrap: wrap`).
- **Mobile Phone Breakpoint (`max-width: 720px`):** Tightens `.command-bar-inner` (`9px 12px`) and `.workspace` (`10px 12px 22px`, `10px` gap); expands `.command-controls` to `100%` (full-width `.status-pill`, flex-growing `.volume-control`, equal-width `40px` min-height utility buttons); hides `.shortcut-hint` (`/`), bumps `#searchInput` to `1rem` (`42px` min-height, `42px` right padding); converts `.category-bar` to horizontal scrolling (`flex-wrap: nowrap; overflow-x: auto`, `36px` min-height tabs); wraps `.emergency-tile` actions full-width (`8px 11px`); raises `.btn-sm` to `38px` min-height; and forces `.dispatch-rail` to `1fr`.
- **Coarse Pointer Touch Targets (`@media (pointer: coarse)`):** Enforces `44px` minimum hit-target height on `.btn`, `.btn-sm`, `.cat-tab`, `.btn-compact-link`, and `.btn-compact-stop`, `40px x 40px` minimum on `.btn-icon`, and `28px` height on the volume slider.
- **Spacing Rhythm:** Built on tight clinical increments: `4px`–`5px` (icon button padding, `.pa-btn-pair` gap), `6px` (button internal gaps, category tab gap, `.action-group-pa` gap), `8px` (header control spacing, tile vertical padding, modal action gap), `12px` (directory/rail panel stack gap, row vertical gap), `16px` (workspace column gap, directory sheet horizontal padding, modal body padding), and `20px` (outer desktop horizontal gutter).

## Elevation & Depth

This system is **hairline-structured and tonally layered rather than floating**. Surfaces rely on crisp `1px` borders (`#cfd9e4`, `#e2e8f0`, `#f0b6b6`, `#9fd3d3`, `#f5c26b`) against the `#eaf0f5` mineral-slate tray to establish clear boundaries at zero blur cost, reserving shadows for subtle grounding on top-level frames and clear overlay separation on modals and toasts.

### Shadow Vocabulary
- **Frame Grounding (`--shadow-sm`):** `box-shadow: 0 1px 2px rgba(15, 41, 66, 0.06)` — Used on the command bar, `.compact-live-bar`, Emergency & Code bay, Announcement Directory sheet, and Live Rail panels.
- **Overlay Elevation (`--shadow-md`):** `box-shadow: 0 8px 24px rgba(15, 41, 66, 0.16)` — Used strictly on the floating Upload Clip modal (over an `rgba(15, 41, 66, 0.52)` backdrop) and the fixed bottom-right toast notification.
- **Active Broadcast & Preview Insets:** `box-shadow: inset 0 0 0 1px #9fd3d3` on `.track-row.is-playing`, `inset 0 0 0 1px #cbd5e1` on `.track-row.is-previewing:not(.is-playing)`, `inset 0 0 0 1px #c81e1e` on `.emergency-tile.is-playing`, and `inset 0 0 0 1px #fca5a5` on `.emergency-tile.is-previewing:not(.is-playing)` — Conveys active live broadcast or local audition state without shifting row geometry.

### Named Rules
**The Hairline Partition Rule.** Convey containment and grouping through `1px` structural borders and `#eaf0f5` / `#f6f8fb` / `#ffffff` tonal steps; reserve `--shadow-md` exclusively for true modal and toast overlays above the workspace.

## Shapes

The geometry is crisp, utilitarian, and rectangular—tight corner radii avoid playful pill distortion while subtly softening harsh right angles on high-touch clinical controls.

- **Outer Structural Containers (`6px` / `--radius`):** Applied to the `PA` brand monogram (`38px x 38px`), Emergency & Code bay, Announcement Directory sheet, Live Rail panels, `#wsReconnectBanner`, `#offlineAlert`, and Upload modal.
- **Interactive Controls & Inner Cards (`4px` / `--radius-sm`):** Applied to all `.btn` variants, `.btn-icon`, status pills, volume control pill, search input, category tabs, active `Now Playing` card, queue/history list items, modal form inputs, `#uploadError`, and toast notifications.
- **Micro-Badges & Inline Code (`3px`):** Applied to `.badge` (`IDLE`, `PLAYING`, `LOCAL ONLY`), `.playing-flag` (`LIVE`, `PLAYING`), `.previewing-flag` (`PREVIEW`), `.tag`, `.bay-count`, `.shortcut-hint` (`/`), and header `<code>` chips.
- **Status Indicator Dots (`50%`):** `8px x 8px` circular dots inside `.status-pill` and `9px x 9px` dots inside `.compact-live-bar`.
- **Flush Hairline Emergency Grid:** Inside `.emergency-grid`, tiles sit edge-to-edge (`border-radius: 0`) separated by shared `1px` right and bottom `#f0b6b6` dividers, automatically clearing outer edge borders via `:nth-child(2n)` and `:nth-last-child(-n + 2)` and spanning odd final tiles across both columns (`grid-column: 1 / -1`).
- **Inline SVG Iconography:** All UI icons share a `20x20` `viewBox`, `16px` base size (`14px` inside `.btn-sm`), `fill: none`, `stroke: currentColor`, `stroke-width: 1.7`, `stroke-linecap: round`, `stroke-linejoin: round` (with filled geometry only on the solid `Play` triangle and `Stop All` square).

## Components

Every component prioritizes instant legibility, unambiguous state feedback, and one-click confidence across desktop, tablet, and mobile clinical stations.

### Buttons
- **Shape:** Tight rectangular (`4px` radius), `1px` perimeter border, `6px` internal icon-to-label gap, `140ms ease` color/border/opacity transitions.
- **Primary (`Play on PA` / `#previewSendPaBtn` / Modal Submit):** `#0b6e6e` fill, `#ffffff` text, `#085555` border (`6px 12px` standard; `6px 10px` / `32px` min-height `.btn-sm` at `0.79rem`). Hover shifts to `#085555`.
- **Secondary (`Preview` / `Cancel` / Compact `Status` Link):** `#ffffff` fill, `#111d2c` text, `#cfd9e4` border (`6px 12px` standard; `6px 10px` `.btn-sm`; `6px 10px` / `36px` min-height `.btn-compact-link`). Hover shifts to `#f0f5fa` with `#aebdce` border.
- **Priority Interrupt (`Play Now`):** `#fffbeb` fill, `#92400e` text, `#e7a428` border (`6px 10px` `.btn-sm`). Hover shifts to `#fef3c7`.
- **Command Bar Utility (`Rescan` / `Upload Clip`):** `#173756` fill, `#f8fafc` text, `#2a537b` border (`6px 12px`). Hover shifts to `#1f476d` with `#3a6c9c` border.
- **Master Halt (`Stop All` / Compact `Stop`):** `#c81e1e` fill, `#ffffff` text, `#991b1b` border (`6px 13px` `.btn-stop`; `6px 10px` / `36px` min-height `.btn-compact-stop`). Hover shifts to `#991b1b`.
- **Disabled Lockout:** `#eef2f6` fill, `#475569` text, `#cbd5e1` border, `opacity: 1`, `cursor: not-allowed`.
- **Icon Button (`.btn-icon`):** Transparent rest state, `#56687a` icon, `5px` padding (`30px x 30px` min hit target, `40px x 40px` on coarse pointers); hover shifts to `#f6f8fb` and `#111d2c`.

### Chips
- **Receiver Status Pill:** `5px 10px` padding, `4px` radius, `0.8125rem` `600` weight tabular text with an `8px` dot and ellipsis truncation (`max-width: min(260px, 100%)`). Online uses `#ecfdf5` / `#065f46` / `#86efac` / `#10b981` dot; offline uses `#fef2f2` / `#7f1d1d` / `#f0b6b6` / `#c81e1e` dot.
- **Category Tabs:** `5px 9px` padding, `4px` radius, `0.78rem` `600` weight tabular text. Rest uses `#ffffff` / `#415366` / `#cfd9e4`; active fills `#0f2942` with `#ffffff` text. Urgent categories (`emergency`) tint `#fef2f2` / `#7f1d1d` / `#f0b6b6` at rest and `#b91c1c` / `#ffffff` when active.
- **Metadata Tags & Row Flags:** Tags use `1px 6px` padding, `3px` radius, `#f6f8fb` fill, `#e2e8f0` border, `#415366` text (`#56687a` monospace for file extensions). Active `LIVE`/`PLAYING` row flags fill `#0b6e6e` with `#ffffff` `0.68rem` bold uppercase monospace; auditioning `PREVIEW` flags (`.previewing-flag`) fill `#0f2942` with `#ffffff`.

### Cards / Containers
- **Pinned Emergency & Code Bay:** `6px` radius, `#fff8f8` fill, `1px solid #f0b6b6`, `--shadow-sm`, topped by a `#b91c1c` header bar (`7px 14px`) with warning triangle SVG and translucent count badge (`rgba(255,255,255,0.2)`). Tiles inside render a `2`-column flush hairline grid (`8px 12px`), collapsing to `1fr` at `@container (max-width: 820px)`.
- **Announcement Directory Sheet:** `6px` radius, `#ffffff` fill, `1px solid #cfd9e4`, `--shadow-sm`, stacking the header (`13px 16px 11px`), `#f6f8fb` category bar (`9px 16px`), `#f1f5f9` column header strip (`6px 16px`), and `9px 16px` `.track-row` entries. Currently auditioned rows receive `.is-previewing` (`#f1f5f9` fill, `inset 0 0 0 1px #cbd5e1`).
- **Live Rail Panels & Local Preview:** `6px` radius, `#ffffff` fill, `1px solid #cfd9e4`, `--shadow-sm`, with `#f6f8fb` headers (`9px 13px`) and `11px 13px` bodies. `.preview-panel` steps border contrast to `#aebdce` and pairs its `Play on PA` handoff button (`#previewSendPaBtn`) alongside the `Plays on this PC only — not broadcast on PA` note inside `.preview-footer`.
- **Workspace Alert Banners (`#wsReconnectBanner` / `#offlineAlert`):** Full-width (`grid-column: 1 / -1`), `6px` radius. `#wsReconnectBanner` uses `#fffbeb` fill, `#92400e` ink, `#f5c26b` border (`9px 12px`); `#offlineAlert` uses `#fef2f2` fill, `#7f1d1d` ink, `#f0b6b6` border (`10px 13px`).
- **Upload Modal & Inline Error (`#uploadError`) / Toast:** Modal (`max-width: 440px`, `6px` radius, `--shadow-md`) sits centered in an `rgba(15, 41, 66, 0.52)` backdrop and renders upload validation failures inline via `#uploadError` (`8px 10px`, `4px` radius, `#fef2f2` / `#f0b6b6` / `#7f1d1d`) rather than only a transient toast. Toast (`bottom: max(18px, env(safe-area-inset-bottom))`, `right: max(18px, env(safe-area-inset-right))`, `4px` radius, `10px 14px`, `--shadow-md`) renders `#0f2942` for confirmations and `#b91c1c` for errors.

### Inputs / Fields
- **Directory Search (`#searchInput`):** Full-width `4px`-radius input (`8px 40px 8px 34px`, `38px` min-height), `#f6f8fb` rest fill, `1px solid #cfd9e4`, `0.92rem` (`1rem` / `42px` min-height at `<= 720px`), paired with a left magnifying-glass icon (`#56687a`), a `/` `<kbd>` hint (`3px` radius, `right: 10px`) when empty, and `#clearSearchBtn` (`.btn-icon.search-clear`, `right: 6px`) when a query is present. Focus transitions to `#ffffff` fill, `#0b6e6e` border, and `2px` `#0b6e6e` `:focus-visible` outline (`outline-offset: 2px`).
- **PA Volume Slider:** Embedded inside a `#173756` command-bar pill (`5px 10px`, `1px solid #1d4063`), `84px` wide (`flex: 1` on `<= 720px`) with `accent-color: #2dd4bf` and a `3.1ch` right-aligned tabular monospace percentage readout.
- **Modal Select & File Inputs:** `8px 9px` padding, `4px` radius, `1px solid #cfd9e4`, `#ffffff` background, `0.86rem` text.

### Navigation
- **Adaptive Command Shell:** Top-pinned (`position: sticky; top: 0; z-index: 30`) `#0f2942` header on desktop (`>= 961px`, single-row at `>= 1221px`) containing the `PA` monogram, console title, library/target IP metadata, receiver status pill, volume slider, `Rescan`, `Upload Clip`, and `Stop All`. Focus rings inside the dark bar override to `#7dd3fc`. At `<= 960px`, `.command-bar` becomes `position: static` and `.compact-live-bar` pins sticky (`top: 0; z-index: 28`) with live status summary, optional queue badge, `Status` jump link (`#liveStatusRail`), and `Stop` button.
- **Category Tab Bar:** Horizontal tablist (`role="tablist"`) directly below the search input for single-click category filtering (`All`, routine folders, and flagged `emergency` categories), switching to smooth horizontal scrolling at `<= 720px`.

### ISMP Partitioned Action Group
The signature control cluster inside both `.emergency-tile` and `.track-row`. It physically separates `.action-group-safe` (white `Preview` button with headphone SVG) from `.action-group-pa` (teal `Play on PA` with play triangle + amber `Play Now` with lightning bolt, `6px` gap in rows and `5px` in emergency tiles) via a `1px` wide, `24px` tall `#cfd9e4` vertical `.action-divider` (`10px` gap on desktop). Above the table rows, `.directory-columns-head` mirrors this partition with explicit `Local Preview` and `Live PA Dispatch` column labels, collapsing at `@container (max-width: 640px)` while keeping `Preview` cleanly separated on the left of the stacked action row.

## Do's and Don'ts

### Do:
- **Do** keep silent local `Preview` visually separated from live PA controls across the `1px` `#cfd9e4` vertical partition and white vs. teal/amber color coding.
- **Do** disable `Play on PA`, `Play Now`, and `#previewSendPaBtn` using the solid lockout slate state (`#eef2f6` / `#475569` / `#cbd5e1` at `opacity: 1`) whenever `192.168.1.39` is offline while keeping `Preview` enabled.
- **Do** pin all `emergency`-matching categories into the crimson `#emergencyZone` bay at the top of the left workspace so urgent codes never require scrolling or clearing filters.
- **Do** apply `font-variant-numeric: tabular-nums` to all live counts, timestamps, status pills, and volume percentages, and use `#7dd3fc` `:focus-visible` outlines inside the `#0f2942` command bar.
- **Do** preserve `44px` minimum hit targets under `@media (pointer: coarse)`, keep `#clearSearchBtn` mutually exclusive with the `/` shortcut hint inside `#searchInput`, and keep all `20x20` inline SVG icons at `1.7px` round-cap/join strokes without external libraries.

### Don't:
- **Don't** style `Preview`, `Play on PA`, and `Play Now` with identical button fills, or place `Play Now` immediately adjacent to `Preview` without the `Play on PA` buffer and vertical divider.
- **Don't** apply red (`#b91c1c` / `#c81e1e`) to non-emergency routine controls, inactive category tabs, or informational panels.
- **Don't** use blurry glassmorphism, heavy drop shadows on workspace cards (`--shadow-sm` only), or rounded pill (`999px`) button corners that soften the clinical grid.
- **Don't** hide `Stop All`, receiver health, or master PA volume behind menus or below the fold on desktop (`>= 961px`) viewports, or omit the sticky `.compact-live-bar` at `<= 960px`.
- **Don't** drop CSS custom properties or introduce a frontend build step that breaks direct static serving from `server/static/`.
