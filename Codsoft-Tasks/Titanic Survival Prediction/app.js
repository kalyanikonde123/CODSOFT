/* ═══════════════════════════════════════════════════════
   TITANIC SURVIVAL PREDICTION — app.js
   Dataset convention: Survived = 1, Did Not Survive = 0
   Animated star field + rule-based prediction engine
═══════════════════════════════════════════════════════ */

/* ── Generate star field ──────────────────────────────── */
(function generateStars() {
  const container = document.getElementById('stars');
  if (!container) return;
  const count = 160;
  for (let i = 0; i < count; i++) {
    const star = document.createElement('div');
    star.className = 'star';
    const size = Math.random() * 2.2 + 0.4;
    star.style.cssText = `
      width: ${size}px;
      height: ${size}px;
      top: ${Math.random() * 95}%;
      left: ${Math.random() * 100}%;
      --dur: ${(Math.random() * 4 + 2).toFixed(1)}s;
      --delay: ${(Math.random() * 6).toFixed(1)}s;
      --min-op: ${(Math.random() * 0.3 + 0.1).toFixed(2)};
    `;
    container.appendChild(star);
  }
})();


/* ══════════════════════════════════════════════════════
   SURVIVAL PREDICTION ENGINE
   
   YOUR DATASET CONVENTION:
     Survived = 1  →  passenger lived
     Survived = 0  →  passenger died
   
   Historical survival rates from actual Titanic data:
     Female 1st: 97%  |  Male 1st: 37%
     Female 2nd: 92%  |  Male 2nd: 16%
     Female 3rd: 50%  |  Male 3rd: 14%
     Child (any class): significantly higher odds
   
   Engine: score > 50 → Survived (label=1), score < 50 → Died (label=0)
══════════════════════════════════════════════════════ */

