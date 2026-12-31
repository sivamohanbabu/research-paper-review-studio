// ScholarStudio — Monochrome Black Research Paper Review, PDF Viewer & Audio Studio

const state = {
  bookmarks: [],
  languages: [],
  voices: [],
  selectedLocale: "en-IN",
  activePdf: null,       // { id, title, url, pdfUrl, remotePdfUrl, source }
  currentPaper: null,    // full uploaded/analyzed payload
  references: [],
  news: [],
  github: [],
  youtube: [],
  featured: [],
  chunks: [],
  dictionary: [],
  toastTimer: null,
};

const el = {
  workspace: document.getElementById("workspace"),
  controlRail: document.getElementById("controlRail"),
  sidebarToggleBtn: document.getElementById("sidebarToggleBtn"),
  statusDot: document.getElementById("statusDot"),
  statusText: document.getElementById("statusText"),
  topBookmarkCount: document.getElementById("topBookmarkCount"),
  topResourceCount: document.getElementById("topResourceCount"),
  bookmarkBadge: document.getElementById("bookmarkBadge"),
  bookmarksList: document.getElementById("bookmarksList"),

  langSelect: document.getElementById("langSelect"),
  voiceSelect: document.getElementById("voiceSelect"),
  rolePresetSelect: document.getElementById("rolePresetSelect"),
  rolePresetDesc: document.getElementById("rolePresetDesc"),
  pronFixToggle: document.getElementById("pronFixToggle"),
  dynamicProsodyToggle: document.getElementById("dynamicProsodyToggle"),
  simpleModeToggle: document.getElementById("simpleModeToggle"),
  autoTranslateToggle: document.getElementById("autoTranslateToggle"),
  rateSlider: document.getElementById("rateSlider"),
  rateVal: document.getElementById("rateVal"),
  pitchSlider: document.getElementById("pitchSlider"),
  pitchVal: document.getElementById("pitchVal"),
  readReviewBtn: document.getElementById("readReviewBtn"),
  translateReviewBtn: document.getElementById("translateReviewBtn"),
  explainSimpleBtn: document.getElementById("explainSimpleBtn"),
  explainKidBtn: document.getElementById("explainKidBtn"),

  dictLookupInput: document.getElementById("dictLookupInput"),
  dictLookupBtn: document.getElementById("dictLookupBtn"),
  dictLookupResult: document.getElementById("dictLookupResult"),

  searchForm: document.getElementById("searchForm"),
  searchInput: document.getElementById("searchInput"),
  searchBtn: document.getElementById("searchBtn"),
  dropzone: document.getElementById("dropzone"),
  pdfFileInput: document.getElementById("pdfFileInput"),
  browsePdfBtn: document.getElementById("browsePdfBtn"),
  loadedPdfTitle: document.getElementById("loadedPdfTitle"),
  loadedPdfSub: document.getElementById("loadedPdfSub"),
  uploadedPdfThumb: document.getElementById("uploadedPdfThumb"),
  pdfDropIcon: document.getElementById("pdfDropIcon"),

  kpiPages: document.getElementById("kpiPages"),
  kpiChunks: document.getElementById("kpiChunks"),
  kpiWords: document.getElementById("kpiWords"),
  kpiTokens: document.getElementById("kpiTokens"),
  kpiDict: document.getElementById("kpiDict"),
  kpiResources: document.getElementById("kpiResources"),

  audioBar: document.getElementById("audioBar"),
  audioStatePill: document.getElementById("audioStatePill"),
  audioLabel: document.getElementById("audioLabel"),
  audioPlayer: document.getElementById("audioPlayer"),
  audioDownloadBtn: document.getElementById("audioDownloadBtn"),
  audioProgressFill: document.getElementById("audioProgressFill"),
  audioMetricPct: document.getElementById("audioMetricPct"),
  audioMetricElapsed: document.getElementById("audioMetricElapsed"),
  audioMetricDuration: document.getElementById("audioMetricDuration"),
  audioMetricSize: document.getElementById("audioMetricSize"),
  audioMetricCache: document.getElementById("audioMetricCache"),
  audioMetricVoice: document.getElementById("audioMetricVoice"),
  audioMetricAgent: document.getElementById("audioMetricAgent"),
  agentReportCard: document.getElementById("agentReportCard"),
  agentPassPill: document.getElementById("agentPassPill"),
  agentSummaryLine: document.getElementById("agentSummaryLine"),
  agentScriptsGrid: document.getElementById("agentScriptsGrid"),
  agentDisplayTitle: document.getElementById("agentDisplayTitle"),
  agentDisplayScript: document.getElementById("agentDisplayScript"),
  agentSpokenScript: document.getElementById("agentSpokenScript"),
  copyScriptBtn: document.getElementById("copyScriptBtn"),
  downloadScriptBtn: document.getElementById("downloadScriptBtn"),
  agentChipsRow: document.getElementById("agentChipsRow"),

  pdfViewerCard: document.getElementById("pdfViewerCard"),
  pdfViewerTitle: document.getElementById("pdfViewerTitle"),
  pdfFrame: document.getElementById("pdfFrame"),
  bookmarkActivePdfBtn: document.getElementById("bookmarkActivePdfBtn"),
  analyzeRemotePdfBtn: document.getElementById("analyzeRemotePdfBtn"),
  openPdfExternalBtn: document.getElementById("openPdfExternalBtn"),
  closePdfViewerBtn: document.getElementById("closePdfViewerBtn"),

  tabCountRes: document.getElementById("tabCountRes"),
  tabCountChunks: document.getElementById("tabCountChunks"),
  tabCountRefs: document.getElementById("tabCountRefs"),
  tabCountDict: document.getElementById("tabCountDict"),
  tabCountNews: document.getElementById("tabCountNews"),
  tabCountGithub: document.getElementById("tabCountGithub"),
  tabCountYoutube: document.getElementById("tabCountYoutube"),

  resourcesMeta: document.getElementById("resourcesMeta"),
  keywordChips: document.getElementById("keywordChips"),
  allResourcesGrid: document.getElementById("allResourcesGrid"),
  reviewTitle: document.getElementById("reviewTitle"),
  reviewReadTime: document.getElementById("reviewReadTime"),
  reviewGrid: document.getElementById("reviewGrid"),
  ragQuestionInput: document.getElementById("ragQuestionInput"),
  ragAskBtn: document.getElementById("ragAskBtn"),
  ragListenBtn: document.getElementById("ragListenBtn"),
  ragAnswerPanel: document.getElementById("ragAnswerPanel"),
  ragAnswerText: document.getElementById("ragAnswerText"),
  ragSourcesRow: document.getElementById("ragSourcesRow"),
  chunkSearchInput: document.getElementById("chunkSearchInput"),
  chunkList: document.getElementById("chunkList"),
  referencesGrid: document.getElementById("referencesGrid"),
  refsCountBadge: document.getElementById("refsCountBadge"),
  allTypeFilter: document.getElementById("allTypeFilter"),
  allYearFilter: document.getElementById("allYearFilter"),
  allMonthFilter: document.getElementById("allMonthFilter"),
  paperYearFilter: document.getElementById("paperYearFilter"),
  paperSortSelect: document.getElementById("paperSortSelect"),
  reqSearchInput: document.getElementById("reqSearchInput"),
  reqRankBtn: document.getElementById("reqRankBtn"),
  reqDeepSearchBtn: document.getElementById("reqDeepSearchBtn"),
  reqClearBtn: document.getElementById("reqClearBtn"),
  reqStatusLine: document.getElementById("reqStatusLine"),
  newsYearFilter: document.getElementById("newsYearFilter"),
  newsMonthFilter: document.getElementById("newsMonthFilter"),
  newsSourceFilter: document.getElementById("newsSourceFilter"),
  dictGrid: document.getElementById("dictGrid"),
  dictCountBadge: document.getElementById("dictCountBadge"),
  newsGrid: document.getElementById("newsGrid"),
  newsCountBadge: document.getElementById("newsCountBadge"),
  githubGrid: document.getElementById("githubGrid"),
  githubCountBadge: document.getElementById("githubCountBadge"),
  youtubeGrid: document.getElementById("youtubeGrid"),
  youtubeCountBadge: document.getElementById("youtubeCountBadge"),
  toast: document.getElementById("toast"),
};

