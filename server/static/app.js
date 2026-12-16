const state = {
  library: { categories: [], tracks: [], total: 0 },
  libraryVersion: 0,
  lastTrackRenderKey: null,
  activeCategory: "ALL",
  searchQuery: "",
  previewRelPath: null,
  serverState: {
    receiver_online: false,
    receiver_info: null,
    status: "idle",
    volume: 85,
    current_job: null,
    queue: [],
    history: [],
    last_error: null,
  },
  ws: null,
  volumeDebounce: null,
  wsEverOpened: false,
};

const els = {
  receiverStatus: document.getElementById("receiverStatus"),
  receiverStatusText: document.getElementById("receiverStatusText"),
  compactLiveDot: document.getElementById("compactLiveDot"),
  compactLiveText: document.getElementById("compactLiveText"),
  compactQueuePill: document.getElementById("compactQueuePill"),
  compactNextBtn: document.getElementById("compactNextBtn"),
  compactStopCurrentBtn: document.getElementById("compactStopCurrentBtn"),
  compactStopBtn: document.getElementById("compactStopBtn"),
  wsReconnectBanner: document.getElementById("wsReconnectBanner"),
  volumeSlider: document.getElementById("volumeSlider"),
  volumeValue: document.getElementById("volumeValue"),
  rescanBtn: document.getElementById("rescanBtn"),
  stopAllBtn: document.getElementById("stopAllBtn"),
  searchInput: document.getElementById("searchInput"),
  clearSearchBtn: document.getElementById("clearSearchBtn"),
  searchShortcutHint: document.getElementById("searchShortcutHint"),
  trackCount: document.getElementById("trackCount"),
  categoryBar: document.getElementById("categoryBar"),
  emergencyZone: document.getElementById("emergencyZone"),
  emergencyCountBadge: document.getElementById("emergencyCountBadge"),
  emergencyGrid: document.getElementById("emergencyGrid"),
  trackGrid: document.getElementById("trackGrid"),
  offlineAlert: document.getElementById("offlineAlert"),
  playStateBadge: document.getElementById("playStateBadge"),
  nowPlayingBox: document.getElementById("nowPlayingBox"),
  queueCountBadge: document.getElementById("queueCountBadge"),
  queueList: document.getElementById("queueList"),
  historyList: document.getElementById("historyList"),
  localPreviewCard: document.getElementById("localPreviewCard"),
  previewEmptyMsg: document.getElementById("previewEmptyMsg"),
  previewPlayerWrap: document.getElementById("previewPlayerWrap"),
  previewTitle: document.getElementById("previewTitle"),
  previewAudio: document.getElementById("previewAudio"),
  previewSendPaBtn: document.getElementById("previewSendPaBtn"),
  closePreviewBtn: document.getElementById("closePreviewBtn"),
  openUploadBtn: document.getElementById("openUploadBtn"),
  uploadModal: document.getElementById("uploadModal"),
  closeUploadBtn: document.getElementById("closeUploadBtn"),
  cancelUploadBtn: document.getElementById("cancelUploadBtn"),
  uploadForm: document.getElementById("uploadForm"),
  uploadError: document.getElementById("uploadError"),
  uploadCategory: document.getElementById("uploadCategory"),
  uploadFile: document.getElementById("uploadFile"),
  submitUploadBtn: document.getElementById("submitUploadBtn"),
  toast: document.getElementById("toast"),
};

const ICONS = {
  preview:
    '<svg class="icon" viewBox="0 0 20 20" aria-hidden="true"><path d="M4 11.5V10a6 6 0 1 1 12 0v1.5" /><rect x="3" y="11" width="3" height="5" rx="1" /><rect x="14" y="11" width="3" height="5" rx="1" /></svg>',
  play:
    '<svg class="icon" viewBox="0 0 20 20" aria-hidden="true"><polygon points="6,4.5 16,10 6,15.5" fill="currentColor" stroke="none" /></svg>',
  next:
    '<svg class="icon" viewBox="0 0 20 20" aria-hidden="true"><polygon points="4.5,5 12,10 4.5,15" fill="currentColor" stroke="none" /><path d="M14.5 5v10" /></svg>',
  stop:
    '<svg class="icon" viewBox="0 0 20 20" aria-hidden="true"><rect x="5" y="5" width="10" height="10" rx="1.5" fill="currentColor" stroke="none" /></svg>',
  interrupt:
    '<svg class="icon" viewBox="0 0 20 20" aria-hidden="true"><path d="M11 2.8 4.8 11H10l-1 6.2L15.2 9H10l1-6.2Z" /></svg>',
  remove:
    '<svg class="icon" viewBox="0 0 20 20" aria-hidden="true"><path d="M5.5 5.5 14.5 14.5" /><path d="M14.5 5.5 5.5 14.5" /></svg>',
};

