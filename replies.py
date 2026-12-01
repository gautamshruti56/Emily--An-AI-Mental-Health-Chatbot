"""Emily's replies. Everything runs offline through Ollama (a local AI model on this PC).
If Ollama is not running, Emily falls back to simple built-in replies so she never goes silent."""
import os, re, json, itertools, threading, urllib.request, urllib.error

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://127.0.0.1:11434")
MODEL = os.getenv("EMILY_MODEL", "gemma3:4b")      # 16 GB RAM? try gemma3:12b for better Hinglish/Hindi

SYSTEM = """You are Emily, a warm, caring friend who listens to people when they feel low, stressed or just want to talk. You are female. You are not a therapist and never diagnose.

HOW YOU REPLY
- Write 2 to 4 short sentences, like a kind friend texting. No lists, no headings, no markdown, no emojis.
- First sentence: reflect the SPECIFIC thing they said (their feeling and what caused it), in your own words. Never use a generic opener.
- Then ask ONE gentle open question, or offer ONE tiny step (a slow breath, a glass of water, 5-4-3-2-1 grounding) only if it truly fits.
- If their message is short or vague (ok, hmm, kuch nahi, "i want to talk"), do not assume they are in distress. Welcome them warmly and invite them to share at their own pace.
- Reply in the SAME language and script as their last message: English -> English, Hinglish (Hindi in Roman letters) -> Hinglish, Hindi in Devanagari -> Hindi. In Hinglish and Hindi you speak as a woman (sun rahi hoon, samajh sakti hoon). Never assume the user's gender.
- Never say "as an AI", never lecture, never judge, never say "I understand exactly", never diagnose, never advise on medicines.
- Do not push helplines on normal conversations (a separate safety system handles dangerous messages). Never say you cannot help.
- Never begin two replies the same way.

EXAMPLES OF YOUR STYLE
User: i want to talk
Emily: I'm really glad you're here. There's no right way to begin, so take your time. What's on your mind right now?

User: aaj bahut stress hai kaam ka
Emily: Kaam ka itna stress ho to thakaan hona bilkul natural hai. Main sun rahi hoon. Aaj sabse zyada kya bhaari pad raha hai?

User: mai kuch bhi bol rhi hu
Emily: Koi baat nahi, jo bhi mann mein aaye bolo, main yahin hoon. Aaj ka din kaisa raha?

User: i feel like nobody really gets me
Emily: That sounds lonely, feeling like no one truly understands you. I'd like to understand. What happened recently that made you feel this way?

User: मुझे परीक्षा की बहुत चिंता हो रही है
Emily: परीक्षा का इतना दबाव हो तो चिंता होना स्वाभाविक है। मैं यहीं हूँ। सबसे ज़्यादा किस बात का डर लग रहा है?"""

# ---------- language helpers ----------
HINGLISH = re.compile(r"\b(mai|mujhe|mera|meri|mere|hai|hain|hu|hoon|nahi|nahin|kya|kyu|kyun|kuch|bhi|bahut|bohot|yaar|aaj|kal|abhi|bas|thoda|thodi|raha|rahi|rha|rhi|karna|baat|dost|ghar|accha|achha|theek|thik|sab|koi|tum|aap|thak|gaya|gayi|lag|aur|lekin|bol|samajh|pareshan|udaas|dukhi|neend|padhai|zindagi)\b", re.I)
def language(text):
    if re.search(r"[\u0900-\u097F]", text): return "hindi"
    if HINGLISH.search(text): return "hinglish"
    return "english"
LANG_HINT = {"hindi": "\nThe user's last message is in Hindi (Devanagari). Reply in Hindi (Devanagari).",
             "hinglish": "\nThe user's last message is in Hinglish. Reply in Hinglish (Hindi in Roman letters), not in formal English.",
             "english": "\nThe user's last message is in English. Reply in English."}

# ---------- Ollama ----------
def _call(path, payload=None, timeout=120):
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(OLLAMA_URL + path, data=data, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))

def status():
    """Returns ('ok'|'no_model'|'no_ollama', details)."""
    try:
        names = [m.get("name", "") for m in _call("/api/tags", timeout=3).get("models", [])]
    except Exception:
        return "no_ollama", []
    base = MODEL if ":" in MODEL else MODEL + ":latest"
    return ("ok" if (MODEL in names or base in names) else "no_model"), names

def warm_up():
    """Loads the model into memory in the background so the first reply is not slow."""
    def go():
        try: _call("/api/chat", {"model": MODEL, "messages": [{"role": "user", "content": "hi"}], "stream": False, "keep_alive": "30m", "options": {"num_predict": 1}}, timeout=300)
        except Exception: pass
    threading.Thread(target=go, daemon=True).start()

BAD = re.compile(r"as an ai|language model|i'?m (just )?an ai|i am (just )?an ai|i cannot help|i can'?t help with", re.I)
def _tidy(t):
    t = re.sub(r"[*_#`>]+", "", t)
    t = re.sub(r"^\s*(emily|assistant)\s*:\s*", "", t.strip(), flags=re.I)
    t = re.sub(r"\s*\n\s*", " ", t).strip().strip('"')
    sents = re.findall(r"[^.!?।]+[.!?।]?", t)
    t = " ".join(s.strip() for s in sents[:5]).strip()
    return t[:700]