function toast(msg, ms = 3200) {
  el.toast.textContent = msg;
  el.toast.classList.remove("hidden");
  clearTimeout(state.toastTimer);
  state.toastTimer = setTimeout(() => el.toast.classList.add("hidden"), ms);
}

function setStatus(kind, text) {
  el.statusDot.className = `dot ${kind === "busy" ? "dot-busy" : kind === "err" ? "dot-err" : "dot-ok"}`;
  el.statusText.textContent = text;
}

function switchTab(name) {
  document.querySelectorAll(".tab-btn").forEach((b) => {
    b.classList.toggle("active", b.dataset.tab === name);
  });
  ["resources", "review", "chunks", "references", "dictionary", "news", "github", "youtube"].forEach((t) => {
    document.getElementById(`tab-${t}`)?.classList.toggle("hidden", t !== name);
  });
}

document.querySelectorAll(".tab-btn").forEach((b) => {
  b.addEventListener("click", () => switchTab(b.dataset.tab));
});

// 10 Default Speaking Roles (auto-tune rate, pitch & description)
const SPEAKING_ROLES = {
  narrator:          { name: "Research Narrator",  rate: -10, pitch: -2, desc: "Balanced reading pace for full research papers and abstracts." },
  educator:          { name: "Educator",           rate: -14, pitch: -2, desc: "Slow, clear classroom teaching pace for tricky concepts." },
  corporate_trainer: { name: "Corporate Trainer",  rate: -8,  pitch: -1, desc: "Steady, confident delivery for team briefings and workshops." },
  professor:         { name: "Deep Professor",     rate: -18, pitch: -4, desc: "Calm, warm authority ideal for dense methodology and theory." },
  beginner:          { name: "Beginner Explainer", rate: -22, pitch: -3, desc: "Very slow breakdown for first-time learners and new acronyms." },
  documentary:       { name: "Documentary Host",   rate: -12, pitch: -5, desc: "Rich, deep storytelling tone for compelling narration." },
  podcast:           { name: "Podcast Host",       rate: -2,  pitch: 0,  desc: "Natural, lively conversational flow for engaging listening." },
  journalist:        { name: "News Reader",        rate: 4,   pitch: 1,  desc: "Crisp, clear broadcast pace for latest research news." },
  reviewer:          { name: "Peer Reviewer",      rate: -6,  pitch: -2, desc: "Analytical cadence emphasizing metrics, results & limits." },
  recap:             { name: "Quick Recap / TL;DR",rate: 12,  pitch: 0,  desc: "Fast executive skim for summaries and key takeaways." },
};

function applySpeakingRole(roleId, notify = false) {
  const role = SPEAKING_ROLES[roleId] || SPEAKING_ROLES.narrator;
  el.rateSlider.value = String(role.rate);
  el.pitchSlider.value = String(role.pitch);
  if (el.rolePresetDesc) el.rolePresetDesc.textContent = role.desc;
  if (el.rolePresetSelect && el.rolePresetSelect.value !== roleId) {
    el.rolePresetSelect.value = roleId;
  }
  syncSliders();
  try { localStorage.setItem("scholarstudio_role", roleId); } catch {}
  if (notify) toast(`Role: ${role.name} (${role.rate >= 0 ? "+" : ""}${role.rate}%, ${role.pitch >= 0 ? "+" : ""}${role.pitch}Hz)`);
}

el.rolePresetSelect?.addEventListener("change", () => {
  applySpeakingRole(el.rolePresetSelect.value, true);
});

// Sliders
function syncSliders() {
  const r = Number(el.rateSlider.value);
  const p = Number(el.pitchSlider.value);
  el.rateVal.textContent = `${r >= 0 ? "+" : ""}${r}%`;
  el.pitchVal.textContent = `${p >= 0 ? "+" : ""}${p}Hz`;
}
el.rateSlider.addEventListener("input", syncSliders);
el.pitchSlider.addEventListener("input", syncSliders);

// Languages & Voices (All 10 Indian Languages + US/UK English = 25 Free Neural Voices)
function populateVoicesForLocale(locale) {
  state.selectedLocale = locale;
  const list = state.voices.filter((v) => v.locale === locale);
  const shown = list.length ? list : state.voices;
  el.voiceSelect.innerHTML = "";
  for (const v of shown) {
    const opt = document.createElement("option");
    opt.value = v.id;
    opt.textContent = `${v.name} (${v.gender} · ${v.locale})`;
    el.voiceSelect.appendChild(opt);
  }
  if (el.autoTranslateToggle) {
    el.autoTranslateToggle.checked = !["en-IN", "en-US", "en-GB"].includes(locale);
  }
}

async function loadVoices() {
  try {
    const r = await fetch("/api/voices");
    const d = await r.json();
    state.languages = d.languages || [];
    state.voices = d.voices || [];
    if (el.langSelect) {
      el.langSelect.innerHTML = "";
      for (const l of state.languages) {
        const opt = document.createElement("option");
        opt.value = l.locale;
        opt.textContent = `${l.name} (${l.native}) — ${l.locale}`;
        el.langSelect.appendChild(opt);
      }
      el.langSelect.value = "en-IN";
    }
    populateVoicesForLocale("en-IN");
  } catch {}
}

el.langSelect?.addEventListener("change", () => {
  populateVoicesForLocale(el.langSelect.value);
  toast(`Voice switched to ${el.langSelect.options[el.langSelect.selectedIndex].text}`);
});

let lastReadyScript = { locale: "en-IN", display: "", spoken: "" };

function renderAgentReport(report) {
  if (!report || !el.agentReportCard) return;
  const c = report.counts || {};
  const disp = report.display_text || "";
  const spok = report.spoken_text || disp;
  lastReadyScript = { locale: report.locale || "en-IN", display: disp, spoken: spok };

  el.agentPassPill.textContent = `${report.passed ? "✓ VERIFIED" : "⚠ CHECK"} · ${report.pass_rate}% PASS`;
  el.agentSummaryLine.textContent =
    `Locale: ${report.locale} · Tokens: ${c.total_tokens || 0} (~${c.est_subword_tokens || 0} subword) · ` +
    `Native: ${c.native_words || 0} · English/Tech: ${c.english_tech_words || 0} · Acronyms: ${c.acronyms || 0} · ` +
    `Noise removed: ${report.noise_removed_total || 0} · Issues: ${c.issue_tokens || 0} · ` +
    `Bookish→English: ${report.mix_restored_count || 0} · Master: -16 LUFS EQ+Comp`;

  if (el.agentScriptsGrid && disp) {
    el.agentDisplayTitle.textContent = `Readable Script (${report.locale} · Natural Mix)`;
    el.agentDisplayScript.textContent = disp;
    el.agentSpokenScript.textContent = spok;
    el.agentScriptsGrid.classList.remove("hidden");
  }

  el.agentChipsRow.innerHTML = "";
  for (const t of (report.tech_terms || []).slice(0, 14)) {
    const sp = document.createElement("span");
    sp.className = "badge badge-dark";
    sp.textContent = `EN: ${t.term} (${t.count})`;
    el.agentChipsRow.appendChild(sp);
  }
  for (const w of (report.native_words || []).slice(0, 12)) {
    const sp = document.createElement("span");
    sp.className = "badge";
    sp.textContent = `${w.term} (${w.count})`;
    el.agentChipsRow.appendChild(sp);
  }
  el.agentReportCard.classList.remove("hidden");
}

el.copyScriptBtn?.addEventListener("click", async () => {
  if (!lastReadyScript.display) return toast("Generate audio or translate first.");
  try {
    await navigator.clipboard.writeText(lastReadyScript.display);
    toast("Copied readable script to clipboard!");
  } catch {
    toast("Copy blocked by browser.");
  }
});

