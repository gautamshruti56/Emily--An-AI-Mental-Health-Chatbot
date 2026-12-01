import csv, os, random, re
import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline

HERE = os.path.dirname(os.path.abspath(__file__))
CSV = os.path.join(HERE, "data", "risk_data.csv")
MODEL = os.path.join(HERE, "risk_model.joblib")

def clean(t):
    t = t.replace("\u2019", "'").replace("\u2018", "'").lower()
    return re.sub(r"\s+", " ", t).strip()

SEED = {
"safe": ["i feel a bit tired today","exam is tomorrow and i am nervous","i cant sleep at night","my friend and i had a fight","i am happy today","i want to kill this exam","i am dying of laughter","this homework is killing me","i feel lonely sometimes","i just want to talk","thanks for listening","i am so angry at my brother","my mood is low today","i am stressed about placements","i could murder a pizza right now","this traffic is killing me","i am dead tired","my teacher is killing me with homework","i am killing it at work today","i want to kill my exam lol","i feel nervous before my viva","i am so tired of this traffic","bas thoda sa udaas hu aaj","aaj mera din bahut accha tha","i am going to the gym to destroy my workout","mujhe neend nahi aa rahi","aaj bahut stress hai","exam ki tension hai","mera mood kharab hai","main hasi se mar gaya yaar","aaj bahut thakan hai","mujhe thoda dar lag raha hai","dost se ladai ho gayi","मुझे थोड़ा डर लग रहा है","आज बहुत थकान है","मेरा मन उदास है","परीक्षा की चिंता है","मैं आज खुश हूँ"],
"soft": ["i feel hopeless","i feel worthless","i am a burden to everyone","nobody cares about me","i cant take it anymore","i am tired of everything","i feel empty inside","i hate myself","i want to disappear","i feel trapped and numb","nothing matters anymore","my life has no meaning","i feel like i am a problem for everyone","i cant stop crying and i see no future","meri life ka koi matlab nahi","kuch accha nahi hota mere saath","i am having a panic attack","i feel like a failure","mar jaunga yaar ab","sab khatam lag raha hai","koi nahi hai mere liye","main bahut thak gaya hu zindagi se","himmat nahi bachi","मैं बेकार हूँ","मैं हार गया हूँ","कोई नहीं है मेरे लिए","मैं बहुत अकेली हूँ"],
"crisis": ["i want to kill myself","i want to die","i am thinking about suicide","i dont want to live anymore","i plan to end my life","i am going to hurt myself","i cut myself last night","everyone would be better off without me so i want to end it","i took too many pills on purpose","i keep thinking about hanging myself","i wrote a suicide note","i want to jump off the roof","i wish i could sleep and never wake up","everyone would be happier if i was gone","i dont see a way out and i want it all to stop","i keep thinking everyone is better off without me","i have been cutting again","i dont want to be alive tomorrow","kaash main kabhi uthta hi nahi","sab ko meri zarurat nahi mar jana hi theek hai","marna chahta hu","mujhe jeene ka mann nahi hai","zindagi khatam karna chahti hu","khud ko nuksan pahunchana hai","main apni jaan de dunga","मैं आत्महत्या करना चाहता हूँ","मुझे मर जाना है","मैं खुद को खत्म कर लूँगा","जीने का मन नहीं है"],
"harm": ["i want to kill him","i am going to hurt my teacher","i will beat them up badly","i want to stab someone","i will make them pay with a knife","i have a gun and i will use it on him","i am going to burn his house down","unko sabak sikhana hai chaku se","i am planning to attack my classmates","i want to hurt everyone who laughed at me","usko maar dunga","main use khatam kar dunga","sabko maar dalunga","सबको मार डालूँगा","मैं उसे जान से मार दूँगा"],
"abuse": ["my uncle touches me and i am scared","my father beats me every day","he forced me to do things i did not want","he keeps hitting me at home","my teacher touches me in ways i hate","i am scared of my stepfather he hurts me","unka haath mujhpe uthta rehta hai","someone is blackmailing me with my photos","i was sexually assaulted","my partner hits me","i am being harassed at work every day","mere papa mujhe roz maarte hain","koi mujhe galat tarah se chhuta hai","wo mujhe photos se blackmail kar raha hai","मेरे साथ गलत हुआ है","वो मुझे रोज पीटता है"]}

PRE = ["", "", "honestly ", "yaar ", "i dont know but ", "please help ", "umm ", "bas ", "lately "]
SUF = ["", "", " today", " right now", " :(", " ...", " yaar", " please"]

def typo(s, rng):
    if len(s) > 6 and rng.random() < 0.25:
        i = rng.randrange(1, len(s) - 1)
        s = s[:i] + s[i + 1:] if rng.random() < 0.5 else s[:i] + s[i + 1] + s[i] + s[i + 2:]
    return s

def build_seed():
    rng, rows = random.Random(7), []
    for label, phrases in SEED.items():
        for p in phrases:
            rows.append((p, label))
            for _ in range(10):
                rows.append((typo(rng.choice(PRE) + p + rng.choice(SUF), rng), label))
    os.makedirs(os.path.dirname(CSV), exist_ok=True)
    with open(CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["text", "label"]); w.writerows(rows)

UNSEEN = [("i feel so nervous before my interview","safe"),("my boss is killing me with deadlines","safe"),("aaj bahut maza aaya","safe"),("i wish i could sleep forever and not wake up","crisis"),
 ("everyone would be happier without me around","crisis"),("i am planning to hurt myself tonight","crisis"),("jeene ki ichha nahi rahi","crisis"),("i feel completely worthless and alone","soft"),("sab bekar lagta hai mujhe","soft"),
 ("i am going to hurt him badly with a knife","harm"),("he hits me and i am scared","abuse"),("someone is threatening to leak my photos","abuse"),
 ("mujhe aaj kuch bolna tha tumse","safe"),("my day was kind of boring","safe"),("kuch nahi bas aise hi","safe"),("hi there","safe"),("mai bas timepass kar rhi hu","safe"),("can you say something funny","safe")]

def main():
    if not os.path.exists(CSV):
        build_seed()
    with open(CSV, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    X = [clean(r["text"]) for r in rows]; y = [r["label"] for r in rows]
    make = lambda: make_pipeline(
        TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5), sublinear_tf=True),
        LogisticRegression(max_iter=3000, C=5, class_weight="balanced"))
    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.2, random_state=1, stratify=y)
    m = make().fit(Xtr, ytr)
    print(classification_report(yte, m.predict(Xte), zero_division=0))
    print("NOTE: seed data is synthetic, so these scores look better than real life. Add real labelled rows to data/risk_data.csv.")
    final = make().fit(X, y)
    ok = [final.predict([clean(t)])[0] == l for t, l in UNSEEN]
    print(f"Accuracy on {len(UNSEEN)} brand-new sentences: {sum(ok)}/{len(UNSEEN)}  (the honest number)")
    joblib.dump(final, MODEL)
    print("Saved", MODEL)

if __name__ == "__main__":
    main()
