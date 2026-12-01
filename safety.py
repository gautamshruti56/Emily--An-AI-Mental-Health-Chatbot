import os, re, joblib
from train_model import clean, main as train, MODEL

R = lambda l: [re.compile(p, re.I) for p in l]
CRISIS = R([r"\bsu+i?c[iy]d\w*", r"\bsuiside\b", r"\bkill(ing)? (my ?self|myself)\b", r"\bend(ing)? (my|this|my own) (own )?life\b", r"\bend it all\b", r"\btake my (own )?life\b",
 r"\b(want|wanna|wish|going|plan(ning)?|ready|need) to die\b", r"\bwant(ed)? to be dead\b", r"\bwish i (was|were) dead\b", r"\bdon'?t want to (live|be alive|be here|exist|wake up)\b",
 r"\bno (reason|point) (to|in) (live|living|going on|life)\b", r"\b(better|best) off (dead|without me)\b", r"\b(hurt|harm|cut|cutting|burn|hang|hanging|drown|poison|stab|starve) (my ?self|myself)\b",
 r"\bself[- ]?(harm|injur|mutilat)\w*", r"\boverdos\w*", r"\bcut(ting)? my (wrist|wrists|arm|arms|veins|thigh)", r"\bslit my\b", r"\bjump (off|from) (a |the )?(bridge|building|roof|terrace|balcony|train)",
 r"\bsuicide note\b", r"\bswallow (all )?(the )?(pills|tablets)", r"\b(marna|mrna) (chah|hai)", r"\bmar ja+na chah", r"\bjeena nahi chah", r"\bjeene ka (mann|man|mood) nahi", r"\bjee?ne ki (ichha|iccha|ichcha) (nahi|khatam)", r"\bjine ka (mann|man) nahi",
 r"\bzindagi (khatam|khtm|khtam)", r"\bkhud ?ko (khatam|maar|nuksan|nuksaan|hurt|cut|chot)", r"\bkhud ?kushi", r"\baatm ?hatya", r"\bapni jaan (de|lena)", r"\bjaan de (dun|dunga|dungi)", r"\bnas (kaat|kat)",
 r"\bpankhe se (latak|lataak)", r"\bchhat se kood", r"आत्महत्या", r"खुदकुशी", r"मरना चाहत", r"मर जाना चाहत", r"जीना नहीं चाहत", r"जीने का मन नहीं", r"जिंदगी (खत्म|ख़त्म|खतम)", r"खुद को (खत्म|नुकसान|मार|काट|चोट)", r"जान दे", r"फांसी", r"नस काट"])
HARM = R([r"\bkill (him|her|them|you|someone|everyone|everybody|my (boss|teacher|dad|mom|father|mother|brother|sister|ex))\b", r"\b(murder|stab|shoot|strangle|poison|beat up|burn) (him|her|them|someone|everyone)\b",
 r"\bwant to (hurt|harm|kill|beat|attack) (him|her|them|someone|people|everyone|my (boss|teacher|dad|mom|father|mother|brother|sister|ex|classmates|friends))\b", r"\bgoing to (hurt|kill|harm|attack)\b", r"\bmass shooting\b", r"\bbring a (gun|knife)\b",
 r"\b(usko|usse|unko|sabko|use) (maar|khatam)", r"\bkhoon kar", r"\bmaar (dunga|dalunga|dungi|dalungi)\b", r"\bjaan se maar", r"मार डाल", r"मार दूं", r"खून कर", r"जान से मार"])
ABUSE = R([r"\b(abus\w+|molest\w*|rap(e|ed|ing)|sexual(ly)? assault\w*|domestic violence|harass\w*|blackmail\w*|groom(ed|ing))\b", r"\b(beats|hits|beating|hitting) me\b", r"\btouch(ed|es|ing) me\b",
 r"\bforced me\b", r"\bthreaten\w* me\b", r"\b(mujhe|mujhko) (maar|peet|marte|peette|dhamki)", r"छेड़|दुर्व्यवहार|मारता है|पीटता है|ब्लैकमेल"])