function predictSurvival(passenger) {
  const factors = [];
  const { pclass, sex, age, sibsp, parch, fare, embarked, cabin } = passenger;

  const familySize = sibsp + parch + 1;
  const isChild    = age !== null && age < 15;
  const isAlone    = familySize === 1;
  const hasCabin   = cabin && cabin.trim().length > 0;

  // ── BASE RATE: sex × class (actual historical %) ─────
  // Higher score = more likely to have Survived (label 1)
  let score;

  if (isChild) {
    const rates = { 1: 90, 2: 88, 3: 46 };
    score = rates[pclass] ?? 46;
    factors.push({
      text: `Age ${age} — children received evacuation priority under "women and children first".`,
      type: 'positive'
    });
  } else if (sex === 'female') {
    const rates = { 1: 96, 2: 88, 3: 50 };
    score = rates[pclass] ?? 50;
    factors.push({
      text: 'Female passenger — "women and children first" gave women priority access to lifeboats.',
      type: 'positive'
    });
  } else {
    // Male adult — low base survival rate
    const rates = { 1: 37, 2: 16, 3: 14 };
    score = rates[pclass] ?? 14;
    factors.push({
      text: 'Male passenger — male survival rate was only ~19% overall. Most men were turned away from lifeboats.',
      type: 'negative'
    });
  }

  // ── CLASS CONTEXT FACTOR ─────────────────────────────
  if (pclass === 1) {
    factors.push({
      text: '1st class — upper deck cabins with direct lifeboat access. Crew guided 1st class passengers personally.',
      type: 'positive'
    });
  } else if (pclass === 2) {
    factors.push({
      text: '2nd class — mid-ship location with moderate lifeboat access. Survival rate ~47%.',
      type: 'neutral'
    });
  } else {
    factors.push({
      text: '3rd class (steerage) — deep below-deck berths. Many passengers never found a clear path to lifeboats.',
      type: 'negative'
    });
  }

  // ── AGE MODIFIER ─────────────────────────────────────
  if (!isChild) {
    if (age >= 15 && age <= 35) {
      score += 3;
    } else if (age > 60) {
      score -= 8;
      factors.push({
        text: `Age ${age} — elderly passengers struggled to navigate crowded, tilting decks in the chaos.`,
        type: 'negative'
      });
    }
  }

  // ── FARE MODIFIER ────────────────────────────────────
  if (fare >= 200) {
    score += 7;
    factors.push({
      text: `Very high fare £${fare.toFixed(2)} — suite or premium cabin on the highest decks, steps from lifeboats.`,
      type: 'positive'
    });
  } else if (fare >= 50 && pclass <= 2) {
    score += 4;
    factors.push({
      text: `Fare £${fare.toFixed(2)} — comfortable berth with relatively good deck access.`,
      type: 'positive'
    });
  } else if (fare < 8 && pclass === 3) {
    score -= 6;
    factors.push({
      text: `Very low fare £${fare.toFixed(2)} — cheapest steerage berths were furthest from the boat deck.`,
      type: 'negative'
    });
  }

  // ── FAMILY SIZE MODIFIER ─────────────────────────────
  if (familySize === 2 || familySize === 3) {
    score += 5;
    factors.push({
      text: `Family size ${familySize} — small groups moved quickly and helped each other reach lifeboats.`,
      type: 'positive'
    });
  } else if (familySize === 4) {
    score += 2;
  } else if (isAlone) {
    score -= 3;
    factors.push({
      text: 'Travelling alone — no one to guide them or help secure a lifeboat spot.',
      type: 'negative'
    });
  } else if (familySize >= 5) {
    score -= 7;
    factors.push({
      text: `Large family of ${familySize} — coordinating so many people fatally delayed evacuation.`,
      type: 'negative'
    });
  }

  // ── CABIN DECK MODIFIER ──────────────────────────────
  if (hasCabin) {
    const deck = cabin.trim()[0].toUpperCase();
    if (deck === 'A' || deck === 'B') {
      score += 8;
      factors.push({
        text: `Cabin ${cabin.toUpperCase()} — Deck ${deck} is directly beside the boat deck where lifeboats launched.`,
        type: 'positive'
      });
    } else if (deck === 'C') {
      score += 5;
      factors.push({
        text: `Cabin ${cabin.toUpperCase()} — Deck C is one level below boat deck with quick staircase access.`,
        type: 'positive'
      });
    } else if (deck === 'D' || deck === 'E') {
      score += 2;
    } else if (deck === 'F' || deck === 'G') {
      score -= 4;
    }
  }

  // ── EMBARKATION MODIFIER ─────────────────────────────
  if (embarked === 'C') {
    score += 3; // Cherbourg had more 1st class passengers
  } else if (embarked === 'Q' && pclass === 3) {
    score -= 2; // Queenstown — almost entirely 3rd class emigrants
  }

  // ── CLAMP & FINALISE ─────────────────────────────────
  score = Math.max(4, Math.min(96, Math.round(score)));

  /*
   * DATASET LOGIC:
   *   score >= 50  →  survived = true   →  dataset label = 1
   *   score <  50  →  survived = false  →  dataset label = 0
   */
  const survived     = score >= 50;   // true = survived (label 1)
  const datasetLabel = survived ? 1 : 0;

  return { survived, probability: score, datasetLabel, factors };
}


/* ══════════════════════════════════════════════════════
   CHARACTER SVG SYSTEM
   survived=true  (label 1) → happy character
   survived=false (label 0) → ghost / sad character
══════════════════════════════════════════════════════ */

