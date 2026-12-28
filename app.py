import math
import pickle
from pathlib import Path

import pandas as pd
from flask import Flask, jsonify, request

app = Flask(__name__)

# The whole web page: HTML, CSS and JavaScript
PAGE = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Vice Credit: loan check</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Anton&display=swap">
<style>
:root{--k:#08080a;--g:#d8b46a;--line:color-mix(in srgb,var(--g) 35%,var(--k));--soft:color-mix(in srgb,var(--g) 9%,var(--k));--p:0;--mx:0;--my:0}
*{box-sizing:border-box;margin:0}
html{scroll-behavior:smooth}
body{background:var(--k);color:var(--g);font:16px/1.5 system-ui,sans-serif;overflow-x:clip}
h1,h2,legend,.btn{font-family:Anton,Impact,sans-serif;font-weight:400;text-transform:uppercase}
.stage{height:260vh}
.pin{position:sticky;top:0;height:100vh;min-height:560px;overflow:hidden;perspective:1400px}
.inside{position:absolute;inset:0;display:grid;place-content:center;justify-items:center;text-align:center;gap:20px;padding:20px;background:repeating-radial-gradient(circle,var(--k) 0 38px,var(--soft) 39px 40px)}
.inside h2{font-size:clamp(3rem,10vw,8rem);line-height:1.1;scale:calc(.6 + var(--p)*.4)}
.door{position:absolute;inset:0;display:grid;place-items:center;background:var(--k);transform-origin:0 50%;transform:rotateY(calc(clamp(0,(var(--p) - .45)*2.2,1)*-100deg));backface-visibility:hidden}
.door svg{width:min(88vw,70vh);margin-top:6vh;fill:var(--k);stroke:var(--g);stroke-width:3;translate:calc(var(--mx)*24px) calc(var(--my)*24px);animation:slam 1.2s cubic-bezier(.2,1,.3,1) both}
.plate{fill:var(--soft)}
.dial,.wheel{transform-origin:300px 300px}
.dial{rotate:calc(var(--p)*-300deg)}
.wheel{rotate:calc(var(--p)*900deg);stroke-width:14;stroke-linecap:round}
.pin h1,.hint{position:absolute;left:0;right:0;text-align:center;opacity:calc(1 - var(--p)*4)}
.pin h1{top:4vh;font-size:clamp(2.8rem,7vw,5rem);letter-spacing:.06em;text-shadow:0 0 30px var(--k),0 0 10px var(--k)}
.hint{bottom:3vh;background:var(--k);width:max-content;margin:auto;padding:4px 14px}
.btn{display:inline-block;background:linear-gradient(110deg,var(--g) 40%,color-mix(in srgb,var(--g),white 55%) 50%,var(--g) 60%) 100% 0/300% 100%;color:var(--k);border:0;padding:14px 44px;font-size:1.3rem;text-decoration:none;cursor:pointer;clip-path:polygon(14px 0,100% 0,calc(100% - 14px) 100%,0 100%);transition:background-position .6s,scale .2s}
.btn:hover{background-position:0 0;scale:1.05}
:focus-visible{outline:2px solid var(--g);outline-offset:3px}
.btn:focus-visible{outline:0;background:var(--g);text-decoration:underline}
.tilt{perspective:900px;margin:0 auto 60px;max-width:440px}
.card{position:relative;aspect-ratio:1.6;border-radius:18px;padding:26px;color:var(--k);display:flex;flex-direction:column;justify-content:space-between;background:linear-gradient(115deg,var(--g) 35%,color-mix(in srgb,var(--g),white 60%) 50%,var(--g) 65%);background-size:250% 100%;background-position:calc(50% + var(--mx)*160%) 0;transform:rotateY(calc(var(--mx)*28deg)) rotateX(calc(var(--my)*-22deg));box-shadow:0 30px 60px -20px var(--line);transition:transform .2s}
.card b{font:1.5rem Anton,Impact,sans-serif;text-transform:uppercase}
.card output{font:clamp(3rem,11vw,4.6rem) Anton,Impact,sans-serif}
.card em{position:absolute;right:18px;top:22px;font:2rem Anton,Impact,sans-serif;text-transform:uppercase;border:4px double var(--k);padding:2px 14px;rotate:-12deg}
.card em:empty{display:none}
.card em.hit{animation:slam .5s .5s cubic-bezier(.3,1.8,.4,1) both}
main{max-width:1050px;margin:auto;padding:110px 20px 70px}
form{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:20px}
fieldset{border:1px solid var(--line);background:var(--soft);padding:12px 22px 24px;min-width:0;transition:opacity .8s,translate .9s cubic-bezier(.2,.8,.2,1),border-color .3s}
fieldset:focus-within{border-color:var(--g)}
.wait{opacity:0;translate:var(--from,0 80px)}
fieldset:first-of-type{--from:-120px 0}
fieldset:nth-of-type(3){--from:120px 0}
legend{font-size:1.9rem;padding:0 8px}
label{display:block;margin-top:16px;font-size:.9rem}
input,select{width:100%;padding:8px 2px;border:0;border-bottom:1px solid var(--line);border-radius:0;background:var(--soft);color:var(--g);font:600 1.1rem system-ui;color-scheme:dark}
option{background:var(--k)}
form .btn{grid-column:1/-1;margin-top:18px}
#result{margin-top:60px;text-align:center}
#verdict{font-size:clamp(3rem,11vw,8rem);animation:slam .7s .45s cubic-bezier(.2,1.5,.3,1) both}
#result.no #verdict{color:transparent;-webkit-text-stroke:2px var(--g)}
.meter{height:10px;border:1px solid var(--g);margin:12px 0}
.meter i{display:block;height:100%;width:0;background:var(--g);transition:width 1.6s .6s cubic-bezier(.2,.8,.2,1)}
footer{text-align:center;padding:30px}
.wipe{background:var(--g);translate:-130% 0;transform:skewX(-14deg)}
.wipe.go{animation:sweep .9s cubic-bezier(.7,0,.3,1)}
@keyframes sweep{from{translate:-130% 0}to{translate:130% 0}}
@keyframes spin{to{rotate:360deg}}
@keyframes slam{from{opacity:0;scale:2.4;filter:blur(14px)}}
@media(prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}</style>
</head>
<body>
<div class="wipe"></div>
<header class="stage"><div class="pin">
  <div class="inside"><h2>The vault is open.</h2><p>Let’s see if your loan makes it out.</p><a href="#apply" class="btn">Check my loan</a></div>
  <div class="door"><svg viewBox="0 0 600 600" aria-hidden="true">
    <circle class="plate" cx="300" cy="300" r="292"/><g class="dial"><line x1="300" y1="22" x2="300" y2="46" transform="rotate(0 300 300)"/><line x1="300" y1="22" x2="300" y2="34" transform="rotate(6 300 300)"/><line x1="300" y1="22" x2="300" y2="34" transform="rotate(12 300 300)"/><line x1="300" y1="22" x2="300" y2="34" transform="rotate(18 300 300)"/><line x1="300" y1="22" x2="300" y2="34" transform="rotate(24 300 300)"/><line x1="300" y1="22" x2="300" y2="46" transform="rotate(30 300 300)"/><line x1="300" y1="22" x2="300" y2="34" transform="rotate(36 300 300)"/><line x1="300" y1="22" x2="300" y2="34" transform="rotate(42 300 300)"/><line x1="300" y1="22" x2="300" y2="34" transform="rotate(48 300 300)"/><line x1="300" y1="22" x2="300" y2="34" transform="rotate(54 300 300)"/><line x1="300" y1="22" x2="300" y2="46" transform="rotate(60 300 300)"/><line x1="300" y1="22" x2="300" y2="34" transform="rotate(66 300 300)"/><line x1="300" y1="22" x2="300" y2="34" transform="rotate(72 300 300)"/><line x1="300" y1="22" x2="300" y2="34" transform="rotate(78 300 300)"/><line x1="300" y1="22" x2="300" y2="34" transform="rotate(84 300 300)"/><line x1="300" y1="22" x2="300" y2="46" transform="rotate(90 300 300)"/><line x1="300" y1="22" x2="300" y2="34" transform="rotate(96 300 300)"/><line x1="300" y1="22" x2="300" y2="34" transform="rotate(102 300 300)"/><line x1="300" y1="22" x2="300" y2="34" transform="rotate(108 300 300)"/><line x1="300" y1="22" x2="300" y2="34" transform="rotate(114 300 300)"/><line x1="300" y1="22" x2="300" y2="46" transform="rotate(120 300 300)"/><line x1="300" y1="22" x2="300" y2="34" transform="rotate(126 300 300)"/><line x1="300" y1="22" x2="300" y2="34" transform="rotate(132 300 300)"/><line x1="300" y1="22" x2="300" y2="34" transform="rotate(138 300 300)"/><line x1="300" y1="22" x2="300" y2="34" transform="rotate(144 300 300)"/><line x1="300" y1="22" x2="300" y2="46" transform="rotate(150 300 300)"/><line x1="300" y1="22" x2="300" y2="34" transform="rotate(156 300 300)"/><line x1="300" y1="22" x2="300" y2="34" transform="rotate(162 300 300)"/><line x1="300" y1="22" x2="300" y2="34" transform="rotate(168 300 300)"/><line x1="300" y1="22" x2="300" y2="34" transform="rotate(174 300 300)"/><line x1="300" y1="22" x2="300" y2="46" transform="rotate(180 300 300)"/><line x1="300" y1="22" x2="300" y2="34" transform="rotate(186 300 300)"/><line x1="300" y1="22" x2="300" y2="34" transform="rotate(192 300 300)"/><line x1="300" y1="22" x2="300" y2="34" transform="rotate(198 300 300)"/><line x1="300" y1="22" x2="300" y2="34" transform="rotate(204 300 300)"/><line x1="300" y1="22" x2="300" y2="46" transform="rotate(210 300 300)"/><line x1="300" y1="22" x2="300" y2="34" transform="rotate(216 300 300)"/><line x1="300" y1="22" x2="300" y2="34" transform="rotate(222 300 300)"/><line x1="300" y1="22" x2="300" y2="34" transform="rotate(228 300 300)"/><line x1="300" y1="22" x2="300" y2="34" transform="rotate(234 300 300)"/><line x1="300" y1="22" x2="300" y2="46" transform="rotate(240 300 300)"/><line x1="300" y1="22" x2="300" y2="34" transform="rotate(246 300 300)"/><line x1="300" y1="22" x2="300" y2="34" transform="rotate(252 300 300)"/><line x1="300" y1="22" x2="300" y2="34" transform="rotate(258 300 300)"/><line x1="300" y1="22" x2="300" y2="34" transform="rotate(264 300 300)"/><line x1="300" y1="22" x2="300" y2="46" transform="rotate(270 300 300)"/><line x1="300" y1="22" x2="300" y2="34" transform="rotate(276 300 300)"/><line x1="300" y1="22" x2="300" y2="34" transform="rotate(282 300 300)"/><line x1="300" y1="22" x2="300" y2="34" transform="rotate(288 300 300)"/><line x1="300" y1="22" x2="300" y2="34" transform="rotate(294 300 300)"/><line x1="300" y1="22" x2="300" y2="46" transform="rotate(300 300 300)"/><line x1="300" y1="22" x2="300" y2="34" transform="rotate(306 300 300)"/><line x1="300" y1="22" x2="300" y2="34" transform="rotate(312 300 300)"/><line x1="300" y1="22" x2="300" y2="34" transform="rotate(318 300 300)"/><line x1="300" y1="22" x2="300" y2="34" transform="rotate(324 300 300)"/><line x1="300" y1="22" x2="300" y2="46" transform="rotate(330 300 300)"/><line x1="300" y1="22" x2="300" y2="34" transform="rotate(336 300 300)"/><line x1="300" y1="22" x2="300" y2="34" transform="rotate(342 300 300)"/><line x1="300" y1="22" x2="300" y2="34" transform="rotate(348 300 300)"/><line x1="300" y1="22" x2="300" y2="34" transform="rotate(354 300 300)"/></g><circle cx="300" cy="300" r="238"/><circle cx="300" cy="86" r="11" transform="rotate(0 300 300)"/><circle cx="300" cy="86" r="11" transform="rotate(30 300 300)"/><circle cx="300" cy="86" r="11" transform="rotate(60 300 300)"/><circle cx="300" cy="86" r="11" transform="rotate(90 300 300)"/><circle cx="300" cy="86" r="11" transform="rotate(120 300 300)"/><circle cx="300" cy="86" r="11" transform="rotate(150 300 300)"/><circle cx="300" cy="86" r="11" transform="rotate(180 300 300)"/><circle cx="300" cy="86" r="11" transform="rotate(210 300 300)"/><circle cx="300" cy="86" r="11" transform="rotate(240 300 300)"/><circle cx="300" cy="86" r="11" transform="rotate(270 300 300)"/><circle cx="300" cy="86" r="11" transform="rotate(300 300 300)"/><circle cx="300" cy="86" r="11" transform="rotate(330 300 300)"/><circle cx="300" cy="300" r="190"/>
    <g class="wheel"><g transform="rotate(0 300 300)"><path d="M300 300V160"/><circle cx="300" cy="150" r="17"/></g><g transform="rotate(60 300 300)"><path d="M300 300V160"/><circle cx="300" cy="150" r="17"/></g><g transform="rotate(120 300 300)"><path d="M300 300V160"/><circle cx="300" cy="150" r="17"/></g><g transform="rotate(180 300 300)"><path d="M300 300V160"/><circle cx="300" cy="150" r="17"/></g><g transform="rotate(240 300 300)"><path d="M300 300V160"/><circle cx="300" cy="150" r="17"/></g><g transform="rotate(300 300 300)"><path d="M300 300V160"/><circle cx="300" cy="150" r="17"/></g><circle class="plate" cx="300" cy="300" r="62"/><circle cx="300" cy="300" r="22"/></g></svg></div>
  <h1>Vice Credit</h1><p class="hint">Scroll to crack the vault</p>
</div></header>

<main id="apply">
  <div class="tilt"><div class="card">
  <b>Vice Credit</b><output id="cAmt">10,000</output><span id="cInfo">Personal loan at 11%</span><em id="stamp"></em>
</div></div>
  <form id="f">
    <fieldset><legend>You</legend>
      <label>Age<input name="person_age" type="number" value="28" required></label>
      <label>Yearly income<input name="person_income" type="number" value="60000" required></label>
      <label>Years employed<input name="person_emp_exp" type="number" value="5" required></label>
      <label>Home<select name="person_home_ownership"><option value="RENT">Rent</option><option value="MORTGAGE">Mortgage</option><option value="OWN">Own</option><option value="OTHER">Other</option></select></label>
    </fieldset>
    <fieldset><legend>The loan</legend>
      <label>Amount<input name="loan_amnt" type="number" value="10000" required></label>
      <label>Purpose<select name="loan_intent"><option value="PERSONAL">Personal</option><option value="EDUCATION">Education</option><option value="MEDICAL">Medical</option><option value="VENTURE">Business venture</option><option value="HOMEIMPROVEMENT">Home improvement</option><option value="DEBTCONSOLIDATION">Debt consolidation</option></select></label>
      <label>Interest rate (%)<input name="loan_int_rate" type="number" step="0.01" value="11" required></label>
    </fieldset>
    <fieldset><legend>Your record</legend>
      <label>Credit score<input name="credit_score" type="number" value="650" required></label>
      <label>Credit history (years)<input name="cb_person_cred_hist_length" type="number" value="5" required></label>
      <label>Defaulted before?<select name="previous_loan_defaults_on_file"><option>No</option><option>Yes</option></select></label>
    </fieldset>
    <button class="btn">Check my loan</button>
  </form>
  <section id="result" aria-live="polite" hidden>
    <h2 id="verdict"></h2>
    <div class="meter"><i id="bar"></i></div>
    <p id="detail"></p>
  </section>
</main>
<footer>A model estimate for learning purposes, not a lending decision.</footer>
<script>
const $ = id => document.getElementById(id);

if (!matchMedia('(prefers-reduced-motion: reduce)').matches) {
  const root = document.documentElement.style;
  const stage = document.querySelector('.stage');
  let p = 0, target = 0;
  (function frame() {
    target = Math.min(1, Math.max(0, scrollY / (stage.offsetHeight - innerHeight)));
    p += (target - p) * 0.09;   // smooth, cinematic easing
    root.setProperty('--p', p.toFixed(4));
    requestAnimationFrame(frame);
  })();
  addEventListener('pointermove', e => {
    root.setProperty('--mx', e.clientX / innerWidth - 0.5);
    root.setProperty('--my', e.clientY / innerHeight - 0.5);
  });
  const seen = new IntersectionObserver(list => list.forEach(x => {
    if (x.isIntersecting) { x.target.classList.remove('wait'); seen.unobserve(x.target); }
  }), {threshold: 0.2});
  document.querySelectorAll('fieldset').forEach(el => { el.classList.add('wait'); seen.observe(el); });
}

$('f').addEventListener('submit', async e => {
  e.preventDefault();
  const box = $('result');
  box.hidden = true;
  let ok = false, r;
  try {
    const res = await fetch('/predict', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify(Object.fromEntries(new FormData(e.target)))
    });
    r = await res.json();
    ok = res.ok;
  } catch {
    r = {error: 'Could not reach the server. Try again in a minute.'};
  }
  const wipe = document.querySelector('.wipe');
  wipe.classList.remove('go'); void wipe.offsetWidth; wipe.classList.add('go');
  box.hidden = false;
  box.className = ok && r.approved ? '' : 'no';
  $('verdict').textContent = !ok ? 'Check your details' : r.approved ? 'Approved' : 'Declined';
  $('detail').textContent = ok
    ? `Model approval score: ${r.probability}%. The loan is ${r.percent_income}% of your yearly income.`
    : r.error;
  $('bar').style.width = '0';
  setTimeout(() => $('bar').style.width = ok ? r.probability + '%' : '0', 50);
  const stamp = $('stamp');
  stamp.textContent = ok ? $('verdict').textContent : '';
  stamp.classList.remove('hit'); void stamp.offsetWidth; stamp.classList.add('hit');
  box.scrollIntoView({block: 'center'});
});