el.downloadScriptBtn?.addEventListener("click", () => {
  if (!lastReadyScript.display) return toast("Generate audio or translate first.");
  const content =
    `=== READABLE SCRIPT (${lastReadyScript.locale}) ===\n${lastReadyScript.display}\n\n` +
    `=== PRONOUNCEABLE AUDIO SCRIPT ===\n${lastReadyScript.spoken}\n`;
  const blob = new Blob([content], { type: "text/plain;charset=utf-8" });
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = `scholarstudio_script_${lastReadyScript.locale}.txt`;
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
});

let audioTimerId = null;

function fmtAudioSec(sec) {
  if (!Number.isFinite(sec) || sec < 0) return "—";
  const m = Math.floor(sec / 60);
  const s = Math.floor(sec % 60);
  return `${String(m).padStart(2, "0")}:${String(s).padStart(2, "0")}`;
}

function fmtAudioBytes(bytes) {
  if (!bytes) return "—";
  return bytes >= 1024 * 1024 ? `${(bytes / (1024 * 1024)).toFixed(2)} MB` : `${(bytes / 1024).toFixed(1)} KB`;
}

// Optional Audio Synthesis (with Free Pronunciation Fix, Auto-Translate & Live Metrics)
async function playAudioText(text, label) {
  if (!text || !text.trim()) return;
  if (audioTimerId) { clearInterval(audioTimerId); audioTimerId = null; }
  const targetLocale = el.langSelect?.value || "en-IN";
  const autoTr = Boolean(el.autoTranslateToggle?.checked);
  const t0 = performance.now();
  let simPct = 8;

  el.audioBar.classList.remove("hidden");
  el.audioStatePill.className = "audio-state-pill";
  el.audioStatePill.textContent = autoTr ? "TRANSLATING" : "SYNTHESIZING";
  el.audioLabel.textContent = label;
  el.audioProgressFill.style.width = `${simPct}%`;
  el.audioMetricPct.textContent = `${simPct}%`;
  el.audioMetricElapsed.textContent = "0.00s";
  el.audioMetricDuration.textContent = "—";
  el.audioMetricSize.textContent = "—";
  el.audioMetricCache.textContent = "—";
  el.audioMetricVoice.textContent = el.voiceSelect.value || "—";
  el.audioMetricAgent.textContent = "checking…";
  setStatus("busy", autoTr ? `Translating & speaking (${targetLocale})…` : "Generating audio…");

  audioTimerId = setInterval(() => {
    const elapsed = (performance.now() - t0) / 1000;
    simPct = Math.min(90, simPct + (simPct < 55 ? 7 : 2.5));
    const rounded = Math.round(simPct);
    el.audioProgressFill.style.width = `${rounded}%`;
    el.audioMetricPct.textContent = `${rounded}%`;
    el.audioMetricElapsed.textContent = `${elapsed.toFixed(2)}s`;
    if (autoTr && elapsed > 0.7 && el.audioStatePill.textContent === "TRANSLATING") {
      el.audioStatePill.textContent = "SYNTHESIZING";
    }
  }, 150);

  try {
    const res = await fetch("/api/audio", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        text: text.slice(0, 3200),
        voice: el.voiceSelect.value || "en-IN-NeerjaExpressiveNeural",
        target_locale: targetLocale,
        auto_translate: autoTr,
        pronunciation_fix: Boolean(el.pronFixToggle?.checked ?? true),
        dynamic_prosody: Boolean(el.dynamicProsodyToggle?.checked ?? true),
        simple_mode: Boolean(el.simpleModeToggle?.checked ?? true),
        rate_percent: Number(el.rateSlider.value),
        pitch_hz: Number(el.pitchSlider.value),
      }),
    });
    if (!res.ok) throw new Error((await res.json())?.detail || "Audio failed");

    const usedVoice = res.headers.get("X-Voice-Used") || el.voiceSelect.value;
    const audioId = res.headers.get("X-Audio-Id") || "";
    const isHit = res.headers.get("X-Cache-Hit") === "true";
    const passRate = res.headers.get("X-Agent-Pass-Rate") || "100";
    const tokCount = res.headers.get("X-Agent-Tokens") || "0";
    const dynSegs = res.headers.get("X-Dynamic-Segments") || "1";

    if (audioId) {
      fetch(`/api/audio-script/${encodeURIComponent(audioId)}`)
        .then((r) => (r.ok ? r.json() : null))
        .then((s) => {
          if (s && s.agent_report) renderAgentReport(s.agent_report);
        })
        .catch(() => {});
    }

    const blob = await res.blob();
    const totalSec = (performance.now() - t0) / 1000;
    if (audioTimerId) { clearInterval(audioTimerId); audioTimerId = null; }

    const url = URL.createObjectURL(blob);
    el.audioPlayer.src = url;
    el.audioDownloadBtn.href = url;
    el.audioDownloadBtn.download = `${label.toLowerCase().replace(/[^a-z0-9]+/g, "_").slice(0, 40)}_${targetLocale}.mp3`;

    el.audioStatePill.className = "audio-state-pill is-ready";
    el.audioStatePill.textContent = "READY";
    el.audioProgressFill.style.width = "100%";
    el.audioMetricPct.textContent = "100%";
    el.audioMetricElapsed.textContent = `${totalSec.toFixed(2)}s`;
    el.audioMetricSize.textContent = fmtAudioBytes(blob.size);
    el.audioMetricCache.textContent = isHit ? "CACHE HIT" : "FRESH";
    el.audioMetricVoice.textContent = usedVoice;
    el.audioMetricAgent.textContent = `${passRate}% (${tokCount} tok · ${dynSegs} dyn segs)`;
    el.audioLabel.textContent = label;

    el.audioPlayer.onloadedmetadata = () => {
      el.audioMetricDuration.textContent = fmtAudioSec(el.audioPlayer.duration);
    };
    el.audioPlayer.ontimeupdate = () => {
      if (el.audioPlayer.duration > 0) {
        const playPct = Math.round((el.audioPlayer.currentTime / el.audioPlayer.duration) * 100);
        el.audioProgressFill.style.width = `${playPct}%`;
        el.audioMetricDuration.textContent = `${fmtAudioSec(el.audioPlayer.currentTime)} / ${fmtAudioSec(el.audioPlayer.duration)}`;
      }
    };

    await el.audioPlayer.play().catch(() => {});
    setStatus("ok", `Audio READY (${totalSec.toFixed(2)}s · ${fmtAudioBytes(blob.size)})`);
  } catch (err) {
    if (audioTimerId) { clearInterval(audioTimerId); audioTimerId = null; }
    el.audioStatePill.className = "audio-state-pill is-err";
    el.audioStatePill.textContent = "ERROR";
    el.audioProgressFill.style.width = "0%";
    el.audioMetricPct.textContent = "0%";
    setStatus("err", "Audio error");
    toast(`Audio error: ${err.message}`);
  }
}

el.translateReviewBtn?.addEventListener("click", async () => {
  const rv = state.currentPaper?.review;
  const loc = el.langSelect?.value || "te-IN";
  if (!rv) return;
  el.translateReviewBtn.disabled = true;
  el.translateReviewBtn.textContent = "Translating…";
  try {
    const [sumR, methR, findR, conR] = await Promise.all([
      fetch("/api/translate", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ text: rv.summary || "", target_locale: loc }) }).then((r) => r.json()),
      fetch("/api/translate", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ text: rv.methodology || "", target_locale: loc }) }).then((r) => r.json()),
      fetch("/api/translate", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ text: rv.key_findings || "", target_locale: loc }) }).then((r) => r.json()),
      fetch("/api/translate", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ text: rv.conclusion || "", target_locale: loc }) }).then((r) => r.json()),
    ]);
    el.reviewGrid.innerHTML = `
      <div class="review-box review-box-wide"><h3>Executive Summary (${loc})</h3><p>${sumR.translated_text || ""}</p></div>
      <div class="review-box"><h3>Methodology (${loc})</h3><p>${methR.translated_text || ""}</p></div>
      <div class="review-box"><h3>Key Findings (${loc})</h3><p>${findR.translated_text || ""}</p></div>
      <div class="review-box"><h3>Conclusion (${loc})</h3><p>${conR.translated_text || ""}</p></div>
      <div class="review-box"><h3>Limitations</h3><p>${rv.limitations || ""}</p></div>
    `;
    if (sumR.agent_report) renderAgentReport(sumR.agent_report);
    switchTab("review");
    toast(`Agent-verified bilingual translation ready (${loc})!`);
  } catch (err) {
    toast(`Translate error: ${err.message}`);
  } finally {
    el.translateReviewBtn.disabled = false;
    el.translateReviewBtn.textContent = "Translate Review to Selected Language";
  }
});

