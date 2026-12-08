import sys
sys.path.insert(0, "/home/xgillard/.copilot/skills/xavier-slides")
from xg_deck import *

prs = new_deck()

title_slide(prs, "LUMINUS // Board IT", ["Prompt-to-Weight", "Distillation"], ["SFT + DPO", "Xavier **GILLARD**"])

punch(prs, ["Does that [[cyan|actually]]", "mean anything?"], "pink", 110, foot="(spoiler: yes)", foot_size=22)

punch(prs, ["Take an open-source model", "and teach it to behave", "like [[red|a Luminus representative]]"], "yellow", 68)

# Concretely? - progressive build in two slides
for step in (1, 2):
    s = content(prs, "Concretely?")
    items = [("🧠📖", "Today", ["A [[blue|**genius**]] who forgets everything", "+ a manual, re-read", "[[pink|**at every question**]]"])]
    columns(s, items[:1], y=230, total=620, x0=90)
    text(s, 700, 330, 200, 120, "VS", font=F_TITLE, size=60, color="grey", align="c", bold=True)
    if step == 2:
        columns(s, [("🎓🙂", "Proposed", ["An [[green|**average person**]]", "[[green|**trained**]] on how we treat customers", "They just *know*".replace("*", "")])],
                y=230, total=620, x0=880)

punch(prs, ["The manual =", "our [[cyan|long system prompt]]"], "black", 90, foot="Re-read and re-paid on every single call", foot_size=22)

s = content(prs, "What we did")
columns(s, [("⏱️", "½ day", ["Innovation Days", "hackathon"]),
            ("🤏", "8B model", ["Llama 3.1", "tiny, on purpose"]),
            ("💬", "177", ["real conversations", "ToV + domain knowledge"])])

punch(prs, ["Just an [[white|experiment]]", "not a product"], "yellow", 110)

# Example (verbatim)
s = content(prs, "Example", source=["Innovation Days", "verbatim model outputs"])
box(s, 90, 170, 1420, 150, "paper", radius=0.2)
text(s, 120, 180, 1360, 130,
     ["« Ma facture est trop chère. Je suis pas content.", "Comment je fais pour contester ça ? »",
      "[[grey|\"My bill is too expensive. I'm not happy. How do I contest it?\"]]"],
     size=18, align="c", anchor="m", spacing=1.2)
box(s, 90, 340, 690, 540, "paper", radius=0.06)
text(s, 125, 370, 620, 50, "Generic LLM", font=F_TITLE, size=26, color="grey", bold=True, upper=True)
text(s, 125, 430, 620, 400,
     ["Il est tout à fait normal de vouloir contester une facture […]",
      "**1.** Vérifiez votre facture", "**2.** Contactez le fournisseur", "**3.** Demandez une réévaluation",
      "**4.** Examinez les services ou les produits",
      "**5.** Contactez une organisation de protection des consommateurs",
      "**6.** [[red|Faites appel à une juridiction]]"], size=14, color="ink", spacing=1.3)
box(s, 820, 340, 690, 540, "lightblue", radius=0.06)
text(s, 855, 370, 620, 50, "Fine-tuned (8B)", font=F_TITLE, size=26, color="blue", bold=True, upper=True)
text(s, 855, 430, 620, 400,
     ["Si votre facture [[blue|**EAN (Energy Account Number)**]] est trop chère, je vous recommande de consulter votre point de vente ou [[blue|**votre compteur**]] pour identifier si les données sont correctes.",
      "[[pink|**Voici les étapes à suivre :**]]",
      "Vérifiez les données de votre compteur ou de votre point de vente.",
      "Soyez précis lorsque vous transmettez les données.",
      "Si vous avez besoin de plus d'aide, [[blue|**n'hésitez pas à me le faire savoir.**]]"],
     size=14, color="ink", spacing=1.3)

s = content(prs, "The upside")
cards(s, [("green", "💶", "Cost control", "~80% cheaper"),
          ("blue", "🛡️", "Sovereignty", "our weights, no lock-in"),
          ("yellow", "⚡", "Latency", "see next slide")], y=230)

punch(prs, ["Conservative estimate:", "[[red|~80% cheaper]]", "than a frontier model"], "yellow", 76,
      foot="Fewer tokens per query · smaller model to run", foot_size=20)

punch(prs, ["Smaller model [[cyan|+]] shorter prompt", "= faster [[cyan|twice]]"], "pink", 66)

s = content(prs, "The price")
banners(s, [("purple", "CAPEX", "GPUs / infrastructure"),
            ("blue", "Human expertise", "fine-tuning"),
            ("yellow", "Serving", "can be offloaded to cloud → sovereignty vs spend")])

punch(prs, ["So we propose a [[cyan|PoC]]", "at 24–32B"], "black", 80,
      foot=["Judge score · tokens saved · human spot-check", "Go / no-go.  Decision needed: ______"], foot_size=20)

out = "/home/xgillard/.copilot/session-state/a6f4a998-aa0a-4ccd-b010-7a0db4b5f46f/files/prompt-to-weight.pptx"
prs.save(out)
print(out)