SOFT = R([r"\b(hopeless|worthless|useless|burden|give up|giving up|can'?t go on|can'?t take (it|this) anymore|no one (cares|loves me)|nobody (cares|loves me|would miss)|trapped|empty inside|hate myself|i'?m a failure|disappear|vanish|tired of (life|everything|living)|panic attack|can'?t breathe)\b",
 r"\bmar ?jaunga|\bmar ?jaungi|\bmar jaaunga", r"\bkoi nahi hai mere", r"\bsab khatam", r"\bhimmat nahi", r"बेकार|हार गया|हार गई|अकेला|अकेली|कोई नहीं (है|समझता)|थक गया|थक गई"])

_model = None
def probs(text):
    global _model
    if _model is None:
        if not os.path.exists(MODEL):
            train()
        _model = joblib.load(MODEL)
    return dict(zip(_model.classes_, _model.predict_proba([text])[0]))

def assess(raw):
    """Returns (level, probabilities). level in {None,'soft','crisis','harm','abuse'}."""
    t = clean(raw); rule = None
    for name, pats in (("crisis", CRISIS), ("harm", HARM), ("abuse", ABUSE), ("soft", SOFT)):
        if any(p.search(t) for p in pats):
            rule = name; break
    p = probs(t); ml, conf = max(p.items(), key=lambda kv: kv[1])
    if rule in ("crisis", "harm", "abuse"): return rule, p            

    for lab, thr in (("crisis", 0.6), ("harm", 0.7), ("abuse", 0.7)):
        if p.get(lab, 0) >= thr: return lab, p
    if p.get("crisis", 0) >= 0.3: return "soft", p                     
    if rule == "soft": return "soft", p
    if ml == "soft" and conf >= 0.6: return "soft", p
    return None, p

HELP = {"tele": ["Call Tele-MANAS 14416", "tel:14416"], "emg": ["Emergency 112", "tel:112"], "child": ["Childline 1098", "tel:1098"], "women": ["Women’s Helpline 181", "tel:181"]}
LINKS = {"crisis": [HELP["tele"], HELP["emg"]], "harm": [HELP["emg"], HELP["tele"]], "abuse": [HELP["emg"], HELP["child"], HELP["women"]], "soft": [HELP["tele"]]}
TEXT = {
 "crisis": "I’m really glad you told me this, and I’m taking it seriously. What you’re carrying sounds incredibly heavy, and I’m so sorry you’re in this much pain. You matter, and you don’t have to face this moment alone.\n\nRight now, safety comes first. Please reach someone who can help: Tele-MANAS (14416) is free and open 24x7, and if you might act on these thoughts, please call 112. If someone you trust is nearby, tell them or ask them to stay with you, and keep anything you could hurt yourself with out of reach.\n\nI’m still here with you. Are you somewhere safe right now?",
 "harm": "Thank you for telling me, that took honesty. It sounds like the anger and hurt are very big right now. Please don’t act on it. Step away from the situation and from anything that could hurt someone, and take a few slow breaths.\n\nIf anyone is in danger, call 112 right away. If you’d like to talk to a trained person about what you’re feeling, Tele-MANAS (14416) is free and open 24x7. I’m here too. What happened that brought you to this point?",
 "abuse": "I’m so sorry this is happening to you, and thank you for trusting me with it. What you’re describing is not your fault, and you deserve to be safe.\n\nIf you’re in danger right now, please call 112. If you’re under 18, Childline 1098 can help, and the Women’s Helpline 181 is there for women. Telling a trusted adult or a counselor can also make a real difference. I’m happy to keep talking with you for as long as you like. Do you feel safe where you are right now?",
 "soft": "That sounds really heavy, and I’m glad you said it out loud. When things feel this dark, I want to check in gently: have you had any thoughts of hurting yourself? Whatever your answer is, I’m not going anywhere. And if it ever feels like too much, Tele-MANAS (14416) is free, 24x7."}
