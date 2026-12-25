# Series 117 Part 3: cast (sheet `cast.jpg`, new faces `faces.png`; **APPROVED by the user**)
Returning, unchanged (specs in `stories/series117/cast.py`): **Ren** (`ren_bandaged` / `ren_glow`: a fresh bandage, Draven ripped the old one off in Part 2), **Mr Sable**, **Kai** (does not know Ren),
**Draven**, **Milo** (one flashback cut), the **Destruction Sovereign** (now in the red sky over the academy), the Destruction kids (`smash1`, `smash2`, `s_dest3` + crowd).

New:
- **The hunters** (user: "Improve hunters design" -> second version): taller than everybody, ragged cloaks closing over the front, deep hoods, carved beast masks whose eyes and carved lines glow like embers,
  bone thorns on the arms, a quiver of glowing arrows, a black twisted bow with ember cracks (`hunter_bow`, `hunter_bow_drawn`, `hunter_arrow`). No Path badge. Their leader Noct is NOT among them (Part 4).
  - `hunter_stag` (scale 1.3): bone stag mask, antlers, a mantle of leaves and moss.
  - `hunter_wolf` (1.22): grey wolf mask with ears and fangs, a wolf-fur mantle.
  - `hunter_raven` (1.18): black raven mask with a long beak, a mantle of black feathers (never a ring of feathers round the head: that reads as a Native American headdress).
- **The three kids of the seventh Path, long ago** (user: "enhance enigmata 3 child" -> second version, dressed after the user's own Enigmata design in `stories/series117/ref/`): deep violet cloaks with
  glowing edges, a cream panel with a pointed arch and a closed eye, the seventh Path's badge, the mask's tears (and diamond) painted on their faces. Always shown with `flashback` + grade `longago`:
  the world is sepia, they are the only colour in it. Sculpts `enigmata_kids.py`, sheets `enigmata_kids.jpg`, `enigmata_kids_longago.jpg`.
  - `eni_girl`, **the last Enigmata kid** (0.98): long black hair, a braid round the head, a thick plait with silver stars and violet ribbons, long cloak, **the silver key with the violet stone** on her chest
    (the one Mr Sable wears later). Calm, the leader of the three.
  - `eni_boy`, **the card reader** (0.93): windblown blond hair, freckles, the cream mask (closed eyes, tears, smile) pushed to the side of his head, a fan of **eye cards** (`eye_cards`, single `eye_card`), short tunic.
  - `eni_little`, **the little one** (0.76): hidden in a big hood whose opening IS an eye, a second eye on its back, two red plaits, a tooth gap, a rag doll in the same hood (`eni_doll`).
  - **Expression: serious, all three, always** (user: "make enigmata's child expression serious too"): face `serious` (level lids, low straight brows, closed mouth). Never smiling, never cute; when they are hunted: `scared`, `brace`, not `cry`-comedy.
  - **They have no legs: they float** a little above the ground, the robe ends in torn glowing points, clouds of purple mist where the legs would be (user). `E_FLOAT`, `E_MIST` in cast.py; sheet: `python3 stories/series117/kids_sheet.py`.
  - What they hold and how: `E_HOLD` in `stories/series117/cast.py`.
- `sable_boy` (0.78): **Mr Sable as a boy**: the same skin, round silver glasses, starry cloth and low knot; black hair with two loose strands; no mark to be seen. For "Because I was there." **Approved by the user:** he watches as a boy, and the last Enigmata kid presses her silver key into his hand: the same key he wears as headmaster and gives to Ren.