let toastTimer = null;
function showToast(message, isError = false) {
  els.toast.textContent = message;
  els.toast.classList.toggle("error", isError);
  els.toast.classList.remove("hidden");
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => els.toast.classList.add("hidden"), 3600);
}

async function apiJson(url, options = {}) {
  const res = await fetch(url, options);
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    throw new Error(data.detail || `Request failed (${res.status})`);
  }
  return data;
}

function escapeHtml(str) {
  return String(str ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

function isEmergencyCategory(category) {
  return String(category || "").toLowerCase().includes("emergency");
}

function formatOutcome(outcome) {
  const raw = String(outcome || "");
  if (raw === "completed") return "Completed";
  if (raw === "paused_by_priority") return "Paused for page (auto-resume)";
  if (raw === "interrupted_priority") return "Interrupted (priority)";
  if (raw === "interrupted_receiver_offline") return "Interrupted (PA offline)";
  if (raw.startsWith("skipped_by_")) return `Skipped by ${raw.slice("skipped_by_".length)}`;
  if (raw.startsWith("stopped_current_by_")) {
    return `Stopped track by ${raw.slice("stopped_current_by_".length)}`;
  }
  if (raw.startsWith("stopped_by_")) return `Stopped by ${raw.slice("stopped_by_".length)}`;
  return raw;
}

function formatResumeTime(seconds) {
  const total = Math.max(0, Math.floor(Number(seconds) || 0));
  const hrs = Math.floor(total / 3600);
  const mins = Math.floor((total % 3600) / 60);
  const secs = total % 60;
  const mm = hrs > 0 ? String(mins).padStart(2, "0") : String(mins);
  const ss = String(secs).padStart(2, "0");
  return hrs > 0 ? `${hrs}:${mm}:${ss}` : `${mm}:${ss}`;
}

function updateSearchControls() {
  const hasQuery = state.searchQuery.trim().length > 0;
  els.clearSearchBtn.classList.toggle("hidden", !hasQuery);
  els.searchShortcutHint.classList.toggle("hidden", hasQuery);
}

function resetFilters() {
  state.activeCategory = "ALL";
  state.searchQuery = "";
  els.searchInput.value = "";
  updateSearchControls();
  renderCategories();
  renderTracks();
  els.searchInput.focus();
}

function renderCategories() {
  const cats = state.library.categories || [];
  const pills = [
    { name: "ALL", label: `All (${state.library.total || 0})` },
    ...cats.map((c) => ({ name: c.name, label: `${c.name} (${c.count})` })),
  ];

  els.categoryBar.innerHTML = "";
  for (const p of pills) {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "cat-tab";
    btn.setAttribute("role", "tab");
    const isActive = p.name === state.activeCategory;
    btn.setAttribute("aria-selected", isActive ? "true" : "false");
    if (isActive) btn.classList.add("active");
    if (isEmergencyCategory(p.name)) btn.classList.add("urgent");
    btn.textContent = p.label;
    btn.addEventListener("click", () => {
      state.activeCategory = p.name;
      renderCategories();
      renderTracks();
    });
    els.categoryBar.appendChild(btn);
  }

  // Populate upload category dropdown
  const prevUploadCat = els.uploadCategory.value;
  els.uploadCategory.innerHTML = "";
  const rootOpt = document.createElement("option");
  rootOpt.value = "General / Root";
  rootOpt.textContent = "General / Root (E:\\PAGING)";
  els.uploadCategory.appendChild(rootOpt);

  for (const c of cats) {
    if (c.name === "General / Root") continue;
    const opt = document.createElement("option");
    opt.value = c.name;
    opt.textContent = c.name;
    els.uploadCategory.appendChild(opt);
  }
  if (prevUploadCat) {
    els.uploadCategory.value = prevUploadCat;
  }
}

function matchesSearch(track, query) {
  if (!query) return true;
  return (
    track.title.toLowerCase().includes(query) ||
    track.category.toLowerCase().includes(query) ||
    (track.subcategory && track.subcategory.toLowerCase().includes(query)) ||
    track.filename.toLowerCase().includes(query)
  );
}

function getFilteredTracks() {
  const q = state.searchQuery.trim().toLowerCase();
  return (state.library.tracks || []).filter((t) => {
    if (state.activeCategory !== "ALL" && t.category !== state.activeCategory) {
      return false;
    }
    return matchesSearch(t, q);
  });
}

function bindTrackActionHandlers(container, track) {
  const playBtn = container.querySelector(".btn-play-main");
  const interruptBtn = container.querySelector(".btn-interrupt");
  const previewBtn = container.querySelector(".btn-preview");

  playBtn.addEventListener("click", () => triggerPlay(track, false, playBtn));
  interruptBtn.addEventListener("click", () => triggerPlay(track, true, interruptBtn));
  previewBtn.addEventListener("click", () => previewLocally(track));
}

function renderEmergencyBay() {
  const emergencyTracks = (state.library.tracks || []).filter((t) =>
    isEmergencyCategory(t.category)
  );
  if (emergencyTracks.length === 0) {
    els.emergencyZone.classList.add("hidden");
    return;
  }

  els.emergencyZone.classList.remove("hidden");
  els.emergencyCountBadge.textContent = String(emergencyTracks.length);
  els.emergencyGrid.innerHTML = "";

  const currentPath = state.serverState.current_job?.rel_path;
  const receiverOnline = Boolean(state.serverState.receiver_online);
  const paDisabledAttr = receiverOnline ? "" : "disabled";
  const paPlayTitle = receiverOnline
    ? "Queue alert on PA amplifier"
    : "PA receiver (192.168.1.39) is offline";
  const paNowTitle = receiverOnline
    ? "Interrupt active PA audio and broadcast immediately"
    : "PA receiver (192.168.1.39) is offline";

  for (const track of emergencyTracks) {
    const tile = document.createElement("div");
    tile.className = "emergency-tile";
    if (currentPath === track.rel_path) {
      tile.classList.add("is-playing");
    } else if (state.previewRelPath === track.rel_path) {
      tile.classList.add("is-previewing");
    }

    const subTag = track.subcategory
      ? `<span class="tag">${escapeHtml(track.subcategory)}</span>`
      : "";
    const statusFlag =
      currentPath === track.rel_path
        ? '<span class="playing-flag">LIVE</span>'
        : state.previewRelPath === track.rel_path
          ? '<span class="previewing-flag">PREVIEW</span>'
          : "";

    tile.innerHTML = `
      <div class="emergency-tile-head">
        <div class="emergency-tile-info">
          <span class="emergency-tile-title">${escapeHtml(track.title)}</span>
          ${subTag}
        </div>
        ${statusFlag}
      </div>
      <div class="emergency-tile-actions">
        <button type="button" class="btn btn-secondary btn-sm btn-preview" aria-label="Preview ${escapeHtml(track.title)} locally" title="Preview quietly on this PC only">
          ${ICONS.preview}<span>Preview</span>
        </button>
        <span class="action-divider" aria-hidden="true"></span>
        <div class="pa-btn-pair">
          <button type="button" class="btn btn-primary btn-sm btn-play-main" ${paDisabledAttr} aria-label="Play ${escapeHtml(track.title)} on PA" title="${paPlayTitle}">
            ${ICONS.play}<span>Play on PA</span>
          </button>
          <button type="button" class="btn btn-interrupt btn-sm" ${paDisabledAttr} aria-label="Play ${escapeHtml(track.title)} immediately on PA, interrupting current playback" title="${paNowTitle}">
            ${ICONS.interrupt}<span>Play Now</span>
          </button>
        </div>
      </div>
    `;

    bindTrackActionHandlers(tile, track);
    els.emergencyGrid.appendChild(tile);
  }
}

function getTrackRenderKey() {
  return JSON.stringify([
    state.libraryVersion,
    state.activeCategory,
    state.searchQuery.trim().toLowerCase(),
    Boolean(state.serverState.receiver_online),
    state.serverState.current_job?.rel_path || null,
    state.previewRelPath || null,
  ]);
}

function renderTracks(force = false) {
  const renderKey = getTrackRenderKey();
  if (!force && renderKey === state.lastTrackRenderKey) {
    return;
  }
  state.lastTrackRenderKey = renderKey;

  renderEmergencyBay();

  const filtered = getFilteredTracks();
  const total = state.library.total || 0;
  els.trackCount.textContent =
    filtered.length === total
      ? `${total} clip${total === 1 ? "" : "s"}`
      : `${filtered.length} of ${total} clips`;

  const currentPath = state.serverState.current_job?.rel_path;
  const receiverOnline = Boolean(state.serverState.receiver_online);
  const paDisabledAttr = receiverOnline ? "" : "disabled";
  const paPlayTitle = receiverOnline
    ? "Queue announcement on PA amplifier"
    : "PA receiver (192.168.1.39) is offline";
  const paNowTitle = receiverOnline
    ? "Interrupt current playback and play immediately on PA"
    : "PA receiver (192.168.1.39) is offline";

  els.trackGrid.innerHTML = "";

  if (filtered.length === 0) {
    const emptyWrap = document.createElement("div");
    emptyWrap.className = "empty-directory";
    const activeCatLabel =
      state.activeCategory === "ALL" ? "all categories" : `"${state.activeCategory}"`;
    const msg = state.searchQuery.trim()
      ? `No audio clips match "${state.searchQuery.trim()}" in ${activeCatLabel}.`
      : `No audio clips found in ${activeCatLabel}.`;
    emptyWrap.innerHTML = `<p>${escapeHtml(msg)}</p>`;
    const resetBtn = document.createElement("button");
    resetBtn.type = "button";
    resetBtn.className = "btn btn-secondary btn-sm";
    resetBtn.textContent = "Clear Search & Show All";
    resetBtn.addEventListener("click", resetFilters);
    emptyWrap.appendChild(resetBtn);
    els.trackGrid.appendChild(emptyWrap);
    return;
  }

  for (const track of filtered) {
    const row = document.createElement("div");
    row.className = "track-row";
    if (isEmergencyCategory(track.category)) {
      row.classList.add("is-emergency");
    }
    if (currentPath === track.rel_path) {
      row.classList.add("is-playing");
    } else if (state.previewRelPath === track.rel_path) {
      row.classList.add("is-previewing");
    }

    const subBadge = track.subcategory
      ? `<span class="tag">${escapeHtml(track.subcategory)}</span>`
      : "";
    const statusBadge =
      currentPath === track.rel_path
        ? '<span class="playing-flag">PLAYING</span>'
        : state.previewRelPath === track.rel_path
          ? '<span class="previewing-flag">PREVIEW</span>'
          : "";

    row.innerHTML = `
      <div class="track-info">
        <div class="track-title-line">
          <span class="track-title">${escapeHtml(track.title)}</span>
          ${statusBadge}
        </div>
        <div class="track-meta">
          <span class="tag">${escapeHtml(track.category)}</span>
          ${subBadge}
          <span class="tag tag-ext">${escapeHtml(track.extension)}</span>
        </div>
      </div>
      <div class="track-actions">
        <div class="action-group-safe">
          <button type="button" class="btn btn-secondary btn-sm btn-preview" aria-label="Preview ${escapeHtml(track.title)} locally" title="Preview quietly on this workstation only">
            ${ICONS.preview}<span>Preview</span>
          </button>
        </div>
        <span class="action-divider" aria-hidden="true"></span>
        <div class="action-group-pa">
          <button type="button" class="btn btn-primary btn-sm btn-play-main" ${paDisabledAttr} aria-label="Play ${escapeHtml(track.title)} on PA" title="${paPlayTitle}">
            ${ICONS.play}<span>Play on PA</span>
          </button>
          <button type="button" class="btn btn-interrupt btn-sm" ${paDisabledAttr} aria-label="Play ${escapeHtml(track.title)} immediately on PA, interrupting current playback" title="${paNowTitle}">
            ${ICONS.interrupt}<span>Play Now</span>
          </button>
        </div>
      </div>
    `;

    bindTrackActionHandlers(row, track);
    els.trackGrid.appendChild(row);
  }
}

function updatePreviewActionState() {
  const previewTrack = (state.library.tracks || []).find(
    (t) => t.rel_path === state.previewRelPath
  );
  const receiverOnline = Boolean(state.serverState.receiver_online);
  els.previewSendPaBtn.disabled = !receiverOnline || !previewTrack;
  els.previewSendPaBtn.title = receiverOnline
    ? "Send this previewed clip to PA queue"
    : "PA receiver (192.168.1.39) is offline";
}

function renderServerState() {
  const s = state.serverState;

  // Receiver badge & offline banner
  if (s.receiver_online) {
    const ip = s.receiver_info?.ip || "192.168.1.39";
    const dev = s.receiver_info?.device_name || "Speakers";
    const fullLabel = `PA Online • ${ip} (${dev})`;
    els.receiverStatus.className = "status-pill online";
    els.receiverStatus.title = fullLabel;
    els.receiverStatusText.textContent = fullLabel;
    els.offlineAlert.classList.add("hidden");
    els.compactLiveDot.className = "compact-dot online";
  } else {
    const offlineLabel = "PA Receiver Offline (192.168.1.39)";
    els.receiverStatus.className = "status-pill offline";
    els.receiverStatus.title = offlineLabel;
    els.receiverStatusText.textContent = offlineLabel;
    els.offlineAlert.classList.remove("hidden");
    els.compactLiveDot.className = "compact-dot offline";
  }

  // Volume
  if (document.activeElement !== els.volumeSlider) {
    els.volumeSlider.value = s.volume ?? 85;
  }
  els.volumeValue.textContent = `${s.volume ?? 85}%`;

  // Now playing & compact mobile/tablet status bar
  const queue = s.queue || [];
  const receiverOnline = Boolean(s.receiver_online);
  if (s.current_job) {
    const canSkip = receiverOnline && queue.length > 0;
    const nextTitle = !receiverOnline
      ? "PA receiver (192.168.1.39) is offline"
      : queue.length === 0
        ? "No track waiting in Up Next Queue"
        : "Skip current song and play next item in queue";
    els.playStateBadge.className = "badge badge-playing";
    els.playStateBadge.textContent = "PLAYING";
    els.nowPlayingBox.className = "now-playing-active";
    els.nowPlayingBox.innerHTML = `
      <div class="np-title">${escapeHtml(s.current_job.title)}</div>
      <div class="np-meta">
        ${escapeHtml(s.current_job.category)} &bull; Requested by ${escapeHtml(s.current_job.requested_by)}
      </div>
      <div class="np-controls">
        <button id="nextTrackBtn" type="button" class="btn btn-primary btn-sm" ${canSkip ? "" : "disabled"} title="${nextTitle}">
          ${ICONS.next}<span>Next</span>
        </button>
        <button id="stopCurrentBtn" type="button" class="btn btn-secondary btn-sm" title="Stop current song only — keeps Up Next Queue intact">
          ${ICONS.stop}<span>Stop Track</span>
        </button>
      </div>
    `;
    const nextBtn = document.getElementById("nextTrackBtn");
    const stopCurrentBtn = document.getElementById("stopCurrentBtn");
    nextBtn.addEventListener("click", () => skipToNextTrack(nextBtn));
    stopCurrentBtn.addEventListener("click", () => stopCurrentTrack(stopCurrentBtn));
    els.compactStopCurrentBtn.classList.remove("hidden");
    els.compactStopCurrentBtn.disabled = false;
    els.compactLiveText.textContent = `Playing: ${s.current_job.title}`;
  } else if (queue.length > 0) {
    els.compactStopCurrentBtn.classList.add("hidden");
    els.playStateBadge.className = "badge badge-idle";
    els.playStateBadge.textContent = "PAUSED";
    els.nowPlayingBox.className = "now-playing-paused";
    els.nowPlayingBox.innerHTML = `
      <p>${queue.length} queued announcement${queue.length === 1 ? "" : "s"} waiting.</p>
      <button id="resumeQueueBtn" type="button" class="btn btn-primary btn-sm" ${receiverOnline ? "" : "disabled"} title="${receiverOnline ? "Play the next track in Up Next Queue" : "PA receiver (192.168.1.39) is offline"}">
        ${ICONS.next}<span>Play Next</span>
      </button>
    `;
    const resumeBtn = document.getElementById("resumeQueueBtn");
    resumeBtn.addEventListener("click", () => skipToNextTrack(resumeBtn));
    els.compactLiveText.textContent = receiverOnline
      ? `Paused (${queue.length} queued)`
      : "PA Offline — Local Preview Active";
  } else {
    els.compactStopCurrentBtn.classList.add("hidden");
    els.playStateBadge.className = "badge badge-idle";
    els.playStateBadge.textContent = "IDLE";
    els.nowPlayingBox.className = "now-playing-empty";
    els.nowPlayingBox.innerHTML =
      'Ready. Select an announcement to play on <code>192.168.1.39</code>.';
    els.compactLiveText.textContent = receiverOnline
      ? "PA Ready (Idle)"
      : "PA Offline — Local Preview Active";
  }

  if (queue.length > 0) {
    els.compactQueuePill.textContent = `${queue.length} queued`;
    els.compactQueuePill.classList.remove("hidden");
    els.compactNextBtn.classList.remove("hidden");
    els.compactNextBtn.disabled = !receiverOnline;
    els.compactNextBtn.title = receiverOnline
      ? s.current_job
        ? "Skip current song and play next in queue"
        : "Play next song in queue"
      : "PA receiver (192.168.1.39) is offline";
  } else {
    els.compactQueuePill.classList.add("hidden");
    els.compactNextBtn.classList.add("hidden");
  }

  // Queue
  els.queueCountBadge.textContent = String(queue.length);
  els.queueList.innerHTML = "";
  if (queue.length === 0) {
    els.queueList.innerHTML = '<li class="muted-empty">Queue is empty.</li>';
  } else {
    for (const item of queue) {
      const li = document.createElement("li");
      li.className = "queue-item";
      const resumeNote =
        Number(item.start_sec) > 0
          ? ` &bull; Resumes at ${formatResumeTime(item.start_sec)}`
          : "";
      li.innerHTML = `
        <div>
          <div class="queue-item-title">${escapeHtml(item.title)}</div>
          <div class="queue-item-sub">${escapeHtml(item.category)} &bull; from ${escapeHtml(item.requested_by)}${resumeNote}</div>
        </div>
        <button type="button" class="btn-icon" aria-label="Remove ${escapeHtml(item.title)} from queue" title="Remove from queue">
          ${ICONS.remove}
        </button>
      `;
      li.querySelector("button").addEventListener("click", () => removeQueueItem(item.job_id));
      els.queueList.appendChild(li);
    }
  }

  // History
  const history = s.history || [];
  els.historyList.innerHTML = "";
  if (history.length === 0) {
    els.historyList.innerHTML = '<li class="muted-empty">No broadcasts yet this session.</li>';
  } else {
    for (const h of history) {
      const li = document.createElement("li");
      li.className = "history-item";
      li.innerHTML = `
        <div class="queue-item-title">${escapeHtml(h.title)}</div>
        <div class="history-item-sub">${escapeHtml(h.played_at)} &bull; ${escapeHtml(h.requested_by)} &bull; ${escapeHtml(formatOutcome(h.outcome))}</div>
      `;
      els.historyList.appendChild(li);
    }
  }

  updatePreviewActionState();
  renderTracks();
}

async function triggerPlay(track, interrupt, sourceBtn = null) {
  if (!state.serverState.receiver_online) {
    showToast("PA Receiver (192.168.1.39) is offline. Use Preview for local playback.", true);
    return;
  }
  if (sourceBtn) {
    sourceBtn.disabled = true;
    sourceBtn.setAttribute("aria-busy", "true");
  }
  try {
    await apiJson("/api/play", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ rel_path: track.rel_path, interrupt }),
    });
    showToast(interrupt ? `Interrupting PA with: ${track.title}` : `Sent to PA: ${track.title}`);
  } catch (err) {
    showToast(err.message, true);
  } finally {
    if (sourceBtn) {
      sourceBtn.removeAttribute("aria-busy");
      sourceBtn.disabled = !state.serverState.receiver_online;
    }
  }
}