el.explainSimpleBtn?.addEventListener("click", async () => {
  const rv = state.currentPaper?.review;
  if (!rv) return;
  const loc = el.langSelect?.value || "en-IN";
  el.explainSimpleBtn.disabled = true;
  el.explainSimpleBtn.textContent = "Simplifying…";
  try {
    const raw = `${rv.title}. ${rv.summary} ${rv.methodology} ${rv.key_findings}`;
    const r = await fetch("/api/simplify", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text: raw, locale: loc, pronunciation_fix: true }),
    });
    const d = await r.json();
    if (!r.ok) throw new Error(d.detail || "Simplify failed");
    if (d.agent_report) renderAgentReport(d.agent_report);
    await playAudioText(d.simple_text, `Simple Explanation (${loc})`);
    toast(`Simplified ${d.simplified_count} technical phrases for easy understanding!`);
  } catch (err) {
    toast(`Simplify error: ${err.message}`);
  } finally {
    el.explainSimpleBtn.disabled = false;
    el.explainSimpleBtn.textContent = "Explain Simply (Normal Learner)";
  }
});

el.explainKidBtn?.addEventListener("click", async () => {
  const rv = state.currentPaper?.review;
  if (!rv) return;
  const loc = el.langSelect?.value || "te-IN";
  el.explainKidBtn.disabled = true;
  el.explainKidBtn.textContent = "Rephrasing…";
  try {
    // Switch gently to warm slow Beginner Explainer role
    applySpeakingRole("beginner", false);
    const raw = `${rv.title}. ${rv.summary}`;
    const r = await fetch("/api/explain-kid", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text: raw, locale: loc, pronunciation_fix: true }),
    });
    const d = await r.json();
    if (!r.ok) throw new Error(d.detail || "Kid rephrase failed");
    if (d.agent_report) renderAgentReport(d.agent_report);
    await playAudioText(d.kid_text, `Kid-Friendly Story (${loc})`);
    toast(`Rephrased into ${d.sentence_count} easy sentences even kids understand!`);
  } catch (err) {
    toast(`Rephrase error: ${err.message}`);
  } finally {
    el.explainKidBtn.disabled = false;
    el.explainKidBtn.textContent = "Explain for Kids (Easy Native Language)";
  }
});

el.readReviewBtn.addEventListener("click", () => {
  const rv = state.currentPaper?.review;
  if (!rv) return;
  const full = `${rv.title}. Summary: ${rv.summary} Methodology: ${rv.methodology} Findings: ${rv.key_findings} Conclusion: ${rv.conclusion}`;
  playAudioText(full, `Review — ${rv.title}`);
});

// Bookmarks
async function loadBookmarks() {
  try {
    const r = await fetch("/api/bookmarks");
    const d = await r.json();
    state.bookmarks = d.items || [];
    renderBookmarks();
  } catch {}
}

function isBookmarked(id) {
  return state.bookmarks.some((b) => b.id === id);
}

async function toggleBookmark(item) {
  const id = item.id || item.title.slice(0, 32);
  if (isBookmarked(id)) {
    const r = await fetch(`/api/bookmarks/${encodeURIComponent(id)}`, { method: "DELETE" });
    state.bookmarks = (await r.json()).items || [];
    toast("Removed bookmark.");
  } else {
    const r = await fetch("/api/bookmarks", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        id,
        title: item.title,
        url: item.url || "",
        pdf_url: item.pdf_url || "",
        source: item.source || item.kind || "paper",
        kind: item.kind || "paper",
        note: "",
      }),
    });
    state.bookmarks = (await r.json()).items || [];
    toast("Saved to Bookmarks ★");
  }
  renderBookmarks();
  renderAllResourceGrids();
}

function renderBookmarks() {
  const n = state.bookmarks.length;
  el.topBookmarkCount.textContent = String(n);
  el.bookmarkBadge.textContent = `${n} saved`;
  if (!n) {
    el.bookmarksList.innerHTML = `<p class="bm-empty">No bookmarks yet. Click ☆ Bookmark on any paper, PDF, or news item.</p>`;
    return;
  }
  el.bookmarksList.innerHTML = "";
  for (const bm of state.bookmarks) {
    const div = document.createElement("div");
    div.className = "bm-item";
    const t = document.createElement("div");
    t.className = "bm-title";
    t.textContent = bm.title;
    t.addEventListener("click", () => {
      if (bm.pdf_url) {
        openPdfViewer({ id: bm.id, title: bm.title, url: bm.url, pdfUrl: bm.pdf_url, isRemote: !bm.pdf_url.startsWith("/api/") });
      } else if (bm.url) {
        window.open(bm.url, "_blank", "noopener");
      }
    });
    const meta = document.createElement("div");
    meta.className = "bm-meta";
    const src = document.createElement("span");
    src.textContent = `${bm.source || "saved"} · ${bm.saved_at || ""}`;
    const rm = document.createElement("button");
    rm.type = "button";
    rm.className = "btn-ghost btn-sm";
    rm.style.padding = "1px 5px";
    rm.textContent = "Remove";
    rm.addEventListener("click", () => toggleBookmark(bm));
    meta.append(src, rm);
    div.append(t, meta);
    el.bookmarksList.appendChild(div);
  }
}

// Auto PDF Viewer
function openPdfViewer({ id, title, url, pdfUrl, isRemote }) {
  state.activePdf = { id, title, url, pdfUrl, isRemote };
  el.pdfViewerTitle.textContent = `PDF Viewer — ${title}`;
  const frameUrl = isRemote ? `/api/pdf-proxy?url=${encodeURIComponent(pdfUrl)}` : pdfUrl;
  el.pdfFrame.src = frameUrl;
  el.openPdfExternalBtn.href = url || pdfUrl;
  el.analyzeRemotePdfBtn.hidden = !isRemote;
  el.bookmarkActivePdfBtn.textContent = isBookmarked(id) ? "★ Bookmarked" : "☆ Bookmark PDF";
  el.pdfViewerCard.classList.remove("hidden");
  el.pdfViewerCard.scrollIntoView({ behavior: "smooth", block: "start" });
}

el.closePdfViewerBtn.addEventListener("click", () => {
  el.pdfViewerCard.classList.add("hidden");
  el.pdfFrame.src = "about:blank";
});

el.bookmarkActivePdfBtn.addEventListener("click", () => {
  if (!state.activePdf) return;
  toggleBookmark({
    id: state.activePdf.id,
    title: state.activePdf.title,
    url: state.activePdf.url,
    pdf_url: state.activePdf.pdfUrl,
    source: "PDF",
    kind: "paper",
  }).then(() => {
    el.bookmarkActivePdfBtn.textContent = isBookmarked(state.activePdf.id) ? "★ Bookmarked" : "☆ Bookmark PDF";
  });
});