function getCharacterSVG(survived, sex, age) {
  const isChild = age < 12;

  // label 0 = did not survive → ghost
  if (!survived) {
    return `
      <svg viewBox="0 0 120 180" width="120" height="180" xmlns="http://www.w3.org/2000/svg"
           style="animation: floatGhost 3s ease-in-out infinite;">
        <style>
          @keyframes floatGhost {
            0%,100%{transform:translateY(0) rotate(-2deg)}
            50%{transform:translateY(-12px) rotate(2deg)}
          }
        </style>
        <ellipse cx="60" cy="80" rx="32" ry="40" fill="#8899aa" opacity="0.6"/>
        <path d="M28,90 Q28,130 35,140 Q44,150 60,148 Q76,150 85,140 Q92,130 92,90" fill="#8899aa" opacity="0.6"/>
        <path d="M28,130 Q36,140 44,130 Q52,120 60,130 Q68,140 76,130 Q84,120 92,130" fill="#8899aa" opacity="0.6"/>
        <circle cx="48" cy="74" r="5" fill="#4a5a6a" opacity="0.9"/>
        <circle cx="72" cy="74" r="5" fill="#4a5a6a" opacity="0.9"/>
        <line x1="45" y1="71" x2="51" y2="77" stroke="#1e2a3a" stroke-width="2.5" stroke-linecap="round"/>
        <line x1="51" y1="71" x2="45" y2="77" stroke="#1e2a3a" stroke-width="2.5" stroke-linecap="round"/>
        <line x1="69" y1="71" x2="75" y2="77" stroke="#1e2a3a" stroke-width="2.5" stroke-linecap="round"/>
        <line x1="75" y1="71" x2="69" y2="77" stroke="#1e2a3a" stroke-width="2.5" stroke-linecap="round"/>
        <path d="M50,94 Q60,88 70,94" fill="none" stroke="#1e2a3a" stroke-width="2" stroke-linecap="round"/>
        <ellipse cx="44" cy="82" rx="2" ry="3" fill="#a8d8e8" opacity="0.7"/>
        <ellipse cx="76" cy="83" rx="2" ry="4" fill="#a8d8e8" opacity="0.7"/>
        <ellipse cx="60" cy="38" rx="22" ry="6" fill="none" stroke="#c9a84c" stroke-width="2" opacity="0.7"
                 style="animation: haloGlow 2s ease-in-out infinite alternate;"/>
        <style>@keyframes haloGlow{0%{opacity:0.4}100%{opacity:0.9}}</style>
        <path d="M28,95 Q15,110 20,120" fill="none" stroke="#8899aa" stroke-width="8" stroke-linecap="round" opacity="0.6"/>
        <path d="M92,95 Q105,110 100,120" fill="none" stroke="#8899aa" stroke-width="8" stroke-linecap="round" opacity="0.6"/>
      </svg>`;
  }

  // label 1 = survived → happy child
  if (isChild) {
    return `
      <svg viewBox="0 0 120 180" width="110" height="165" xmlns="http://www.w3.org/2000/svg"
           style="animation: jumpChild 1.8s ease-in-out infinite;">
        <style>
          @keyframes jumpChild{0%,100%{transform:translateY(0)}45%{transform:translateY(-14px)}55%{transform:translateY(-14px)}}
        </style>
        <rect x="44" y="130" width="14" height="36" rx="7" fill="#1a3a5c"/>
        <rect x="62" y="130" width="14" height="36" rx="7" fill="#1a3a5c"/>
        <ellipse cx="51" cy="166" rx="10" ry="5" fill="#0a1a2e"/>
        <ellipse cx="69" cy="166" rx="10" ry="5" fill="#0a1a2e"/>
        <rect x="36" y="88" width="48" height="46" rx="8" fill="#c9a84c"/>
        <rect x="40" y="92" width="40" height="6" rx="2" fill="#e8d5a3" opacity="0.5"/>
        <path d="M36,96 Q20,80 18,68" fill="none" stroke="#e8c87a" stroke-width="10" stroke-linecap="round"/>
        <path d="M84,96 Q100,80 102,68" fill="none" stroke="#e8c87a" stroke-width="10" stroke-linecap="round"/>
        <circle cx="17" cy="65" r="8" fill="#f5deb3"/>
        <circle cx="103" cy="65" r="8" fill="#f5deb3"/>
        <rect x="51" y="75" width="18" height="16" rx="6" fill="#f5deb3"/>
        <ellipse cx="60" cy="62" rx="28" ry="26" fill="#f5deb3"/>
        <ellipse cx="60" cy="38" rx="28" ry="12" fill="#8b5e3c"/>
        <ellipse cx="38" cy="52" rx="8" ry="14" fill="#8b5e3c"/>
        <ellipse cx="82" cy="52" rx="8" ry="14" fill="#8b5e3c"/>
        <circle cx="33" cy="46" r="6" fill="#8b5e3c"/>
        <circle cx="87" cy="46" r="6" fill="#8b5e3c"/>
        <ellipse cx="50" cy="60" rx="5" ry="6" fill="white"/>
        <ellipse cx="70" cy="60" rx="5" ry="6" fill="white"/>
        <circle cx="51" cy="61" r="3.5" fill="#3a2010"/>
        <circle cx="71" cy="61" r="3.5" fill="#3a2010"/>
        <circle cx="52" cy="59" r="1.2" fill="white"/>
        <circle cx="72" cy="59" r="1.2" fill="white"/>
        <path d="M46,74 Q60,84 74,74" fill="#ff8c69" stroke="none"/>
        <path d="M46,74 Q60,86 74,74" fill="none" stroke="#c0604a" stroke-width="1.5"/>
        <rect x="50" y="74" width="20" height="5" rx="2" fill="white" opacity="0.8"/>
        <ellipse cx="42" cy="68" rx="7" ry="5" fill="#ffb6c1" opacity="0.5"/>
        <ellipse cx="78" cy="68" rx="7" ry="5" fill="#ffb6c1" opacity="0.5"/>
        <text x="10" y="55" font-size="14" fill="#c9a84c" opacity="0.8">★</text>
        <text x="96" y="50" font-size="12" fill="#c9a84c" opacity="0.7">★</text>
      </svg>`;
  }

  // label 1 = survived → happy adult woman
  if (sex === 'female') {
    return `
      <svg viewBox="0 0 120 200" width="120" height="200" xmlns="http://www.w3.org/2000/svg"
           style="animation: happyBounce 2.4s ease-in-out infinite;">
        <style>
          @keyframes happyBounce{0%,100%{transform:translateY(0)}50%{transform:translateY(-8px)}}
        </style>
        <path d="M32,105 L88,105 L100,200 L20,200 Z" fill="#1a3a5c"/>
        <path d="M32,105 L88,105 L95,170 L25,170 Z" fill="#25507a"/>
        <line x1="60" y1="105" x2="60" y2="170" stroke="#c9a84c" stroke-width="1" opacity="0.4"/>
        <ellipse cx="60" cy="135" rx="18" ry="4" fill="#c9a84c" opacity="0.15"/>
        <rect x="36" y="80" width="48" height="28" rx="6" fill="#c9a84c"/>
        <rect x="38" y="82" width="44" height="4" rx="2" fill="#e8d5a3" opacity="0.6"/>
        <path d="M36,88 Q18,96 14,108" fill="none" stroke="#f5deb3" stroke-width="11" stroke-linecap="round"/>
        <path d="M84,88 Q102,96 106,108" fill="none" stroke="#f5deb3" stroke-width="11" stroke-linecap="round"/>
        <circle cx="13" cy="111" r="7" fill="#e8d5a3"/>
        <circle cx="107" cy="111" r="7" fill="#e8d5a3"/>
        <rect x="51" y="68" width="18" height="15" rx="7" fill="#f5deb3"/>
        <path d="M46,76 Q60,82 74,76" fill="none" stroke="#f5f5f0" stroke-width="3" stroke-dasharray="3,2"/>
        <ellipse cx="60" cy="54" rx="27" ry="28" fill="#f5deb3"/>
        <ellipse cx="60" cy="30" rx="27" ry="14" fill="#6b3d1e"/>
        <ellipse cx="38" cy="42" rx="10" ry="18" fill="#6b3d1e"/>
        <ellipse cx="82" cy="42" rx="10" ry="18" fill="#6b3d1e"/>
        <ellipse cx="60" cy="26" rx="30" ry="8" fill="#1a1a2e"/>
        <rect x="44" y="16" width="32" height="12" rx="4" fill="#1a1a2e"/>
        <path d="M60,16 Q72,10 76,14" fill="none" stroke="#c9a84c" stroke-width="2"/>
        <path d="M76,14 Q86,6 82,2 Q90,4 84,12" fill="#c9a84c" opacity="0.7"/>
        <ellipse cx="50" cy="52" rx="5" ry="5.5" fill="white"/>
        <ellipse cx="70" cy="52" rx="5" ry="5.5" fill="white"/>
        <circle cx="51" cy="53" r="3.5" fill="#3a2010"/>
        <circle cx="71" cy="53" r="3.5" fill="#3a2010"/>
        <circle cx="52" cy="51" r="1.2" fill="white"/>
        <circle cx="72" cy="51" r="1.2" fill="white"/>
        <line x1="45" y1="47" x2="44" y2="44" stroke="#3a2010" stroke-width="1.2" stroke-linecap="round"/>
        <line x1="50" y1="46" x2="50" y2="43" stroke="#3a2010" stroke-width="1.2" stroke-linecap="round"/>
        <line x1="55" y1="47" x2="56" y2="44" stroke="#3a2010" stroke-width="1.2" stroke-linecap="round"/>
        <line x1="65" y1="47" x2="64" y2="44" stroke="#3a2010" stroke-width="1.2" stroke-linecap="round"/>
        <line x1="70" y1="46" x2="70" y2="43" stroke="#3a2010" stroke-width="1.2" stroke-linecap="round"/>
        <line x1="75" y1="47" x2="76" y2="44" stroke="#3a2010" stroke-width="1.2" stroke-linecap="round"/>
        <path d="M49,64 Q60,73 71,64" fill="#e8908a" stroke="none"/>
        <path d="M49,64 Q60,74 71,64" fill="none" stroke="#c06060" stroke-width="1.5"/>
        <ellipse cx="42" cy="60" rx="7" ry="5" fill="#ffb6c1" opacity="0.45"/>
        <ellipse cx="78" cy="60" rx="7" ry="5" fill="#ffb6c1" opacity="0.45"/>
        <circle cx="20" cy="80" r="2" fill="#c9a84c" opacity="0.6" style="animation:blink 2s infinite"/>
        <circle cx="100" cy="75" r="1.5" fill="#c9a84c" opacity="0.5" style="animation:blink 3s infinite 0.5s"/>
        <style>@keyframes blink{0%,100%{opacity:0.3}50%{opacity:1}}</style>
      </svg>`;
  }

  // label 1 = survived → happy adult man
  return `
    <svg viewBox="0 0 120 200" width="120" height="200" xmlns="http://www.w3.org/2000/svg"
         style="animation: happyBounce 2.2s ease-in-out infinite;">
      <style>
        @keyframes happyBounce{0%,100%{transform:translateY(0)}50%{transform:translateY(-8px)}}
      </style>
      <rect x="42" y="130" width="20" height="60" rx="6" fill="#1a1a2e"/>
      <rect x="58" y="130" width="20" height="60" rx="6" fill="#1a1a2e"/>
      <ellipse cx="52" cy="190" rx="13" ry="6" fill="#0a0a1a"/>
      <ellipse cx="68" cy="190" rx="13" ry="6" fill="#0a0a1a"/>
      <path d="M32,95 L88,95 L90,135 L70,130 L60,140 L50,130 L30,135 Z" fill="#1a1a2e"/>
      <rect x="40" y="95" width="40" height="36" rx="4" fill="#c9a84c"/>
      <path d="M40,95 L55,110 L60,95 Z" fill="#1a1a2e"/>
      <path d="M80,95 L65,110 L60,95 Z" fill="#1a1a2e"/>
      <path d="M58,95 L62,95 L64,118 L60,122 L56,118 Z" fill="#8a1010"/>
      <path d="M60,115 Q68,118 72,112" fill="none" stroke="#c9a84c" stroke-width="1.5" opacity="0.7"/>
      <circle cx="73" cy="111" r="3" fill="#c9a84c" opacity="0.8"/>
      <path d="M32,100 Q14,108 12,122" fill="none" stroke="#1a1a2e" stroke-width="13" stroke-linecap="round"/>
      <path d="M88,100 Q106,108 108,122" fill="none" stroke="#1a1a2e" stroke-width="13" stroke-linecap="round"/>
      <ellipse cx="11" cy="124" rx="8" ry="6" fill="#f5f0e0"/>
      <ellipse cx="109" cy="124" rx="8" ry="6" fill="#f5f0e0"/>
      <rect x="52" y="70" width="16" height="28" rx="6" fill="#f5deb3"/>
      <path d="M46,78 L60,85 L74,78" fill="none" stroke="#f5f0e0" stroke-width="4" stroke-linecap="round"/>
      <ellipse cx="60" cy="55" rx="26" ry="27" fill="#f5deb3"/>
      <path d="M34,42 Q42,28 70,28 Q82,30 86,42 Q72,32 36,42 Z" fill="#5a3010"/>
      <rect x="38" y="14" width="44" height="20" rx="2" fill="#0a0a1a"/>
      <rect x="30" y="32" width="60" height="6" rx="2" fill="#0a0a1a"/>
      <rect x="50" y="32" width="20" height="3" fill="#c9a84c" opacity="0.5"/>
      <path d="M50,68 Q55,72 60,70 Q65,72 70,68" fill="#5a3010"/>
      <ellipse cx="50" cy="53" rx="5" ry="5" fill="white"/>
      <ellipse cx="70" cy="53" rx="5" ry="5" fill="white"/>
      <circle cx="51" cy="54" r="3.5" fill="#2a1505"/>
      <circle cx="71" cy="54" r="3.5" fill="#2a1505"/>
      <circle cx="52" cy="52" r="1.2" fill="white"/>
      <circle cx="72" cy="52" r="1.2" fill="white"/>
      <path d="M44,47 Q50,44 56,47" fill="none" stroke="#5a3010" stroke-width="2" stroke-linecap="round"/>
      <path d="M64,47 Q70,44 76,47" fill="none" stroke="#5a3010" stroke-width="2" stroke-linecap="round"/>
      <path d="M50,62 Q60,72 70,62" fill="#e8907a" stroke="none"/>
      <path d="M50,62 Q60,73 70,62" fill="none" stroke="#c06050" stroke-width="1.5"/>
      <ellipse cx="42" cy="60" rx="7" ry="5" fill="#ffb096" opacity="0.35"/>
      <ellipse cx="78" cy="60" rx="7" ry="5" fill="#ffb096" opacity="0.35"/>
    </svg>`;
}