async function stopAllPlayback(triggerBtn) {
  if (triggerBtn) {
    triggerBtn.disabled = true;
    triggerBtn.setAttribute("aria-busy", "true");
  }
  try {
    await apiJson("/api/stop", { method: "POST" });
    showToast("Stopped PA playback and cleared queue.");
  } catch (err) {
    showToast(err.message, true);
  } finally {
    if (triggerBtn) {
      triggerBtn.removeAttribute("aria-busy");
      triggerBtn.disabled = false;
    }
  }
}

async function stopCurrentTrack(triggerBtn) {
  if (triggerBtn) {
    triggerBtn.disabled = true;
    triggerBtn.setAttribute("aria-busy", "true");
  }
  try {
    const res = await apiJson("/api/stop-current", { method: "POST" });
    const kept = res.queue_remaining || 0;
    showToast(
      kept > 0
        ? `Stopped current track. ${kept} queued item${kept === 1 ? "" : "s"} preserved.`
        : "Stopped current PA playback."
    );
  } catch (err) {
    const msg = String(err.message || "");
    if (msg.includes("404") || msg.includes("Not Found")) {
      showToast("Restart the paging server (start_paging_server.bat) to activate Stop Track.", true);
    } else {
      showToast(msg, true);
    }
  } finally {
    if (triggerBtn) {
      triggerBtn.removeAttribute("aria-busy");
      triggerBtn.disabled = !state.serverState.current_job;
    }
  }
}