el.analyzeRemotePdfBtn.addEventListener("click", async () => {
  if (!state.activePdf?.isRemote) return;
  setStatus("busy", "Downloading & chunking paper…");
  el.analyzeRemotePdfBtn.disabled = true;
  el.analyzeRemotePdfBtn.textContent = "Processing…";
  try {
    const res = await fetch("/api/analyze-url", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ pdf_url: state.activePdf.pdfUrl, title: state.activePdf.title }),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "Failed to analyze PDF");
    applyPaperPayload(data);
    switchTab("review");
    toast(`Processed ${data.chunks.length} chunks + ${data.total_resources} live resources!`);
  } catch (err) {
    setStatus("err", "Analyze failed");
    toast(`Error: ${err.message}`, 4500);
  } finally {
    el.analyzeRemotePdfBtn.disabled = false;
    el.analyzeRemotePdfBtn.textContent = "Analyze & Chunk This Paper";
  }
});

// Dictionary Lookup
async function lookupWord(word) {
  const clean = (word || "").trim();
  if (!clean) return;
  el.dictLookupResult.textContent = `Looking up "${clean}"…`;
  try {
    const r = await fetch(`/api/dictionary?word=${encodeURIComponent(clean)}`);
    const d = await r.json();
    el.dictLookupResult.innerHTML = `<strong>${d.word}</strong>${d.phonetic ? ` (${d.phonetic})` : ""}: ${d.definition}`;
  } catch {
    el.dictLookupResult.textContent = "Lookup failed.";
  }
}
el.dictLookupBtn.addEventListener("click", () => lookupWord(el.dictLookupInput.value));
el.dictLookupInput.addEventListener("keydown", (e) => {
  if (e.key === "Enter") { e.preventDefault(); lookupWord(el.dictLookupInput.value); }
});

// Resource Card Builder (with real YouTube/GitHub thumbnails & crisp doc covers)
function buildDocCover(item) {
  const cov = document.createElement("div");
  cov.className = `res-doc-cover${item.kind === "news" ? " is-news" : ""}`;
  const kindLabel =
    item.kind === "paper" ? "PDF PAPER"
    : item.kind === "github" ? "GITHUB REPO"
    : item.kind === "youtube" ? "YOUTUBE"
    : "NEWS";
  cov.innerHTML = `
    <div class="res-doc-cover-top">
      <span>${(item.source || kindLabel).toUpperCase()}</span>
      <span>${kindLabel}</span>
    </div>
    <div class="res-doc-cover-title"></div>
    <div class="res-doc-cover-foot">${item.published || item.venue || ""}</div>
  `;
  cov.querySelector(".res-doc-cover-title").textContent = item.title;
  return cov;
}

function makeResourceCard(item) {
  const card = document.createElement("div");
  card.className = "res-card";

  // Thumbnail header for YouTube, GitHub & all Documents/News
  const thumbWrap = document.createElement("div");
  thumbWrap.className = "res-thumb-wrap";
  if (item.thumbnail_url) {
    const img = document.createElement("img");
    img.className = "res-thumb";
    img.loading = "lazy";
    img.src = item.thumbnail_url;
    img.alt = item.title;
    img.onerror = () => {
      thumbWrap.innerHTML = "";
      thumbWrap.appendChild(buildDocCover(item));
    };
    thumbWrap.appendChild(img);
  } else {
    thumbWrap.appendChild(buildDocCover(item));
  }
  if (item.url || item.pdf_url) {
    thumbWrap.style.cursor = "pointer";
    thumbWrap.addEventListener("click", () => {
      if (item.pdf_url) {
        openPdfViewer({ id: item.id, title: item.title, url: item.url, pdfUrl: item.pdf_url, isRemote: true });
      } else if (item.url) {
        window.open(item.url, "_blank", "noopener");
      }
    });
  }
  card.appendChild(thumbWrap);

  const top = document.createElement("div");
  top.className = "res-top";
  const badge = document.createElement("span");
  badge.className = item.kind === "paper" ? "badge badge-dark" : "badge";
  const dateLabel = item.published || "";
  badge.textContent = `${item.source || item.kind}${dateLabel ? ` · ${dateLabel}` : ""}`;
  const cite = document.createElement("span");
  cite.className = "mono";
  cite.style.fontSize = "0.66rem";
  cite.style.color = "var(--text-dim)";
  if (item.citations != null && item.citations > 0) {
    cite.textContent =
      item.kind === "paper" ? `${item.citations} cites`
      : item.kind === "github" ? `★ ${item.citations.toLocaleString()}`
      : `${item.citations} pts`;
  }
  top.append(badge, cite);

  const title = document.createElement("h3");
  title.className = "res-title";
  title.textContent = item.title;

  const meta = document.createElement("div");
  meta.className = "res-meta";
  const dateMeta = [
    dateLabel ? `Published: ${dateLabel}` : "",
    item.updated ? `Updated: ${item.updated}` : "",
  ].filter(Boolean).join(" · ");
  meta.textContent = [dateMeta, item.authors, item.venue].filter(Boolean).join(" · ");

  if (item._matchScore != null && item._matchScore > 0) {
    const mp = document.createElement("span");
    mp.className = "req-match-pill";
    mp.textContent = `${item._matchScore}% match`;
    top.appendChild(mp);
  }

  const abs = document.createElement("p");
  abs.className = "res-abs";
  abs.textContent = item.abstract || "";

  let matchedEl = null;
  if (item._matchedTerms && item._matchedTerms.length) {
    matchedEl = document.createElement("div");
    matchedEl.className = "req-matched-terms";
    matchedEl.textContent = `Matched: ${item._matchedTerms.join(", ")}`;
  }

  const actions = document.createElement("div");
  actions.className = "res-actions";

  if (item.pdf_url) {
    const viewBtn = document.createElement("button");
    viewBtn.type = "button";
    viewBtn.className = "btn-primary btn-sm";
    viewBtn.textContent = "Read PDF";
    viewBtn.addEventListener("click", () => {
      openPdfViewer({ id: item.id, title: item.title, url: item.url, pdfUrl: item.pdf_url, isRemote: true });
    });
    actions.appendChild(viewBtn);
  }
  if (item.url) {
    const link = document.createElement("a");
    link.className = "btn-secondary btn-sm";
    link.href = item.url;
    link.target = "_blank";
    link.rel = "noopener noreferrer";
    link.textContent = "Open ↗";
    actions.appendChild(link);
  }

  const bmBtn = document.createElement("button");
  bmBtn.type = "button";
  bmBtn.className = "btn-secondary btn-sm";
  bmBtn.textContent = isBookmarked(item.id) ? "★ Saved" : "☆ Bookmark";
  bmBtn.addEventListener("click", () => toggleBookmark(item));
  actions.appendChild(bmBtn);

  const audioBtn = document.createElement("button");
  audioBtn.type = "button";
  audioBtn.className = "btn-ghost btn-sm";
  audioBtn.textContent = "▶ Audio";
  audioBtn.addEventListener("click", () => playAudioText(`${item.title}. ${item.abstract || ""}`, item.title));
  actions.appendChild(audioBtn);

  card.append(top, title, meta, abs);
  if (matchedEl) card.appendChild(matchedEl);
  card.appendChild(actions);
  return card;
}

const MONTH_NAMES = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];

function getItemYear(it) {
  const sd = it.sort_date || "";
  if (/^\d{4}/.test(sd)) return sd.slice(0, 4);
  return /^\d{4}$/.test(it.year || "") ? it.year : "";
}

function getItemYearMonth(it) {
  const sd = it.sort_date || "";
  const m = sd.match(/^(\d{4})-(\d{2})/);
  if (m && m[2] !== "00") return `${m[1]}-${m[2]}`;
  return "";
}

function formatMonthLabel(ym) {
  const [y, mo] = ym.split("-");
  const idx = Math.max(0, Math.min(11, Number(mo) - 1));
  return `${MONTH_NAMES[idx]} ${y}`;
}

function populateYearOptions(selectEl, items) {
  if (!selectEl) return;
  const prev = selectEl.value || "all";
  const counts = {};
  for (const it of items) {
    const y = getItemYear(it);
    if (y) counts[y] = (counts[y] || 0) + 1;
  }
  const years = Object.keys(counts).sort((a, b) => b.localeCompare(a));
  selectEl.innerHTML = `<option value="all">All Years (${items.length})</option>`;
  for (const y of years) {
    const opt = document.createElement("option");
    opt.value = y;
    opt.textContent = `${y} (${counts[y]})`;
    selectEl.appendChild(opt);
  }
  selectEl.value = years.includes(prev) ? prev : "all";
}

