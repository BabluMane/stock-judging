/* promises.js — every promises run, on the leaderboard page. Reads
   data/audits-index.json. Needed because most companies with a run have no
   review, so no leaderboard row leads to them. */

async function initPromiseRuns() {
  const host = document.getElementById("promise-runs-host");
  if (!host) return;
  const runs = await loadAuditIndex();
  if (!runs.length) {
    host.innerHTML = `<p class="panel-note">The list of promise runs could not be loaded.</p>`;
    return;
  }
  const count = document.getElementById("promise-runs-count");
  if (count) count.textContent = `${runs.length} companies · click a row for every promise`;
  const color = (s) => (s === null ? "var(--text-faint)" : s >= 7 ? "var(--pos)" : s >= 5 ? "var(--warn)" : "var(--neg)");
  host.innerHTML = `
    <div class="rank-list">
      <div class="rank-head rank-grid-2" aria-hidden="true">
        <span></span><span>Company</span><span class="rh-num">Score of 10</span><span class="rh-num">Calls graded</span>
      </div>
      ${runs
        .map(
          (r, i) => `
      <a class="rank-row rank-grid-2" href="company.html?symbol=${encodeURIComponent(r.symbol)}" style="text-decoration:none;color:inherit;">
        <span class="rank-num">${i + 1}</span>
        <span class="rank-id">
          <span class="rank-name">${escapeHTML(r.name)}<span class="ticker">${escapeHTML(r.symbol)}</span></span>
          <span class="rank-meta">as of ${escapeHTML(r.review_date)}</span>
        </span>
        <span class="rank-vals">
          <span class="rank-val"><span class="rv-label">Score of 10</span><span class="rv-num num" style="color:${color(r.score)}">${fmtNum(r.score, 1)}</span></span>
          <span class="rank-val"><span class="rv-label">Calls graded</span><span class="rv-num num dim">${r.graded}</span></span>
        </span>
      </a>`
        )
        .join("")}
    </div>`;
}