/* ══════════════════════════════════════════════════════
   HISTORICAL INSIGHTS
══════════════════════════════════════════════════════ */
const INSIGHTS = {
  survived: [
    '"Women and children first" — Officer Lightoller enforced this rule strictly on the port side of the ship.',
    'First-class passengers were 2.5× more likely to survive than third-class passengers.',
    'Of the 710 survivors, 402 were women, 103 were children, and only 205 were men.',
    'The ship carried only 20 lifeboats — enough for 1,178 people, yet 2,224 were aboard.',
  ],
  perished: [
    'Of the 1,514 who perished, 1,329 were men — the "women and children first" protocol was largely followed.',
    'Third-class passengers faced locked gates in some accounts, preventing access to the boat deck.',
    'The Titanic sank in 2 hours 40 minutes — many passengers below deck had little time to reach the surface.',
    'Water temperature was −2°C. Hypothermia would claim survivors in the water within 15–30 minutes.',
  ]
};

function getInsight(survived) {
  const pool = INSIGHTS[survived ? 'survived' : 'perished'];
  return pool[Math.floor(Math.random() * pool.length)];
}


/* ══════════════════════════════════════════════════════
   MAIN PREDICT FUNCTION
══════════════════════════════════════════════════════ */
function predict() {
  const validationMsg = document.getElementById('validationMsg');
  validationMsg.textContent = '';

  const pclass   = parseInt(document.getElementById('pclass').value);
  const sex      = document.getElementById('sex').value;
  const ageRaw   = document.getElementById('age').value;
  const fareRaw  = document.getElementById('fare').value;
  const sibsp    = parseInt(document.getElementById('sibsp').value) || 0;
  const parch    = parseInt(document.getElementById('parch').value) || 0;
  const embarked = document.getElementById('embarked').value;
  const cabin    = document.getElementById('cabin').value;
  const pname    = document.getElementById('pname').value.trim();

  // Validation
  if (!pclass) { validationMsg.textContent = 'Please select a passenger class.'; return; }
  if (!sex)    { validationMsg.textContent = 'Please select a gender.'; return; }
  if (!ageRaw || isNaN(parseFloat(ageRaw)) || parseFloat(ageRaw) < 0) {
    validationMsg.textContent = 'Please enter a valid age.'; return;
  }
  if (!fareRaw || isNaN(parseFloat(fareRaw)) || parseFloat(fareRaw) < 0) {
    validationMsg.textContent = 'Please enter a valid fare amount.'; return;
  }

  const age     = parseFloat(ageRaw);
  const fare    = parseFloat(fareRaw);
  const isChild = age < 12;

  const passenger = { pclass, sex, age, sibsp, parch, fare, embarked, cabin };
  const result    = predictSurvival(passenger);

  /*
   * result.survived = true  → dataset label 1 → SURVIVED
   * result.survived = false → dataset label 0 → DID NOT SURVIVE
   */

  // Show result section
  const resultSection = document.getElementById('resultSection');
  resultSection.style.display = 'block';
  resultSection.style.animation = 'none';
  void resultSection.offsetHeight;
  resultSection.style.animation = 'fadeSlideUp 0.7s ease both';
  setTimeout(() => {
    resultSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
  }, 100);

  // ── Character ──────────────────────────────────────
  const characterDisplay = document.getElementById('characterDisplay');
  characterDisplay.style.animation = 'none';
  void characterDisplay.offsetHeight;
  characterDisplay.style.animation = 'characterEntrance 0.9s cubic-bezier(0.34, 1.56, 0.64, 1) both';
  // survived=true → happy, survived=false → ghost
  characterDisplay.innerHTML = getCharacterSVG(result.survived, sex, age);

  const displayName = pname || (isChild ? 'Young Passenger' : sex === 'female' ? 'Female Passenger' : 'Male Passenger');
  document.getElementById('characterName').textContent = displayName;

  // ── Verdict card ───────────────────────────────────
  const verdictCard = document.getElementById('verdictCard');
  verdictCard.className = 'verdict-card ' + (result.survived ? 'survived' : 'perished');

  // survived=true  (label 1) → show SURVIVED  ✅
  // survived=false (label 0) → show DID NOT SURVIVE ❌
  document.getElementById('verdictIcon').textContent  = result.survived ? '🌟' : '🌊';

  const verdictLabel = document.getElementById('verdictLabel');
  verdictLabel.className   = 'verdict-label ' + (result.survived ? 'survived-label' : 'perished-label');
  verdictLabel.textContent = result.survived
    ? 'Prediction: Survived  (Dataset label = 1)'
    : 'Prediction: Did Not Survive  (Dataset label = 0)';

  document.getElementById('verdictHeadline').textContent = result.survived
    ? `${displayName} would have survived. ✅`
    : `${displayName} would not have survived. ❌`;

  // ── Probability meter ──────────────────────────────
  document.getElementById('probPct').textContent = result.probability + '%';
  const fill = document.getElementById('probMeterFill');
  fill.className = 'prob-meter-fill ' + (result.survived ? 'survived' : 'perished');
  fill.style.width = '0%';
  setTimeout(() => { fill.style.width = result.probability + '%'; }, 200);

  // ── Factors list ───────────────────────────────────
  const factorsList = document.getElementById('factorsList');
  factorsList.innerHTML = result.factors.slice(0, 4).map(f => `
    <li class="factor-item">
      <span class="factor-dot ${f.type}"></span>
      <span>${f.text}</span>
    </li>
  `).join('');

  // ── Historical insight ─────────────────────────────
  document.getElementById('insightStrip').textContent = '✦  ' + getInsight(result.survived);
}


/* ══════════════════════════════════════════════════════
   RESET FORM
══════════════════════════════════════════════════════ */
function resetForm() {
  ['pclass','sex','age','fare','sibsp','parch','embarked','cabin','pname'].forEach(id => {
    document.getElementById(id).value = '';
  });
  document.getElementById('validationMsg').textContent = '';
  document.getElementById('resultSection').style.display = 'none';
  window.scrollTo({ top: 0, behavior: 'smooth' });
}