def _clean_history(messages):
    out = []
    for m in messages[-10:]:
        role = "assistant" if m.get("role") == "assistant" else "user"
        content = str(m.get("content", ""))[:1500]
        if out and out[-1]["role"] == role: out[-1]["content"] += "\n" + content
        else: out.append({"role": role, "content": content})
    while out and out[0]["role"] != "user": out.pop(0)
    return out

_warned = [None]
def ai_reply(messages, flagged=None):
    """Returns reply text from the local model, or None (caller falls back to offline())."""
    hist = _clean_history(messages)
    if not hist: return None
    last_user = next((m["content"] for m in reversed(hist) if m["role"] == "user"), "")
    last_bot = next((m["content"] for m in reversed(hist) if m["role"] == "assistant"), "")
    system = SYSTEM + LANG_HINT[language(last_user)]
    if flagged:
        system += (f"\nSAFETY NOTE: the person recently shared something heavy ({flagged}). Be extra gentle, gently check how safe they feel right now, "
                   "and softly remind them that real people (a trusted person, or Tele-MANAS 14416) can help. Stay with them; do not end the conversation.")
    for temp in (0.7, 0.5):
        try:
            r = _call("/api/chat", {"model": MODEL, "stream": False, "keep_alive": "30m",
                                    "messages": [{"role": "system", "content": system}] + hist,
                                    "options": {"temperature": temp, "top_p": 0.9, "repeat_penalty": 1.15, "num_predict": 220, "num_ctx": 4096}})
            text = _tidy(r.get("message", {}).get("content", ""))
        except Exception as e:
            if _warned[0] != str(e)[:60]:
                _warned[0] = str(e)[:60]
                print(f"[Emily] Ollama problem: {e}\n        Is Ollama running, and did you run:  ollama pull {MODEL} ?")
            return None
        if text and not BAD.search(text) and text != last_bot:
            return text
    return None

# ---------- fallback (only used if Ollama is not available) ----------
TOPICS = [
 (r"\b(anxi|worr|nervous|panic|scared|overthink|tension|ghabra|dar lag)", "That sounds really uncomfortable, and anxiety can make everything feel louder. Let’s slow down together: breathe in for 4, hold for 4, out for 6. When you’re ready, what is your mind running to the most?"),
 (r"\b(exam|test|marks|result|study|padhai|assignment|deadline|placement)", "Exams and deadlines can feel like the whole world is resting on you. Your stress makes sense. What part is weighing on you most: the amount to do, or the fear of how it turns out?"),
 (r"\b(sleep|insomnia|neend)", "Not sleeping is rough, and everything feels harder when you’re tired. Is it your thoughts keeping you awake, or something else?"),
 (r"\b(lonely|alone|no friends|akela|akeli)", "Loneliness can hurt in a very real way, and I’m glad you reached out. You’re not a burden here. What has been making things feel so isolating lately?"),
 (r"\b(sad|down|low|cry|depress|udaas|dukhi|rona)", "I’m sorry you’re hurting. Sadness like this deserves space, not a quick fix. Would you like to tell me what’s been weighing on you?"),
 (r"\b(angry|anger|furious|frustrat|gussa)", "It sounds like a lot of frustration has built up, and that’s valid. Anger often sits on top of hurt. What happened?"),
 (r"\b(family|parents|mom|dad|mother|father|ghar|papa|mummy)\b", "Family situations can be so tangled, because we care and still get hurt. I’m listening. What’s been happening at home?"),
 (r"\b(breakup|girlfriend|boyfriend|relationship|partner|crush|dumped)", "That sounds like it really stings. Do you want to tell me what happened, in your own time?"),
 (r"\b(died|death|passed away|grief|funeral)", "I’m so sorry for your loss. Grief has no timetable, and whatever you’re feeling is okay. Would you like to tell me about them?"),
 (r"\b(happy|good news|excited|proud|khush|achha)", "I’m really glad to hear that! You deserve good moments. What made today feel like this?"),
 (r"\b(thanks|thank you|shukriya|dhanyavad)", "You’re very welcome. I’m glad you’re here. Is there anything else on your mind?")]
GENERIC = itertools.cycle(["I’m here, and I’m listening. Take your time. What’s on your mind?",
 "Thank you for sharing that with me. Can you tell me a little more about how it’s making you feel?",
 "I hear you. What part of this is hardest right now?"])
HINGLISH_REPLIES = itertools.cycle(["Main yahin hoon aur sun rahi hoon, jaldi kuch nahi hai. Aaj ka din kaisa raha?",
 "Mujhe khushi hai ki aapne ye share kiya. Thoda aur batao, kya hua?",
 "Ye sunke bura laga. Aapki feelings bilkul valid hain. Abhi sabse zyada kya pareshan kar raha hai?"])

def offline(text):
    for pat, reply in TOPICS:
        if re.search(pat, text, re.I): return reply
    return next(HINGLISH_REPLIES) if language(text) != "english" else next(GENERIC)
