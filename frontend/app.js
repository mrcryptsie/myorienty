// MyOrienty frontend interactions
// - captures the form
// - shows progress bar while requesting server
// - renders recommendations
// - posts feedback to /api/feedback (Flask)

const form = document.getElementById('student-form');
const generateBtn = document.getElementById('btn-generate');
const progressBar = document.getElementById('progress-bar');
const progressContainer = document.getElementById('progress');
const resultsGrid = document.getElementById('results');

function sleep(ms) {
  return new Promise(resolve => setTimeout(resolve, ms));
}

function formatScore(n) {
  return Math.round(n * 100);
}

async function simulateProgress(duration = 2200) {
  progressContainer.classList.remove('progress-hidden');
  progressBar.style.width = '4%';
  const steps = 20;
  for (let i = 0; i < steps; i++) {
    const p = 4 + Math.round((i / (steps - 1)) * 96);
    progressBar.style.width = p + '%';
    await sleep(duration / steps);
  }
  await sleep(200);
  progressContainer.classList.add('progress-hidden');
}

async function fetchRecommendations(input) {
  try {
    const resp = await fetch('http://localhost:5000/api/recommend', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify(input)
    });
    if (!resp.ok) throw new Error('Erreur réseau');
    const data = await resp.json();
    return data.recommendations || [];
  } catch (e) {
    console.warn('Serveur indisponible, mode mock activé', e);
    return mockRecommendations(input);
  }
}

// keep mock as fallback
function mockRecommendations(input) {
  const seed = (input.nom || '').length + (input.serie_id || '').toString().length + (input.aspirations || '').length;
  const base = ['Informatique et numérique', 'Médecine', 'Droit', 'Génie civil', 'Marketing', 'Design', 'Sciences de gestion'];
  const recs = [];
  for (let i = 0; i < 6; i++) {
    const name = base[(seed + i) % base.length];
    recs.push({
      filiere_id: `mock-${i}`,
      filiere_nom: name,
      score: Math.abs(Math.sin((seed + i) * 12.9898) * 43758.5453) % 1,
      explication: 'Suggestion mock pour démonstration.'
    });
  }
  return recs.sort((a,b) => b.score - a.score);
}

function createCard(rec) {
  const card = document.createElement('div');
  card.className = 'card';
  card.innerHTML = `
    <div class="card-header">
      <h3>${rec.filiere_nom || rec.title}</h3>
      <div class="score">${formatScore(rec.score)}%</div>
    </div>
    <p class="muted">${rec.explication || rec.description || ''}</p>
    <div class="card-actions">
      <button class="btn btn-like" data-id="${rec.filiere_id || rec.id}">J'aime</button>
      <button class="btn btn-dislike" data-id="${rec.filiere_id || rec.id}">Je n'aime pas</button>
      <button class="btn btn-details" data-id="${rec.filiere_id || rec.id}">Détails</button>
    </div>
  `;
  return card;
}

function renderRecommendations(list) {
  resultsGrid.innerHTML = '';
  for (const rec of list) {
    const card = createCard(rec);
    resultsGrid.appendChild(card);
  }
}

async function handleFeedback(event) {
  const btn = event.target.closest('button');
  if (!btn) return;
  const id = btn.dataset.id;
  if (btn.classList.contains('btn-like') || btn.classList.contains('btn-dislike')) {
    const feedback = btn.classList.contains('btn-like') ? 1 : -1;
    try {
      const resp = await fetch('http://localhost:5000/api/feedback', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({recommandation_id: id, liked: feedback === 1})
      });
      if (!resp.ok) throw new Error('feedback HTTP error');
      btn.disabled = true;
      btn.textContent = btn.classList.contains('btn-like') ? 'Merci' : 'Reçu';
    } catch (e) {
      console.warn('Envoi du feedback échoué, sauvegarde locale', e);
      // fallback local
      btn.disabled = true;
      btn.textContent = 'Reçu (local)';
    }
  }
  if (btn.classList.contains('btn-details')) {
    alert('Affichage des détails pour ' + id + '\n\n(Placeholder)');
  }
}

form.addEventListener('submit', async (e) => {
  e.preventDefault();
  generateBtn.disabled = true;
  const fd = new FormData(form);
  const payload = {
    nom: fd.get('nom'),
    prenom: fd.get('prenom'),
    serie_id: fd.get('serie'),
    releves_notes: parseNotes(fd.get('notes')),
    aspirations: (fd.get('aspirations') || '').split(';').map(s => s.trim()).filter(Boolean),
    preferences: []
  };
  await simulateProgress(2100);
  const recs = await fetchRecommendations(payload);
  renderRecommendations(recs);
  generateBtn.disabled = false;
});

function parseNotes(s) {
  if (!s) return [];
  return s.split(',').map(pair => {
    const [mid, note] = pair.split(':').map(x => x.trim());
    return {matiere_id: parseInt(mid, 10), note: parseFloat(note)};
  }).filter(Boolean);
}

resultsGrid.addEventListener('click', handleFeedback);

// Small UX: prefill sample values for demo
window.addEventListener('load', () => {
  document.getElementById('name').value = 'Samira';
  document.getElementById('series').value = 'Série: Mathématiques';
  document.getElementById('aspiration').value = 'Informatique, IA';
});