function populateMonthOptions(selectEl, items, yearVal) {
  if (!selectEl) return;
  const prev = selectEl.value || "all";
  const counts = {};
  for (const it of items) {
    if (yearVal !== "all" && getItemYear(it) !== yearVal) continue;
    const ym = getItemYearMonth(it);
    if (ym) counts[ym] = (counts[ym] || 0) + 1;
  }
  const months = Object.keys(counts).sort((a, b) => b.localeCompare(a));
  selectEl.innerHTML = `<option value="all">All Months</option>`;
  for (const ym of months) {
    const opt = document.createElement("option");
    opt.value = ym;
    opt.textContent = `${formatMonthLabel(ym)} (${counts[ym]})`;
    selectEl.appendChild(opt);
  }
  selectEl.value = months.includes(prev) ? prev : "all";
}

function applyAllResourceFilters() {
  const all = state.featured.length ? state.featured : [...state.references, ...state.news];
  const typeVal = el.allTypeFilter?.value || "all";
  const yearVal = el.allYearFilter?.value || "all";
  const monthVal = el.allMonthFilter?.value || "all";
  const filtered = all.filter((it) => {
    if (typeVal !== "all" && it.kind !== typeVal) return false;
    if (yearVal !== "all" && getItemYear(it) !== yearVal) return false;
    if (monthVal !== "all" && getItemYearMonth(it) !== monthVal) return false;
    return true;
  });
  el.allResourcesGrid.innerHTML = "";
  if (filtered.length) {
    filtered.forEach((it) => el.allResourcesGrid.appendChild(makeResourceCard(it)));
  } else {
    el.allResourcesGrid.innerHTML = `<div class="empty-state" style="grid-column:1/-1;">No resources match the selected filter.</div>`;
  }
  el.tabCountRes.textContent = String(filtered.length);
}

const REQ_STOPWORDS = new Set(["the", "and", "for", "with", "that", "this", "from", "into", "about", "what", "how", "using", "need", "want", "find", "show", "get", "best", "most", "based", "without", "only"]);

function tokenizeRequirement(raw) {
  return [...new Set(
    (raw || "").toLowerCase().split(/[^a-z0-9\-]+/).filter((t) => t.length >= 2 && !REQ_STOPWORDS.has(t))
  )];
}

function scoreItemByRequirement(item, reqTokens) {
  if (!reqTokens.length) return { score: null, matched: [] };
  const titleLc = (item.title || "").toLowerCase();
  const absLc = (item.abstract || "").toLowerCase();
  const metaLc = `${item.venue || ""} ${item.authors || ""}`.toLowerCase();
  const matched = [];
  let weighted = 0;
  let maxWeight = 0;
  for (const tok of reqTokens) {
    maxWeight += 3;
    if (titleLc.includes(tok)) {
      weighted += 3;
      matched.push(tok);
    } else if (absLc.includes(tok)) {
      weighted += 2;
      matched.push(tok);
    } else if (metaLc.includes(tok)) {
      weighted += 1;
      matched.push(tok);
    }
  }
  const pct = maxWeight > 0 ? Math.min(100, Math.round((weighted / maxWeight) * 100)) : 0;
  return { score: pct, matched };
}

function applyPaperFilters() {
  const yearVal = el.paperYearFilter?.value || "all";
  const sortVal = el.paperSortSelect?.value || "latest";
  const reqRaw = (el.reqSearchInput?.value || "").trim();
  const reqTokens = tokenizeRequirement(reqRaw);

  let list = state.references
    .filter((it) => yearVal === "all" || getItemYear(it) === yearVal)
    .map((it) => {
      const { score, matched } = scoreItemByRequirement(it, reqTokens);
      return { ...it, _matchScore: score, _matchedTerms: matched };
    });

  if (reqTokens.length) {
    const matchedOnly = list.filter((x) => (x._matchScore || 0) > 0);
    if (sortVal === "relevant" || el.reqStatusLine) {
      el.reqStatusLine.classList.remove("hidden");
      el.reqStatusLine.textContent =
        `${matchedOnly.length} / ${list.length} reference papers match "${reqRaw}" (keywords: ${reqTokens.join(", ")})`;
    }
    if (sortVal === "relevant") {
      list = matchedOnly.length ? matchedOnly : list;
      list.sort((a, b) => (b._matchScore || 0) - (a._matchScore || 0) || (b.sort_date || "").localeCompare(a.sort_date || ""));
    }
  } else if (el.reqStatusLine) {
    el.reqStatusLine.classList.add("hidden");
  }

  if (sortVal === "oldest") {
    list.sort((a, b) => (a.sort_date || "9999").localeCompare(b.sort_date || "9999"));
  } else if (sortVal === "cited") {
    list.sort((a, b) => (b.citations || 0) - (a.citations || 0));
  } else if (sortVal === "latest") {
    list.sort((a, b) => (b.sort_date || "").localeCompare(a.sort_date || ""));
  }

  el.refsCountBadge.textContent = `${list.length} / ${state.references.length} papers`;
  el.referencesGrid.innerHTML = "";
  if (list.length) list.forEach((it) => el.referencesGrid.appendChild(makeResourceCard(it)));
  else el.referencesGrid.innerHTML = `<div class="empty-state" style="grid-column:1/-1;">No papers found matching your filter/requirement.</div>`;
}

function triggerRequirementRank() {
  if (el.reqSearchInput?.value?.trim() && el.paperSortSelect) {
    el.paperSortSelect.value = "relevant";
  }
  applyPaperFilters();
}

el.reqRankBtn?.addEventListener("click", triggerRequirementRank);
el.reqSearchInput?.addEventListener("keydown", (e) => {
  if (e.key === "Enter") { e.preventDefault(); triggerRequirementRank(); }
});
el.reqClearBtn?.addEventListener("click", () => {
  if (el.reqSearchInput) el.reqSearchInput.value = "";
  document.querySelectorAll("#reqQuickChips .chip").forEach((c) => c.classList.remove("active"));
  if (el.paperSortSelect) el.paperSortSelect.value = "latest";
  applyPaperFilters();
});
document.querySelectorAll("#reqQuickChips .chip").forEach((btn) => {
  btn.addEventListener("click", () => {
    document.querySelectorAll("#reqQuickChips .chip").forEach((c) => c.classList.remove("active"));
    btn.classList.add("active");
    if (el.reqSearchInput) el.reqSearchInput.value = btn.dataset.req || "";
    triggerRequirementRank();
  });
});
el.reqDeepSearchBtn?.addEventListener("click", async () => {
  const req = (el.reqSearchInput?.value || "").trim();
  const baseTopic =
    (state.currentPaper?.review?.keywords || []).slice(0, 2).join(" ") ||
    (el.searchInput?.value || "").trim();
  const combined = [baseTopic, req].filter(Boolean).join(" ").trim();
  if (!combined) {
    toast("Type a requirement or search topic first.");
    return;
  }
  el.searchInput.value = combined;
  await runSearch(combined);
  if (el.paperSortSelect) el.paperSortSelect.value = "relevant";
  switchTab("references");
  applyPaperFilters();
});

function applyNewsFilters() {
  const yearVal = el.newsYearFilter?.value || "all";
  const monthVal = el.newsMonthFilter?.value || "all";
  const srcVal = el.newsSourceFilter?.value || "all";
  const list = state.news.filter((it) => {
    if (yearVal !== "all" && getItemYear(it) !== yearVal) return false;
    if (monthVal !== "all" && getItemYearMonth(it) !== monthVal) return false;
    if (srcVal !== "all" && it.source !== srcVal) return false;
    return true;
  });
  el.newsCountBadge.textContent = `${list.length} / ${state.news.length} stories`;
  el.newsGrid.innerHTML = "";
  if (list.length) list.forEach((it) => el.newsGrid.appendChild(makeResourceCard(it)));
  else el.newsGrid.innerHTML = `<div class="empty-state" style="grid-column:1/-1;">No news stories match the selected date/source filter.</div>`;
}

