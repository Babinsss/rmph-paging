---
version: 1
slug: "server-static-index-html"
primary_target: "server/static/index.html"
related_targets: ["server/static/styles.css","server/static/app.js"]
---

# Surface Brief: RMPH LAN Paging Console

- **Target:** `server/static/index.html` (with `server/static/styles.css` and `server/static/app.js`)
- **Visitor Mode:** `operate`
- **Audience & Job:** Hospital/clinic operators and nurses on shared ward and reception PCs (`192.168.1.x`) dispatching standardized pre-recorded audio announcements and emergency codes to the `192.168.1.39` PA amplifier while monitoring live PA state.
- **Primary Actions & Constraints:** Search clips (`/`), filter by category, preview locally (`Preview`, always available even when `.39` is offline), dispatch to PA queue (`Play on PA`), priority interrupt (`Now`), adjust master volume, halt all playback (`Stop All`), rescan `E:\PAGING`, and upload clips. Core controls (`Search /`, `Stop All`, `Volume`, `Receiver Status`) must remain permanently visible above the fold. PA dispatch buttons disable cleanly when the receiver is offline while local preview stays active.

## Direction contract

- **THESIS:** An error-proofed Unit-Dose Clinical Dispatch console that replaces generic SaaS card grids with a strict hospital command shell, a dedicated pinned Emergency/Code bay, and physically separated silent-preview vs. live-PA action groups.
- **OWN-WORLD:** Deep medical-navy command bar (`#0f2942`) anchored over a cool mineral-slate workspace tray (`#eaf0f5`) holding crisp clinical-white label panels (`#ffffff`), crimson emergency bay (`#b91c1c` / `#fff8f8`), teal live-PA actions (`#0b6e6e`), amber priority-interrupt warnings (`#b45309`), hairline `#d4dde7` structural rules, tabular numerals, and drawn 1.5px stroke SVG iconography. Signature move: ISMP-inspired high-alert action separation (hairline-partitioned safe `Preview` vs. live `Play on PA` / `Now` controls with offline lockout) paired with a pinned Emergency/Code dispatch strip.
- **STORY:** An operator sees receiver health, volume, search, and `Stop All` immediately in the top command bar, spots pinned Emergency/Code clips at the top of the workspace without hunting, verifies any unfamiliar clip safely via `Preview`, dispatches or interrupts with one confident click, and tracks `Now Playing`, `Up Next`, and `Recent Broadcasts` in the adjacent live rail.
- **FIRST VIEWPORT:** Sticky 60px medical-navy command header (`brand`, `E:\PAGING → 192.168.1.39`, receiver status pill, volume control, Rescan, Upload, Stop All) above a `minmax(0, 1fr) 372px` asymmetric two-column workspace: left column holds the pinned Emergency/Code strip (`#emergencyZone`) above the Search + Category tab bar and dense tabular clip rows (`#trackGrid`); right column holds `Now Playing on PA`, `Up Next Queue`, `Local Browser Preview`, and `Recent Broadcasts` without scrolling core controls off-screen.
- **FORM:** Unit-Dose Clinical Dispatch (candidate 5 of 7 on the ordered grounded list); `seed:31ccdf75c2c0767c`.
- **FINISH:** unreviewed and undocumented is unfinished; this build ends with the finish review, the verdict, DESIGN.md, and every shipping raster carrying its provenance