function syncCard() {
  const f = $('f');
  $('cAmt').textContent = Number(f.loan_amnt.value).toLocaleString('en-US');
  $('cInfo').textContent = `${f.loan_intent.selectedOptions[0].text} loan at ${f.loan_int_rate.value || 0}%`;
  $('stamp').textContent = '';   // an edited form needs a new check
}
$('f').addEventListener('input', () => { syncCard(); $('result').hidden = true; });
</script>
</body>
</html>
"""

with open(Path(__file__).with_name("Loan-Prediction.pkl"), "rb") as f:
    model = pickle.load(f)

# Alphabetical label encoding (inferred from the model's statistics)
CHOICES = {
    "person_home_ownership": {"MORTGAGE": 0, "OTHER": 1, "OWN": 2, "RENT": 3},
    "loan_intent": {"DEBTCONSOLIDATION": 0, "EDUCATION": 1, "HOMEIMPROVEMENT": 2,
                    "MEDICAL": 3, "PERSONAL": 4, "VENTURE": 5},
    "previous_loan_defaults_on_file": {"No": 0, "Yes": 1},
}
LIMITS = {
    "person_age": (18, 100), "person_income": (1, 10_000_000),
    "person_emp_exp": (0, 80), "loan_amnt": (500, 100_000),
    "loan_int_rate": (1, 40), "cb_person_cred_hist_length": (0, 80),
    "credit_score": (300, 850),
}


@app.get("/")
def home():
    return PAGE


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/predict")
def predict():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify(error="Send the form data as JSON."), 400
    row = {}
    for name, (low, high) in LIMITS.items():
        label = name.replace("person_", "").replace("cb_", "").replace("_", " ")
        try:
            value = float(data.get(name))
        except (TypeError, ValueError):
            return jsonify(error=f"Enter a number for {label}."), 400
        if not math.isfinite(value) or not low <= value <= high:
            return jsonify(error=f"{label.capitalize()} must be between {low} and {high}."), 400
        row[name] = value
    for name, mapping in CHOICES.items():
        key = str(data.get(name))
        if key not in mapping:
            return jsonify(error=f"Choose a valid option for {name.replace('_', ' ')}."), 400
        row[name] = mapping[key]
    row["loan_percent_income"] = round(row["loan_amnt"] / row["person_income"], 2)

    frame = pd.DataFrame([row])[list(model.feature_names_in_)]
    chance = float(model.predict_proba(frame)[0][list(model.classes_).index(1)])
    return jsonify(approved=bool(model.predict(frame)[0] == 1),
                   probability=round(chance * 100, 1),
                   percent_income=round(row["loan_percent_income"] * 100))


if __name__ == "__main__":
    app.run()