el.allTypeFilter?.addEventListener("change", applyAllResourceFilters);
el.allYearFilter?.addEventListener("change", () => {
  const all = state.featured.length ? state.featured : [...state.references, ...state.news];
  populateMonthOptions(el.allMonthFilter, all, el.allYearFilter.value);
  applyAllResourceFilters();
});
el.allMonthFilter?.addEventListener("change", applyAllResourceFilters);

el.paperYearFilter?.addEventListener("change", applyPaperFilters);
el.paperSortSelect?.addEventListener("change", applyPaperFilters);

el.newsYearFilter?.addEventListener("change", () => {
  populateMonthOptions(el.newsMonthFilter, state.news, el.newsYearFilter.value);
  applyNewsFilters();
});
el.newsMonthFilter?.addEventListener("change", applyNewsFilters);
el.newsSourceFilter?.addEventListener("change", applyNewsFilters);

function renderAllResourceGrids() {
  const all = state.featured.length ? state.featured : [...state.references, ...state.news, ...state.github, ...state.youtube];
  const total = state.references.length + state.news.length + state.github.length + state.youtube.length;
  el.kpiResources.textContent = String(total);
  el.topResourceCount.textContent = String(total);
  el.tabCountRefs.textContent = String(state.references.length);
  el.tabCountNews.textContent = String(state.news.length);
  if (el.tabCountGithub) el.tabCountGithub.textContent = String(state.github.length);
  if (el.tabCountYoutube) el.tabCountYoutube.textContent = String(state.youtube.length);
  if (el.githubCountBadge) el.githubCountBadge.textContent = `${state.github.length} repos`;
  if (el.youtubeCountBadge) el.youtubeCountBadge.textContent = `${state.youtube.length} videos`;

  if (el.githubGrid) {
    el.githubGrid.innerHTML = "";
    if (state.github.length) state.github.forEach((it) => el.githubGrid.appendChild(makeResourceCard(it)));
    else el.githubGrid.innerHTML = `<div class="empty-state" style="grid-column:1/-1;">No GitHub repos found.</div>`;
  }
  if (el.youtubeGrid) {
    el.youtubeGrid.innerHTML = "";
    if (state.youtube.length) state.youtube.forEach((it) => el.youtubeGrid.appendChild(makeResourceCard(it)));
    else el.youtubeGrid.innerHTML = `<div class="empty-state" style="grid-column:1/-1;">No YouTube videos found.</div>`;
  }

  populateYearOptions(el.allYearFilter, all);
  populateMonthOptions(el.allMonthFilter, all, el.allYearFilter?.value || "all");
  populateYearOptions(el.paperYearFilter, state.references);
  populateYearOptions(el.newsYearFilter, state.news);
  populateMonthOptions(el.newsMonthFilter, state.news, el.newsYearFilter?.value || "all");

  applyAllResourceFilters();
  applyPaperFilters();
  applyNewsFilters();
}

function renderChunks(filter = "") {
  const q = filter.trim().toLowerCase();
  const list = state.chunks.filter(
    (c) => !q || c.text.toLowerCase().includes(q) || c.section.toLowerCase().includes(q) || String(c.index).includes(q)
  );
  el.tabCountChunks.textContent = String(state.chunks.length);
  el.chunkList.innerHTML = "";
  if (!list.length) {
    el.chunkList.innerHTML = `<div class="empty-state">No matching chunks.</div>`;
    return;
  }
  for (const ch of list) {
    const row = document.createElement("div");
    row.className = "chunk-row";
    const meta = document.createElement("div");
    meta.className = "chunk-meta";
    meta.innerHTML = `
      <div class="chunk-tags">
        <span class="badge badge-dark">Chunk #${ch.index}</span>
        <span class="badge">${ch.section.toUpperCase()}</span>
        <span class="badge">Page ${ch.page}</span>
        <span class="mono" style="font-size:0.68rem;color:var(--text-dim);">${ch.word_count} words · ~${ch.est_tokens} tok</span>
      </div>
    `;
    const play = document.createElement("button");
    play.type = "button";
    play.className = "btn-secondary btn-sm";
    play.textContent = "▶ Listen";
    play.addEventListener("click", () => playAudioText(ch.text, `Chunk #${ch.index} (${ch.section})`));
    meta.appendChild(play);

    const p = document.createElement("p");
    p.className = "chunk-text";
    p.textContent = ch.text;
    row.append(meta, p);
    el.chunkList.appendChild(row);
  }
}

let lastRagAnswer = "";

el.ragAskBtn?.addEventListener("click", async () => {
  const pid = state.currentPaper?.paper_id;
  const q = (el.ragQuestionInput?.value || "").trim();
  if (!pid) return toast("Upload or analyze a PDF paper first to use Open RAG.");
  if (!q) return toast("Type a question for Open RAG.");
  const loc = el.langSelect?.value || "te-IN";
  el.ragAskBtn.disabled = true;
  el.ragAskBtn.textContent = "Retrieving…";
  try {
    const r = await fetch("/api/rag/ask", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        paper_id: pid,
        question: q,
        target_locale: loc,
        simple_mode: Boolean(el.simpleModeToggle?.checked ?? true),
        top_k: 4,
      }),
    });
    const d = await r.json();
    if (!r.ok) throw new Error(d.detail || "Open RAG failed");
    lastRagAnswer = d.answer || "";
    el.ragAnswerText.textContent = lastRagAnswer;
    el.ragSourcesRow.innerHTML = "";
    for (const sc of d.source_chunks || []) {
      const sp = document.createElement("span");
      sp.className = "badge";
      sp.textContent = `Chunk #${sc.index} · p.${sc.page} (${sc.rag_score}%)`;
      el.ragSourcesRow.appendChild(sp);
    }
    el.ragAnswerPanel.classList.remove("hidden");
    el.ragListenBtn.classList.remove("hidden");
    if (d.agent_report) renderAgentReport(d.agent_report);
    toast(`Open RAG answered from ${(d.source_chunks || []).length} grounded chunks (${loc})!`);
  } catch (err) {
    toast(`Open RAG error: ${err.message}`);
  } finally {
    el.ragAskBtn.disabled = false;
    el.ragAskBtn.textContent = "Ask Open RAG";
  }
});

el.ragQuestionInput?.addEventListener("keydown", (e) => {
  if (e.key === "Enter") { e.preventDefault(); el.ragAskBtn?.click(); }
});

el.ragListenBtn?.addEventListener("click", () => {
  if (!lastRagAnswer) return;
  playAudioText(lastRagAnswer, `Open RAG Answer (${el.langSelect?.value || "te-IN"})`);
});

el.chunkSearchInput.addEventListener("input", () => renderChunks(el.chunkSearchInput.value));

function renderDictionary() {
  el.tabCountDict.textContent = String(state.dictionary.length);
  el.dictCountBadge.textContent = `${state.dictionary.length} terms`;
  el.kpiDict.textContent = String(state.dictionary.length);
  el.dictGrid.innerHTML = "";
  for (const d of state.dictionary) {
    const card = document.createElement("div");
    card.className = "dict-card";
    const head = document.createElement("div");
    head.className = "dict-head";
    const term = document.createElement("span");
    term.className = "dict-term";
    term.textContent = d.term;
    const freq = document.createElement("span");
    freq.className = "badge";
    freq.textContent = `${d.count}×`;
    head.append(term, freq);

    const def = document.createElement("p");
    def.className = "dict-def";
    def.textContent = d.definition;

    const ctx = document.createElement("p");
    ctx.className = "dict-ctx";
    ctx.textContent = d.context || "";

    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "btn-ghost btn-sm";
    btn.style.alignSelf = "flex-start";
    btn.style.padding = "2px 6px";
    btn.textContent = "Lookup Live Definition";
    btn.addEventListener("click", () => lookupWord(d.raw_term || d.term));

    card.append(head, def, ctx, btn);
    el.dictGrid.appendChild(card);
  }
}