async function skipToNextTrack(triggerBtn) {
  if (!state.serverState.receiver_online) {
    showToast("PA Receiver (192.168.1.39) is offline.", true);
    return;
  }
  if (triggerBtn) {
    triggerBtn.disabled = true;
    triggerBtn.setAttribute("aria-busy", "true");
  }
  try {
    const res = await apiJson("/api/next", { method: "POST" });
    if (res.current_job?.title) {
      showToast(`Playing next: ${res.current_job.title}`);
    } else {
      showToast("Skipped current track; queue is now empty.");
    }
  } catch (err) {
    const msg = String(err.message || "");
    if (msg.includes("404") || msg.includes("Not Found")) {
      showToast("Restart the paging server (start_paging_server.bat) to activate Next.", true);
    } else {
      showToast(msg, true);
    }
  } finally {
    if (triggerBtn) {
      triggerBtn.removeAttribute("aria-busy");
      const qLen = (state.serverState.queue || []).length;
      triggerBtn.disabled = !state.serverState.receiver_online || qLen === 0;
    }
  }
}

async function removeQueueItem(jobId) {
  try {
    await apiJson(`/api/queue/${encodeURIComponent(jobId)}`, { method: "DELETE" });
  } catch (err) {
    showToast(err.message, true);
  }
}

