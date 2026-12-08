---
name: xavier-slides
description: Build or plan slide decks in Xavier Gillard's personal presentation style (very visual, minimal text, flat-colour punchline slides, blue condensed titles, progressive builds, humour). Use whenever Xavier asks for slides, a deck, a pitch, a presentation plan or a PPTX.
---

# Xavier's slide style

Derived from his lecture "IA ET ARCHIVES" (LHIST2532, UCLouvain) and his Luminus board pitch. Follow it by default; he wants **very clean slides with little text** — the story lives in the speaker's mouth (put detail in speaker notes, never on the slide). Language: whatever the audience needs (the pitch was English, the course French).

## Storytelling rhythm
- Never go straight to the point. Warm up: *hook question → plain-words answer → analogy → what we did (humble: "just an experiment") → concrete examples → pros → cons/price → ask/next step*.
- Rhetorical pattern: question → answer; definition → punchline; concept → misconception → demo → trade-offs.
- Use one concrete analogy (genius who forgets + manual vs. average person you train; cargo ship vs boat). Add a light pop-culture/humour beat when it fits.
- Be honest about limits (tiny model, tiny dataset, estimates "to be measured"). It builds credibility with boards.
- Verbatim real examples beat paraphrase; highlight the 2–3 fragments to talk about (coloured marker), and abbreviate long baselines with […].
- Respect the time budget (~30–60 s per slide; 5 min ≈ 12–14 sparse slides).

## Slide types (16:9)
1. **Title** – black bg, small bold white line top-left, giant thin uppercase sky-blue title, bottom-right small white author line (first name light, SURNAME bold).
2. **Punchline** – flat pink / mustard yellow / black background, huge condensed uppercase (Anton), max ~2 lines, key words in a contrasting colour (cyan on pink/black, red or white on yellow). Optional small footnote line.
3. **Content** – white bg, uppercase bold condensed sky-blue title top-left, optional small grey bold source tag top-right; body = icon + short heading + 1–3 grey lines. Layouts: 2–3 columns, 2×2 grid, stacked rounded banners, coloured rounded cards, horizontal pipeline of circles + arrows.
4. **Image/section** – full-bleed photo with bold title (use when a real image is available).
5. **Progressive build** – repeat the same slide adding one element each time (preferred over animations; also works in PPTX).
6. **Recap** – "Souviens-toi…" style callbacks; closing slide in black.

Rules: max 2–3 short lines per block; colour key words instead of bolding paragraphs; flat colourful icons/emoji; no dense tables; no paragraphs of prose except a verbatim quote that is the point of the slide.

## Palette & fonts
Blue `3AA6DB` (main accent), pink `FF5A93`, mustard `FDC962`, red `FF2D3F` (emphasis), cyan `00E5D8` (highlight on pink/black), green `8BC063`, purple `C060DF`, orange `FF9F43`, grey `777777` (secondary text), black/white.
Fonts: titles **Oswald**, punchlines **Anton**, body **Comfortaa** (rounded). Fonts are bundled in `fonts/` — install them (`cp fonts/* ~/.fonts && fc-cache -f`, or double-click on Windows/macOS) so PowerPoint/LibreOffice render faithfully; tell Xavier to install them too.

## Producing a deck
- Plan first in Markdown (slide list + speaker notes) if he asks to "prepare the plan"; get his reaction before polishing.
- For an editable PPTX use `xg_deck.py` in this folder (python-pptx; run with `uv run --with python-pptx python deck.py`). Helpers: `title_slide`, `punch`, `content`, `columns`, `cards`, `banners`, `box`, `text`, `notes`. Inline markup `[[cyan|word]]` and `**bold**`. See `example_deck.py` for a full 14-slide pitch.
- Always render to check: `soffice --headless --convert-to pdf deck.pptx && pdftoppm -r 50 -png deck.pdf pg`, then view the images (look for wrapped titles/overflow; shrink punchline size rather than adding lines).
- Add speaker notes with `notes(slide, "...")` when useful.
- Reply to him in French (short) unless he writes otherwise.

## Keep learning
When Xavier corrects a slide ("trop dense", "garde ça en verbatim", …), append the lesson to the **Learned preferences** list below so it sticks.

## Learned preferences
- Slides in the attached HTML were "far too dense" → always cut to a few words per slide.
- Wants real verbatim examples with the interesting parts visibly highlighted, to comment orally.
- Wants a brief note on expected benefit figures (e.g. "conservative ~80% cheaper than a frontier model") rather than hiding numbers; avoid unsupported hackathon claims.
- Prefers the hook "does this actually mean anything?" before jargon, then analogy, then experiment, examples, pros, cons.
- Wants editable PPTX that faithfully reproduces the visual design.