function applyPaperPayload(data) {
  state.currentPaper = data;
  state.chunks = data.chunks || [];
  state.dictionary = data.dictionary || [];
  state.references = data.references || [];
  state.news = data.news || [];
  state.github = data.github || [];
  state.youtube = data.youtube || [];
  state.featured = data.featured_resources || [];

  const rv = data.review || {};
  el.loadedPdfTitle.textContent = data.filename || rv.title;
  el.loadedPdfSub.textContent = `${rv.page_count} pages · ${rv.chunk_count} chunks · ${rv.total_words.toLocaleString()} words · ${data.total_resources} live references & news (${data.elapsed_ms} ms)`;
  if (data.thumbnail_url && el.uploadedPdfThumb && el.pdfDropIcon) {
    el.uploadedPdfThumb.src = `${data.thumbnail_url}?_=${Date.now()}`;
    el.uploadedPdfThumb.classList.remove("hidden");
    el.pdfDropIcon.classList.add("hidden");
  }

  el.kpiPages.textContent = String(rv.page_count || 0);
  el.kpiChunks.textContent = String(rv.chunk_count || 0);
  el.kpiWords.textContent = (rv.total_words || 0).toLocaleString();
  el.kpiTokens.textContent = (rv.est_tokens || 0).toLocaleString();
  el.readReviewBtn.disabled = false;
  if (el.translateReviewBtn) el.translateReviewBtn.disabled = false;
  if (el.explainSimpleBtn) el.explainSimpleBtn.disabled = false;
  if (el.explainKidBtn) el.explainKidBtn.disabled = false;

  el.reviewTitle.textContent = rv.title || "Research Paper Review";
  el.reviewReadTime.textContent = `${rv.read_minutes || 0} min read`;
  el.reviewGrid.innerHTML = `
    <div class="review-box review-box-wide"><h3>Executive Summary</h3><p>${rv.summary || ""}</p></div>
    <div class="review-box"><h3>Methodology &amp; Architecture</h3><p>${rv.methodology || ""}</p></div>
    <div class="review-box"><h3>Key Findings &amp; Results</h3><p>${rv.key_findings || ""}</p></div>
    <div class="review-box"><h3>Conclusion</h3><p>${rv.conclusion || ""}</p></div>
    <div class="review-box"><h3>Limitations</h3><p>${rv.limitations || ""}</p></div>
  `;

  el.keywordChips.innerHTML = "";
  for (const kw of rv.keywords || []) {
    const ch = document.createElement("button");
    ch.type = "button";
    ch.className = "chip";
    ch.textContent = kw;
    ch.addEventListener("click", () => {
      el.searchInput.value = kw;
      runSearch(kw);
    });
    el.keywordChips.appendChild(ch);
  }

  el.resourcesMeta.textContent = `Auto-fetched ${state.featured.length} featured (${state.references.length} papers + ${state.news.length} news) in ${data.elapsed_ms} ms`;

  renderChunks();
  renderDictionary();
  renderAllResourceGrids();
  openPdfViewer({ id: data.paper_id, title: rv.title || data.filename, url: data.pdf_url, pdfUrl: data.pdf_url, isRemote: false });
  setStatus("ok", "Paper analyzed & ready");
}

// Search Flow (auto-opens first PDF in viewer!)
async function runSearch(query) {
  const q = (query || "").trim();
  if (!q) return;
  setStatus("busy", `Searching "${q}"…`);
  el.searchBtn.disabled = true;
  el.searchBtn.textContent = "Searching…";
  try {
    const r = await fetch(`/api/search?q=${encodeURIComponent(q)}`);
    const d = await r.json();
    if (!r.ok) throw new Error(d.detail || "Search failed");
    state.references = d.papers || [];
    state.news = d.news || [];
    state.github = d.github || [];
    state.youtube = d.youtube || [];
    state.featured = d.featured_resources || [];
    const srcBreak = Object.entries(d.source_counts || {}).map(([k, v]) => `${k}: ${v}`).join(" · ");
    el.resourcesMeta.textContent = `Query "${d.query}": ${d.total_resources} real resources (${srcBreak}) in ${d.elapsed_ms} ms`;
    renderAllResourceGrids();
    switchTab("resources");

    // Automatically open the top PDF paper in the built-in viewer
    const firstPdf = state.references.find((p) => p.pdf_url);
    if (firstPdf) {
      openPdfViewer({ id: firstPdf.id, title: firstPdf.title, url: firstPdf.url, pdfUrl: firstPdf.pdf_url, isRemote: true });
    }
    setStatus("ok", `Found ${d.total_resources} resources`);
    toast(`Loaded ${d.total_resources} papers & news for "${d.query}"`);
  } catch (err) {
    setStatus("err", "Search failed");
    toast(`Search error: ${err.message}`);
  } finally {
    el.searchBtn.disabled = false;
    el.searchBtn.textContent = "Search Papers & News";
  }
}

el.searchForm.addEventListener("submit", (e) => {
  e.preventDefault();
  runSearch(el.searchInput.value);
});

// Upload PDF Flow
async function uploadPdfFile(file) {
  if (!file || !file.name.toLowerCase().endsWith(".pdf")) {
    toast("Please select a valid .pdf file.");
    return;
  }
  setStatus("busy", "Extracting, chunking & finding 10+ resources…");
  const fd = new FormData();
  fd.append("file", file);
  try {
    const r = await fetch("/api/upload-pdf", { method: "POST", body: fd });
    const d = await r.json();
    if (!r.ok) throw new Error(d.detail || "Upload failed");
    applyPaperPayload(d);
    switchTab("resources");
    toast(`Done! ${d.chunks.length} chunks, ${d.dictionary.length} glossary terms & ${d.total_resources} live resources.`);
  } catch (err) {
    setStatus("err", "Upload failed");
    toast(`PDF error: ${err.message}`, 4500);
  }
}

el.browsePdfBtn.addEventListener("click", () => el.pdfFileInput.click());
el.pdfFileInput.addEventListener("change", () => {
  const f = el.pdfFileInput.files?.[0];
  if (f) uploadPdfFile(f);
});
el.dropzone.addEventListener("dragover", (e) => { e.preventDefault(); el.dropzone.classList.add("dragover"); });
el.dropzone.addEventListener("dragleave", () => el.dropzone.classList.remove("dragover"));
el.dropzone.addEventListener("drop", (e) => {
  e.preventDefault();
  el.dropzone.classList.remove("dragover");
  const f = e.dataTransfer?.files?.[0];
  if (f) uploadPdfFile(f);
});

// Hamburger Menu — Hide / Show Left Audio Control Rail
function setSidebarHidden(hidden, persist = true) {
  if (!el.workspace || !el.sidebarToggleBtn) return;
  el.workspace.classList.toggle("sidebar-collapsed", hidden);
  el.sidebarToggleBtn.setAttribute("aria-expanded", hidden ? "false" : "true");
  el.sidebarToggleBtn.title = hidden
    ? "Show left audio & tools panel"
    : "Hide left audio & tools panel";
  if (persist) {
    try { localStorage.setItem("scholarstudio_sidebar_hidden", hidden ? "1" : "0"); } catch {}
  }
}

el.sidebarToggleBtn?.addEventListener("click", () => {
  const isCurrentlyHidden = el.workspace?.classList.contains("sidebar-collapsed");
  setSidebarHidden(!isCurrentlyHidden, true);
});

// Init
try {
  const savedHidden = localStorage.getItem("scholarstudio_sidebar_hidden") === "1";
  setSidebarHidden(savedHidden, false);
  const savedRole = localStorage.getItem("scholarstudio_role");
  if (savedRole && SPEAKING_ROLES[savedRole]) applySpeakingRole(savedRole, false);
  else applySpeakingRole("narrator", false);
} catch {
  syncSliders();
}
loadVoices();
loadBookmarks();