function previewLocally(track) {
  state.previewRelPath = track.rel_path;
  els.previewEmptyMsg.classList.add("hidden");
  els.previewPlayerWrap.classList.remove("hidden");
  els.closePreviewBtn.classList.remove("hidden");
  els.previewTitle.textContent = `${track.title} (${track.category})`;
  els.previewAudio.src = track.file_url;
  els.previewAudio.play().catch(() => {});
  updatePreviewActionState();
  renderTracks();
}

async function loadLibrary() {
  const data = await apiJson("/api/library");
  state.library = data;
  state.libraryVersion += 1;
  renderCategories();
  renderTracks(true);
}

function connectWebSocket() {
  const proto = location.protocol === "https:" ? "wss" : "ws";
  const ws = new WebSocket(`${proto}://${location.host}/ws/dashboard`);
  state.ws = ws;

  ws.onopen = () => {
    state.wsEverOpened = true;
    els.wsReconnectBanner.classList.add("hidden");
  };

  ws.onmessage = (event) => {
    try {
      const msg = JSON.parse(event.data);
      if (msg.type === "state") {
        const prevErr = state.serverState.last_error;
        state.serverState = msg;
        renderServerState();
        if (msg.last_error && msg.last_error !== prevErr) {
          showToast(msg.last_error, true);
        }
      }
    } catch (_) {}
  };

  ws.onclose = () => {
    if (state.wsEverOpened) {
      els.wsReconnectBanner.classList.remove("hidden");
    }
    setTimeout(connectWebSocket, 2500);
  };
}

