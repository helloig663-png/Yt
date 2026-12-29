# Cast: "In This World, Missing Posters Go Up BEFORE You Disappear 📄" (story 15)

Specs `cast.py` -> `cast_actors.json`; hair `new_hair.py`; sculpted clothes `shapes.py`; what they hold = `HOLD` in cast.py. Pictures: `cast.jpg`, `sheets/body1|2.jpg`, `sheets/heads.jpg`, `sheets/ten.jpg`, `faces.png`.

| Who | Role | Look |
|---|---|---|
| **Ren** | MC, narrator | classic noob, exactly `shared/characters.json` -> `ren` |
| **Sheriff Barlow** (`barlow`) | the nicest man in town; guards your door; the hat takes people | big (1.14), perfect combed-back hair with silver temples (never covered: the clue), thick mustache, long dark duster, tall collar, gold star, turquoise bolo tie, black notebook in the breast pocket, everybody's keys on his belt, cowboy boots with spurs. ALWAYS carries his big brown hat in both hands, never wears it |
| **Barlow at nine o'clock** (`barlow_night`) | the same man, the smile is too wide | same clothes, face style `barlow15n` |
| **Goldie** (`goldie`) | Ren's big sister, disappeared two years ago; the only one who climbed out; hangs the posters | mop of golden ringlets, green eyes, freckles, round glasses mended with purple tape, teal denim jacket patched with purple tape, sun T-shirt, tube of rolled posters on her back, tape roll on her belt, one red and one green rubber boot |
| **Goldie two years ago** (`goldie_past`) | the girl in the picture and on the first poster | two curly bunches with yellow ribbons, gap in her teeth, the same taped glasses, yellow pinafore |
| **Mom** (`mom`) | waits by the window; "You only hang a missing poster for someone you want back" | messy bun with a grey streak, tired eyes, Goldie's freckles, rose knitted cardigan, flowered night dress, locket, bunny slippers |
| **The ten** (`nana gramps dino star bath mask gamer barber teach mail`) | fall out of the hat | all in night clothes, holding what they held at nine o'clock: candle, teddy, toothbrush, rubber duck, controller, comb. Their faces are on the other posters (Nana Rose, Old Wilbur, Ozzie, Nova, Hank, Vivian, Dex, Mr. Tully, Miss Applewood, Gus) |

**Purple = Goldie's tape only.** Nothing else in the town is purple (the glow deep in the hat is violet: that is where she came from).

## Props and places
- Props `mp_props.py` (docstring lists all), sculpted `prop_shapes.py`, artwork `make_assets.py`, sheets `props.py` -> `sheets/props_all.jpg`.
- Maps `sets.py` + `house.py` (coordinates in the docstrings): `poster_town` (street + Ren's real two-floor house), `poster_hide` (treehouse), `poster_hat` (inside the hat). Scenes `places.py` -> `sheets/places_1..5.jpg`.
- Every poster in the street is one prop: `street_posters_town` (the others) or `street_posters_ren` (his face everywhere).
- Planted clues: the tips of the letters of the missing line show on every torn poster; the billboard "SLEEP TIGHT! Sheriff Barlow is right outside your door"; Goldie's tape on Ren's lunchbox and on his door sign; in the treehouse the posters are still whole.
- Light presets `postday postnight bednight hallnight hidenight hatdeep`, grades `autumn dread`.
