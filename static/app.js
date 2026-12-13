const $ = (selector) => document.querySelector(selector);
const escapeHtml = (value) => String(value).replace(/[&<>"']/g, (char) => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[char]));
let state;

async function refresh() {
  const response = await fetch('/api/state');
  if (!response.ok) throw new Error('Unable to load demo state');
  state = await response.json();
  render();
}

function render() {
  const {reports, teams, plan, roads, sectors} = state;
  $('#metric-reports').textContent = reports.length;
  $('#nav-count').textContent = reports.length;
  $('#metric-priority').textContent = plan.metrics.high_priority;
  $('#metric-priority-sub').textContent = `vs ${plan.baseline_metrics.high_priority} first-come-first-served`;
  $('#metric-review').textContent = plan.awaiting_review;
  $('#metric-duplicates').textContent = plan.duplicates;
  $('#assignments').innerHTML = teams.map(team => {
    const assignment = plan.assignments.find(a => a.team === team.id);
    const report = assignment && reports.find(r => r.id === assignment.report);
    return `<div class="assignment"><div class="team-badge" style="background:${team.color}">${escapeHtml(team.id)}</div><div class="assignment-main"><strong>${escapeHtml(team.name)} → ${report ? escapeHtml(report.sector) : 'Unassigned'}</strong><span>${report ? `${escapeHtml(report.category_label)} · ${report.people} people · ${escapeHtml(report.id)}` : 'No eligible request in this cycle'}</span></div><div class="assignment-side"><strong>${assignment ? assignment.minutes + ' min' : '—'}</strong><span>${assignment ? escapeHtml(assignment.path.join(' → ')) : '—'}</span></div></div>`;
  }).join('');
  const maxPriority = Math.max(plan.metrics.high_priority, plan.baseline_metrics.high_priority, 1);
  const maxObjective = Math.max(plan.metrics.objective, plan.baseline_metrics.objective, 1);
  $('#comparison').innerHTML = [
    ['High-priority reached',plan.metrics.high_priority,plan.baseline_metrics.high_priority,maxPriority],
    ['Urgency-weighted score',plan.metrics.objective,plan.baseline_metrics.objective,maxObjective],
  ].map(([label, modelValue, base, max]) => `<div class="compare-row"><span>${label} · ReliefFlow</span><strong>${modelValue}</strong><div class="bar-track"><i class="model" style="width:${100*modelValue/max}%"></i></div></div><div class="compare-row"><span>${label} · first received</span><strong>${base}</strong><div class="bar-track"><i style="width:${100*base/max}%"></i></div></div>`).join('');
  $('#roads').innerHTML = roads.filter(r => r.closed).map(r => `<div class="road-row"><span>${escapeHtml(r.a)} ↔ ${escapeHtml(r.b)}</span><button data-a="${escapeHtml(r.a)}" data-b="${escapeHtml(r.b)}">CLOSED · REOPEN</button></div>`).join('') || '<div class="road-row">All roads open.</div>';
  $('#road-select').innerHTML = roads.filter(r => !r.closed).map(r => `<option value="${escapeHtml(r.a)}|${escapeHtml(r.b)}">${escapeHtml(r.a)} ↔ ${escapeHtml(r.b)}</option>`).join('');
  $('#close-road').disabled = !roads.some(r => !r.closed);
  $('#report-list').innerHTML = reports.map(report => {
    const status = report.duplicate_of ? `<span class="status-pill duplicate">Possible duplicate · ${report.duplicate_of}</span>` : report.review ? '<span class="status-pill review">Human review</span>' : '<span class="status-pill">Ready for planning</span>';
    const review = (report.review || report.duplicate_of) ? `<button class="review-button" data-review="${escapeHtml(report.id)}">Review</button>` : '';
    return `<div class="report-row" title="Model confidence score: ${report.confidence}; not calibrated"><div><span class="report-id">${escapeHtml(report.id)} · ${report.people} people</span><div class="report-text">${escapeHtml(report.text)}</div></div><div class="cell">${escapeHtml(report.sector)}</div><div class="cell category">${escapeHtml(report.category_label)}</div><div>${status}${review}</div></div>`;
  }).join('');
  const sectorSelect = $('#report-sector');
  if (!sectorSelect.options.length) sectorSelect.innerHTML = Object.keys(sectors).map(name => `<option value="${escapeHtml(name)}">${escapeHtml(name)}</option>`).join('');
  renderIncident(state.incident);
}

function renderIncident(incident) {
  $('#incident-id').textContent = incident.id;
  $('#incident-location').textContent = incident.location;
  const priority = $('#incident-priority');
  priority.className = `priority-pill ${incident.priority}`;
  priority.textContent = incident.priority;
  $('#incident-headline').textContent = incident.headline;
  $('#incident-description').textContent = incident.description;
  $('#incident-agency').textContent = incident.agency;
  $('#incident-caller').textContent = incident.caller;
  $('#incident-status').textContent = incident.update_options[incident.scene] || 'Fire reported';
  $('#incident-alert-count').textContent = incident.needs_operator_review ? '1' : '0';
  $('#operator-alert').className = `operator-alert${incident.needs_operator_review ? ' urgent' : ''}`;
  $('#operator-alert').innerHTML = incident.needs_operator_review
    ? '<strong>New information needs review</strong><span>Reassess the reported risk and relay the update to the dispatcher. No team is dispatched by this demo.</span>'
    : '<strong>No unreviewed update</strong><span>Monitor the caller and follow the emergency dispatcher’s instructions.</span>';
  $('#ack-incident').disabled = !incident.needs_operator_review;
  $('#incident-events').innerHTML = incident.events.slice().reverse().map(event => `<li><b>${event.index}</b>${escapeHtml(event.label)}</li>`).join('');
  $('#safety-steps').innerHTML = incident.steps.map(step => `<li class="${step.done ? 'done' : ''}"><div class="step-copy">${escapeHtml(step.text)}<a href="${escapeHtml(step.source)}" target="_blank" rel="noopener noreferrer">Official guidance ↗</a></div><button type="button" class="step-check" data-step="${escapeHtml(step.id)}" data-done="${step.done ? 'false' : 'true'}" aria-label="${step.done ? 'Mark incomplete' : 'Mark complete'}: ${escapeHtml(step.text)}">${step.done ? '✓ Done' : 'Mark done'}</button></li>`).join('');
  $('#quick-updates').innerHTML = Object.entries(incident.update_options).map(([key,label]) => `<button type="button" data-scene="${escapeHtml(key)}">${escapeHtml(label)} ↗</button>`).join('');
}

async function postIncident(path, body = {}) {
  const response = await fetch(`/api/incident/${path}`, {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(body)});
  const result = await response.json();
  if (!response.ok) throw new Error(result.error || 'Could not save incident update.');
  state.incident = result.incident;
  renderIncident(state.incident);
}

$('#quick-updates').addEventListener('click', async event => {
  const button = event.target.closest('button[data-scene]');
  if (!button) return;
  try {
    await postIncident('update', {scene:button.dataset.scene});
    $('#keyword-result').textContent = 'Update sent in this simulation. The operations desk now needs to review it.';
  } catch (error) { $('#keyword-result').textContent = error.message; }
});
$('#find-keyword').addEventListener('click', async () => {
  const box = $('#keyword-result');
  box.textContent = '';
  try {
    const response = await fetch('/api/incident/suggest', {method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({text:$('#incident-keywords').value})});
    const result = await response.json();
    if (!response.ok) throw new Error(result.error || 'Could not check words.');
    const hint = result.suggestion;
    box.innerHTML = `<span>${escapeHtml(hint.message)}</span>${hint.scene ? `<button type="button" data-confirm-scene="${escapeHtml(hint.scene)}">Confirm: ${escapeHtml(hint.label)} ↗</button>` : ''}`;
  } catch (error) { box.textContent = error.message; }
});
$('#keyword-result').addEventListener('click', async event => {
  const button = event.target.closest('button[data-confirm-scene]');
  if (!button) return;
  try {
    await postIncident('update', {scene:button.dataset.confirmScene});
    $('#incident-keywords').value = '';
    $('#keyword-result').textContent = 'Confirmed update sent in this simulation. The operations desk now needs to review it.';
  } catch (error) { $('#keyword-result').textContent = error.message; }
});
$('#safety-steps').addEventListener('click', async event => {
  const button = event.target.closest('button[data-step]');
  if (!button) return;
  try { await postIncident('step', {step:button.dataset.step, done:button.dataset.done === 'true'}); }
  catch (error) { alert(error.message); }
});
$('#ack-incident').addEventListener('click', async () => {
  try { await postIncident('acknowledge'); }
  catch (error) { alert(error.message); }
});
$('#reset-incident').addEventListener('click', async () => {
  try { await postIncident('reset'); }
  catch (error) { alert(error.message); }
});

$('#open-form').addEventListener('click', () => $('#report-dialog').showModal());
$('#close-form').addEventListener('click', () => $('#report-dialog').close());
$('#report-form').addEventListener('submit', async (event) => {
  event.preventDefault();
  $('#form-error').textContent = '';
  const response = await fetch('/api/reports', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({text:$('#report-text').value, sector:$('#report-sector').value, people:$('#report-people').value})});
  const result = await response.json();
  if (!response.ok) {$('#form-error').textContent = result.error || 'Could not add report.'; return;}
  $('#report-dialog').close();
  $('#report-form').reset();
  await refresh();
  location.hash = '#reports';
});
$('#roads').addEventListener('click', async (event) => {
  const button = event.target.closest('button[data-a]');
  if (!button) return;
  await fetch('/api/roads', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({a:button.dataset.a,b:button.dataset.b})});
  await refresh();
});
$('#close-road').addEventListener('click', async () => {
  const [a,b] = $('#road-select').value.split('|');
  if (!a || !b) return;
  await fetch('/api/roads', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({a,b})});
  await refresh();
});
let reviewReport;
$('#report-list').addEventListener('click', async (event) => {
  const button = event.target.closest('button[data-review]');
  if (!button) return;
  reviewReport = state.reports.find(r => r.id === button.dataset.review);
  $('#review-id').textContent = reviewReport.id;
  $('#review-text').textContent = reviewReport.text;
  $('#review-category').value = reviewReport.category;
  $('#review-unique').checked = false;
  $('#unique-option').hidden = !reviewReport.duplicate_of;
  $('#duplicate-id').textContent = reviewReport.duplicate_of || '';
  $('#review-error').textContent = '';
  $('#review-dialog').showModal();
});
$('#close-review').addEventListener('click', () => $('#review-dialog').close());
$('#review-form').addEventListener('submit', async event => {
  event.preventDefault();
  const confirmed_unique = Boolean(reviewReport.duplicate_of && $('#review-unique').checked);
  if (reviewReport.duplicate_of && !confirmed_unique) {$('#review-error').textContent = 'Confirm that this is a separate request before including it in planning.'; return;}
  const response = await fetch(`/api/reports/${encodeURIComponent(reviewReport.id)}/review`, {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({category:$('#review-category').value,confirmed_unique})});
  if (!response.ok) {$('#review-error').textContent = 'Could not save review.'; return;}
  $('#review-dialog').close();
  await refresh();
});
refresh().catch(error => {$('#assignments').textContent = error.message;});