// Event bindings
els.searchInput.addEventListener("input", (e) => {
  state.searchQuery = e.target.value;
  updateSearchControls();
  renderTracks();
});

els.clearSearchBtn.addEventListener("click", () => {
  state.searchQuery = "";
  els.searchInput.value = "";
  updateSearchControls();
  renderTracks();
  els.searchInput.focus();
});

document.addEventListener("keydown", (e) => {
  if (e.key === "Escape" && !els.uploadModal.classList.contains("hidden")) {
    setUploadOpen(false);
    return;
  }
  if (
    e.key === "/" &&
    document.activeElement !== els.searchInput &&
    els.uploadModal.classList.contains("hidden")
  ) {
    e.preventDefault();
    els.searchInput.focus();
  } else if (e.key === "Escape" && document.activeElement === els.searchInput) {
    els.searchInput.value = "";
    state.searchQuery = "";
    updateSearchControls();
    els.searchInput.blur();
    renderTracks();
  }
});

els.volumeSlider.addEventListener("input", (e) => {
  const vol = Number(e.target.value);
  els.volumeValue.textContent = `${vol}%`;
  clearTimeout(state.volumeDebounce);
  state.volumeDebounce = setTimeout(async () => {
    try {
      await apiJson("/api/volume", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ volume: vol }),
      });
    } catch (err) {
      showToast(err.message, true);
    }
  }, 150);
});

els.stopAllBtn.addEventListener("click", () => stopAllPlayback(els.stopAllBtn));
els.compactNextBtn.addEventListener("click", () => skipToNextTrack(els.compactNextBtn));
els.compactStopCurrentBtn.addEventListener("click", () => stopCurrentTrack(els.compactStopCurrentBtn));
els.compactStopBtn.addEventListener("click", () => stopAllPlayback(els.compactStopBtn));

els.rescanBtn.addEventListener("click", async () => {
  els.rescanBtn.disabled = true;
  els.rescanBtn.setAttribute("aria-busy", "true");
  try {
    const data = await apiJson("/api/library/rescan", { method: "POST" });
    state.library = data;
    state.libraryVersion += 1;
    renderCategories();
    renderTracks(true);
    showToast(`Rescanned E:\\PAGING (${data.total} clips found).`);
  } catch (err) {
    showToast(err.message, true);
  } finally {
    els.rescanBtn.removeAttribute("aria-busy");
    els.rescanBtn.disabled = false;
  }
});

els.previewSendPaBtn.addEventListener("click", () => {
  const track = (state.library.tracks || []).find(
    (t) => t.rel_path === state.previewRelPath
  );
  if (track) {
    triggerPlay(track, false, els.previewSendPaBtn);
  }
});

els.closePreviewBtn.addEventListener("click", () => {
  state.previewRelPath = null;
  els.previewAudio.pause();
  els.previewAudio.src = "";
  els.previewPlayerWrap.classList.add("hidden");
  els.closePreviewBtn.classList.add("hidden");
  els.previewEmptyMsg.classList.remove("hidden");
  updatePreviewActionState();
  renderTracks();
});

function setUploadOpen(open) {
  els.uploadModal.classList.toggle("hidden", !open);
  els.uploadError.classList.add("hidden");
  els.uploadError.textContent = "";
  if (open) {
    els.uploadCategory.focus();
  } else {
    els.uploadForm.reset();
    els.openUploadBtn.focus();
  }
}

els.openUploadBtn.addEventListener("click", () => setUploadOpen(true));
els.closeUploadBtn.addEventListener("click", () => setUploadOpen(false));
els.cancelUploadBtn.addEventListener("click", () => setUploadOpen(false));
els.uploadModal.addEventListener("click", (e) => {
  if (e.target === els.uploadModal) setUploadOpen(false);
});

els.uploadForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  els.uploadError.classList.add("hidden");
  els.uploadError.textContent = "";
  els.submitUploadBtn.disabled = true;
  els.submitUploadBtn.setAttribute("aria-busy", "true");
  els.submitUploadBtn.textContent = "Uploading...";

  const formData = new FormData(els.uploadForm);
  try {
    const res = await apiJson("/api/library/upload", {
      method: "POST",
      body: formData,
    });
    setUploadOpen(false);
    await loadLibrary();
    showToast(`Uploaded: ${res.saved_as}`);
  } catch (err) {
    els.uploadError.textContent = err.message;
    els.uploadError.classList.remove("hidden");
  } finally {
    els.submitUploadBtn.removeAttribute("aria-busy");
    els.submitUploadBtn.disabled = false;
    els.submitUploadBtn.textContent = "Upload Clip";
  }
});

// Init
(async function init() {
  updateSearchControls();
  try {
    await loadLibrary();
    const initialState = await apiJson("/api/state");
    state.serverState = initialState;
    renderServerState();
  } catch (err) {
    showToast(`Init error: ${err.message}`, true);
  }
  connectWebSocket();
})();
