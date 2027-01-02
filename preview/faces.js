// Classic-Roblox-style face decals, drawn procedurally (used by the preview and exported as PNGs for Studio).
// Face styles = a set of features; the emotion ("kind") then reshapes eyes, brows and mouth.
// kinds: smile, happy, laugh, neutral, sad, shock, scared, angry, smug, sleep, cry, brace (eyes screwed shut, teeth gritted), confused, blank (memory wiped), serious (level lids, low straight brows, a closed mouth: solemn, not cross)
export const FACE_STYLES = {
  classic: { eyes: 'oval' },                                                     // Ren: the classic noob face
  lashes: { eyes: 'oval', lashes: true, lip: '#5a1f1f' },
  mustache: { eyes: 'oval', brows: 'arc', mustache: '#5b3a22' },
  anime: { eyes: 'anime', brows: 'arc' },
  sparkle: { eyes: 'sparkle', blush: true, freckles: true, gap: true, brows: 'thin' },          // little kid
  lady: { eyes: 'oval', lashes: true, brows: 'arch', lip: '#c2364a', lipFill: true, mole: true },  // mom
  granny: { eyes: 'kind', brows: 'thin', glasses: 'round', blush: true, lip: '#b8576a', wrinkles: true },
  smug: { eyes: 'lidded', lashes: true, brows: 'raised', freckles: true, blush: true, lip: '#a33b4b', smirk: true }, // show-off kid
  confident: { eyes: 'oval', brows: 'thick', raisedOne: true, smirk: true, stubble: true },    // mailman
  mia: { eyes: 'anime', lashes: true, blush: true, brows: 'thin', lip: '#c4506a', iris: '#5a3a26' },            // story 06 best friend
  gus: { eyes: 'small', brows: 'bushy', browColor: '#b8b8bc', glasses: 'half', bags: true, mSpace: 18, wrinkles: true },   // 3D walrus mustache (layers) // pawnbroker
  vale: { eyes: 'narrow', brows: 'stern', mSpace: 4, monocle: true, cheeks: true, noSmile: true },                 // 3D pencil mustache (layers)
  baker: { eyes: 'oval', brows: 'arc', blush: true, mSpace: 16 },                                                     // 3D handlebar mustache (layers)      // rich man who never smiles
  mom7: { eyes: 'oval', lashes: true, brows: 'arch', lip: '#d05a72', lipFill: true, blush: true },                     // story 07 Mom
  dad7: { eyes: 'oval', brows: 'thick', stubble: true, bags: true, nose: true },                                        // story 07 Dad (sleepy)
  pell: { eyes: 'kind', brows: 'thin', browColor: '#9a9aa0', glasses: 'cateye', lip: '#8e1f3a', lipFill: true, wrinkles: true, mole: true }, // story 07 Mrs. Pell
  harold_alive: { eyes: 'kind', brows: 'thin', browColor: '#bdbdc2', wrinkles: true, blush: true },                          // story 07: the real Harold in his 1985 photo
  harold: { eyes: 'marble', brows: 'thin', browColor: '#c8c8cc', wrinkles: true, bags: true, grin: true },              // story 07 Harold: wet-marble eyes, too-wide smile
  milo: { eyes: 'sparkle', blush: true, gap: true, brows: 'thin', bandage: true },                                     // Series 117 Milo: little kid, band-aid on his cheek
  draven: { eyes: 'narrow', brows: 'stern', smirk: true, scar: true, bags: true },                                     // Series 117 Draven: Destruction bully, scar through his left brow
  sable: { eyes: 'lidded', brows: 'stern', browColor: '#b9b9c0', glasses: 'round', glassColor: '#c9ccd4', wrinkles: true, noSmile: true }, // Series 117 headmaster (3D goatee in layers)
  gran9: { eyes: 'kind', brows: 'thin', browColor: '#d6d6da', glasses: 'round', glassColor: '#c99a2e', lip: '#e0607e', lipFill: true, wrinkles: true, nose: true },   // story 09 Grandma: gold round glasses
  bea9: { eyes: 'anime', lashes: true, blush: true, freckles: true, gap: true, brows: 'thin', iris: '#6b3a1e' },          // story 09 Bea: little sister
  leo9: { eyes: 'oval', brows: 'thick', toothy: true, raisedOne: true },                                                // story 09 Leo: big showy grin
  hend9: { eyes: 'small', brows: 'bushy', browColor: '#c0602a', nose: true, cheeks: true, bags: true, mSpace: 16 },      // story 09 Mr. Henderson (3D ginger walrus mustache)
  mayor9: { eyes: 'oval', brows: 'thick', toothy: true, goldTooth: true, nose: true, cheeks: true },                  // story 09 the Mayor: gold tooth
  wx9: { eyes: 'oval', lashes: true, brows: 'arch', lip: '#e2335a', lipFill: true, shadow: 'rgba(40,180,190,0.55)', mole: true },   // story 09 the weather lady
  gpa9: { eyes: 'oval', brows: 'thick', mustache: '#1c1410', blush: true },                                            // story 09 Grandpa in 1979
  mom10: { eyes: 'oval', lashes: true, brows: 'arch', glasses: 'square', glassColor: '#b8283a', lip: '#d4586a', lipFill: true, blush: true },   // story 10 Mom: red square glasses
  tess10: { eyes: 'anime', lashes: true, brows: 'thick', iris: '#3a2414', dimples: true, freckles: true, blush: true },               // story 10 Tess: dimples
  patel10: { eyes: 'lidded', brows: 'bushy', browColor: '#2a2422', nose: true, bags: true, mSpace: 16 },                            // story 10 Mr. Patel: sleepy (3D chevron mustache)
  holl10: { eyes: 'kind', brows: 'thin', browColor: '#e4e4e8', glasses: 'half', rednose: true, wrinkles: true, lip: '#a8485a', blush: true }, // story 10 Mrs. Holloway: cold red nose
  wx10: { eyes: 'oval', brows: 'raised', toothy: true, cheeks: true, nose: true },                                                   // story 10 the weatherman: TV grin
  mom11: { eyes: 'oval', lashes: true, brows: 'arch', lip: '#b84a62', lipFill: true, freckles: true, blush: true, mole: true },     // story 11 Mom: freckles + beauty mark
  dad11: { eyes: 'small', brows: 'thick', glasses: 'square', glassColor: '#22201e', nose: true, bags: true },                        // story 11 Dad: black square glasses (3D beard)
  bea11: { eyes: 'sparkle', lashes: true, blush: true, gap: true, brows: 'thin', iris: '#2f6b3a' },                                 // story 11 Bea: little sister, green eyes, tooth gap
  milo11: { eyes: 'oval', brows: 'thick', toothy: true, freckles: true, raisedOne: true, nose: true },                             // story 11 Milo: cheeky grin
  double11: { eyes: 'oval', grin: true },                                                                                            // story 11 the other Ren: Ren's face, but the smile is too wide
  mom12: { eyes: 'oval', lashes: true, brows: 'arch', lip: '#c8202e', lipFill: true, mole: true, blush: true },                        // story 12 Mom: 1950s red lips
  otis12: { eyes: 'kind', brows: 'bushy', browColor: '#f0f0f2', glasses: 'round', glassColor: '#d8a93a', gap: true, wrinkles: true, nose: true }, // story 12 Otis at 82: gold glasses, the gap in his teeth
  otisboy12: { eyes: 'sparkle', brows: 'thick', gap: true, dimples: true, iris: '#5a3418' },                                     // story 12 Otis at 11 / 12: the same gap
  otisman12: { eyes: 'oval', brows: 'thick', gap: true, nose: true },                                                            // story 12 Otis at 20
  duffy12: { eyes: 'small', lashes: true, brows: 'stern', browColor: '#a8481c', lip: '#e0557a', lipFill: true, freckles: true, blush: true }, // story 12 Mrs. Duffy: guards the street
  mail12: { eyes: 'lidded', brows: 'thick', browColor: '#a87c34', stubble: true, smirk: true, nose: true },                      // story 12 the mailman
  bell12: { eyes: 'oval', lashes: true, brows: 'arch', shadow: 'rgba(60,150,235,0.6)', lip: '#f0389a', lipFill: true, blush: true }, // story 12 Miss Bell: 1985 make-up
  twing12: { eyes: 'anime', lashes: true, blush: true, brows: 'thin', iris: '#3a2414', smirk: true },                            // story 12 Miller girl (nine)
  twinb12: { eyes: 'anime', blush: true, brows: 'thick', iris: '#3a2414', toothy: true },                                        // story 12 Miller boy (still eight)
  lady12: { eyes: 'kind', lashes: true, brows: 'arch', lip: '#a23a5e', lipFill: true, dimples: true },                           // story 12 the lady at the bus station
  kai: { eyes: 'anime', brows: 'thick', browColor: '#8a3a16', iris: '#b8701c', freckles: true, raisedOne: true, nose: true },      // Series 117 Kai: big amber eyes that notice everything, one brow up
  enigirl: { eyes: 'anime', lashes: true, brows: 'arch', iris: '#5a3a2a', paint: '#7a48e0', diamond: true, dimples: true },         // Series 117, long ago: the last Enigmata kid, calm and kind. paint = the seventh Path's marks (the mask's diamond and tears)
  eniboy: { eyes: 'oval', brows: 'thick', browColor: '#a8803c', freckles: true, raisedOne: true, smirk: true, toothy: true, paint: '#7a48e0' },   // Series 117, long ago: the trickster with the eye cards
  enilittle: { eyes: 'sparkle', lashes: true, blush: true, brows: 'thin', gap: true, iris: '#6a4426', paint: '#7a48e0' },          // Series 117, long ago: the little one in the eye hood
  sableboy: { eyes: 'anime', brows: 'thin', glasses: 'round', glassColor: '#c9ccd4', iris: '#4a3226', nose: true },               // Series 117, long ago: Mr Sable as a boy, the same round silver glasses
  barlow15: { eyes: 'kind', brows: 'bushy', browColor: '#8a6a50', wrinkles: true, nose: true, dimples: true, blush: true, mSpace: 20 },                      // story 15 Sheriff Barlow: the nicest man in town (3D mustache)
  barlow15n: { eyes: 'kind', brows: 'bushy', browColor: '#5a4030', wrinkles: true, nose: true, bags: true, grin: true, mSpace: 22 },                            // story 15: the same man at nine o'clock: the smile is too wide
  goldie15: { eyes: 'anime', lashes: true, brows: 'thick', browColor: '#a8702a', iris: '#3f8f5a', freckles: true, smirk: true },                                 // story 15 Goldie: green eyes, freckles (her taped glasses are 3D)
  goldie15k: { eyes: 'anime', lashes: true, brows: 'thin', browColor: '#a8702a', iris: '#3f8f5a', freckles: true, gap: true, blush: true },                       // story 15 Goldie two years ago: the gap in her teeth
  mom15: { eyes: 'oval', lashes: true, brows: 'arch', browColor: '#6a4426', lip: '#c4606a', lipFill: true, bags: true, freckles: true },                          // story 15 Mom: tired eyes, Goldie's freckles
  gent15: { eyes: 'lidded', brows: 'thick', browColor: '#3a2a20', nose: true, stubble: true, bags: true },                                                      // story 15, the missing: the barber
  tooth15: { eyes: 'sparkle', brows: 'thick', gap: true, blush: true, freckles: true, iris: '#7a4a24' },                                                       // story 15, the missing: the boy in the dinosaur pyjamas
  rosa16: { eyes: 'oval', lashes: true, brows: 'arch', browColor: '#a8482a', lip: '#e0506a', lipFill: true, blush: true, dimples: true, mole: true },                  // story 16 Miss Rosa, the lunch lady
  cobb16: { eyes: 'kind', brows: 'bushy', browColor: '#f2f2f4', wrinkles: true, nose: true, bags: true, dimples: true, blush: true },                                                               // story 16 Mr Cobb, the janitor (3D white eyebrows)
  stone16: { eyes: 'small', brows: 'stern', browColor: '#5a5c64', glasses: 'square', glassColor: '#30323a', nose: true, wrinkles: true, noSmile: true },        // story 16 Principal Stone: never smiles
  briggs16: { eyes: 'oval', brows: 'thick', browColor: '#b8602a', nose: true, cheeks: true, freckles: true, toothy: true, mSpace: 20 },                         // story 16 Coach Briggs (3D horseshoe mustache)
  tyler16: { eyes: 'anime', brows: 'thick', iris: '#4a2c18', gap: true, dimples: true },                                                                        // story 16 Tyler: the gap in his grin
  pizza16: { eyes: 'lidded', brows: 'thick', browColor: '#5a3a22', freckles: true, nose: true, stubble: true },                                                 // story 16 the pizza guy who got dumped
  gran16: { eyes: 'kind', lashes: true, brows: 'thin', browColor: '#a88cc0', glasses: 'cateye', glassColor: '#e0559a', lip: '#e0408a', lipFill: true, wrinkles: true, dimples: true, blush: true },   // story 16 Grandma: pink cat-eye glasses
  clown16: { eyes: 'oval', lashes: true, brows: 'arch', browColor: '#3a6ad0', shadow: 'rgba(60,130,235,0.75)', lip: '#e02a34', lipFill: true },                 // story 16 the clown (3D red nose)
  finch17: { eyes: 'kind', brows: 'bushy', browColor: '#8c8e96', nose: true, wrinkles: true, blush: true, mSpace: 15 },                                         // story 17 Mr Finch: hugged forty years ago, never shivered since
  fyoung17: { eyes: 'oval', brows: 'thick', browColor: '#5a3a24', nose: true, blush: true, mSpace: 15 },                                                      // story 17 the stranger in the blizzard (Mr Finch, forty years younger)
  mom17: { eyes: 'oval', lashes: true, brows: 'arch', browColor: '#2a1e24', lip: '#cc4a5c', lipFill: true, blush: true, dimples: true },                       // story 17 Mom
  girl17: { eyes: 'anime', brows: 'thin', browColor: '#2a1e24', iris: '#5a3420', gap: true, blush: true },                                                    // story 17 Mom at six
  teach17: { eyes: 'oval', lashes: true, brows: 'thin', browColor: '#8a4a2a', freckles: true, lip: '#e0506a', toothy: true },                                  // story 17 the teacher who swims in January
  bear17: { eyes: 'small', brows: 'thick', browColor: '#4a2e1c', nose: true, cheeks: true, mSpace: 16 },                                                      // story 17 her husband, who hugs like a bear
  gent17: { eyes: 'lidded', brows: 'thick', browColor: '#6a4a30', glasses: 'round', nose: true },                                                             // story 17 handshake man
  lady17: { eyes: 'narrow', lashes: true, brows: 'arch', browColor: '#c89a50', lip: '#a03050', mole: true },                                                  // story 17 handshake lady
  // story 18 Kind Flowers: Mr Moss (3D eyebrows and mustache), the same man ill in bed, Mrs Bell, the teacher, Tim, the neighbours
  moss18: { eyes: 'small', brows: null, nose: true, bags: true, wrinkles: true, mSpace: 20 },
  moss18s: { eyes: 'kind', brows: null, nose: true, rednose: true, bags: true, wrinkles: true, blush: true, mSpace: 20 },
  bell18: { eyes: 'oval', lashes: true, brows: 'arch', browColor: '#b87434', lip: '#e0405e', lipFill: true, blush: true, cheeks: true, dimples: true },
  teach18: { eyes: 'oval', brows: 'thick', browColor: '#241a18', glasses: 'round', glassColor: '#d8a93a', toothy: true, nose: true },
  tim18: { eyes: 'sparkle', brows: 'thick', browColor: '#a8482a', freckles: true, gap: true, bandage: true, iris: '#3a7a5a' },
  gran18: { eyes: 'kind', brows: 'thin', browColor: '#c8c6ce', glasses: 'cateye', lip: '#b04a7a', wrinkles: true, blush: true },
  mail18: { eyes: 'lidded', brows: 'thick', browColor: '#2e1e18', mustache: '#3a2620', nose: true },
  big18: { eyes: 'small', brows: 'bushy', browColor: '#8a4a26', cheeks: true, nose: true },
  jog18: { eyes: 'anime', lashes: true, brows: 'thin', browColor: '#241a20', lip: '#d8607a', dimples: true, iris: '#5a3420' },
  otto18: { eyes: 'narrow', brows: 'raised', browColor: '#7a706a', bags: true, nose: true, stubble: true },
  dino18: { eyes: 'sparkle', brows: 'arc', gap: true, blush: true, iris: '#4a3420' },
  mom16: { eyes: 'oval', lashes: true, brows: 'arch', browColor: '#3a2418', lip: '#c45a5a', lipFill: true, bags: true, dimples: true },                          // story 16 Mom: tired and kind, works nights
  elder: { eyes: 'small', brows: 'bushy', browColor: '#9a9a9e', mustache: '#a9a9b2', mustacheLine: '#6e6e78', wrinkles: true }, // old man
};
// talk: 0 = the emotion's own mouth; 1..3 = talking mouth shapes (slightly open .. wide), eyes and brows keep the emotion
// Roblox catalog faces fill the front of the head: big solid eyes, thick lines. The features are drawn in a 256 box and then
// scaled up about the middle of the face (FACE_SCALE; a style can set its own 'scale').
export const FACE_SCALE = 1.85;
const INK_W = 1.3;   // every stroke a bit bolder, like the catalog decals
export function drawFace(g, style, kind, S = 256, talk = 0) {
  g.clearRect(0, 0, S, S);
  const F = FACE_STYLES[style] || FACE_STYLES.classic, K = F.scale ?? FACE_SCALE;
  g.save(); g.translate(S / 2, S * 0.52); g.scale(K, K); g.translate(-S / 2, -S * 0.52);
  drawFeatures(g, style, kind, S, talk);
  g.restore();
}
function drawFeatures(g, style, kind, S, talk) {
  g.lineCap = 'round'; g.lineJoin = 'round';
  const F = FACE_STYLES[style] || FACE_STYLES.classic;
  if (F.noSmile && (kind === 'happy' || kind === 'laugh')) kind = 'smile'; // never smiles: joy reads as a tight frown
  const ink = '#141414';
  const cx = S / 2, EY = S * 0.43, EX = S * 0.115 * (F.eyes === 'anime' || F.eyes === 'sparkle' ? 1.22 : 1), MY = S * 0.6;
  const fillE = (x, y, rx, ry, c = ink) => { g.fillStyle = c; g.beginPath(); g.ellipse(x, y, rx, ry, 0, 0, 7); g.fill(); };
  const line = (pts, w = 4.5, c = ink) => { g.strokeStyle = c; g.lineWidth = w * INK_W; g.beginPath(); g.moveTo(...pts[0]); for (const q of pts.slice(1)) g.lineTo(...q); g.stroke(); };
  const arc = (x, y, r, a0, a1, w = 4.5, c = ink) => { g.strokeStyle = c; g.lineWidth = w * INK_W; g.beginPath(); g.arc(x, y, r, a0 * Math.PI, a1 * Math.PI); g.stroke(); };
  const smugK = kind === 'smug' || (F.smirk && (kind === 'smile'));
  // cheeks / skin details first (under the ink)
  if (F.blush && kind !== 'serious' || kind === 'happy' || kind === 'laugh') for (const s of [-1, 1]) fillE(cx + s * 44, EY + 30, 15, 8, F.blush ? 'rgba(240,110,120,0.45)' : 'rgba(240,110,120,0.25)');
  if (F.freckles) { g.fillStyle = 'rgba(150,80,40,0.75)'; for (const [dx, dy] of [[-40, 22], [-32, 28], [-46, 30], [40, 22], [32, 28], [46, 30], [-4, 24], [5, 26]]) { g.beginPath(); g.arc(cx + dx, EY + dy, 2.2, 0, 7); g.fill(); } }
  if (F.stubble) { g.fillStyle = 'rgba(60,40,30,0.35)'; for (let k = 0; k < 40; k++) { const a = k * 2.4, r = 18 + (k * 7 % 22); g.beginPath(); g.arc(cx + Math.cos(a) * r * 1.3, MY + 18 + Math.sin(a) * r * 0.45, 1.6, 0, 7); g.fill(); } }
  if (F.wrinkles) { for (const s of [-1, 1]) { arc(cx + s * 30, MY - 2, 16, s > 0 ? 1.6 : 0.9, s > 0 ? 2.0 : 1.4, 2, 'rgba(90,60,40,0.5)'); line([[cx + s * 50, EY - 6], [cx + s * 58, EY - 2]], 2, 'rgba(90,60,40,0.5)'); line([[cx + s * 50, EY + 2], [cx + s * 58, EY + 3]], 2, 'rgba(90,60,40,0.5)'); } }
  if (F.shadow) for (const s of [-1, 1]) fillE(cx + s * S * 0.115, EY - 14, 21, 10, F.shadow);
  if (F.mole) fillE(cx + 30, MY - 6, 2.6, 2.6, '#3a2418');
  // eyes
  for (const s of [-1, 1]) {
    const x = cx + s * EX;
    const wink = smugK && s === 1 && F.eyes === 'lidded';
    if (F.eyes === 'marble' && kind !== 'sleep') {
      const big = kind === 'shock' || kind === 'scared' ? 1.15 : 1;
      g.fillStyle = '#c9d3d8'; g.strokeStyle = '#3a3f44'; g.lineWidth = 3;
      g.beginPath(); g.ellipse(x, EY, 16 * big, 16 * big, 0, 0, 7); g.fill(); g.stroke();
      fillE(x + 2, EY + 3, 11 * big, 11 * big, 'rgba(120,140,150,0.55)');
      fillE(x - 5, EY - 6, 6, 5, 'rgba(255,255,255,0.95)'); fillE(x + 6, EY + 7, 2.5, 2, 'rgba(255,255,255,0.85)');
      if (kind === 'angry') line([[x - 16, EY - 10], [x + 16, EY - 4]], 5);
    }
    else if (kind === 'laugh' || kind === 'happy' && F.eyes !== 'sparkle') { line([[x - 11, EY + 4], [x, EY - 8], [x + 11, EY + 4]], 5); }
    else if (kind === 'sleep') { arc(x, EY - 4, 11, 0.15, 0.85, 4.5); }
    else if (kind === 'blink') line([[x - 11, EY + 2], [x + 11, EY + 2]], 5);   // eyes shut for a moment
    else if (kind === 'cry') { line([[x - 11, EY + 2], [x, EY - 3], [x + 11, EY + 2]], 5); }   // eyes squeezed shut
    else if (kind === 'brace') { line([[x + s * 11, EY - 4], [x - s * 3, EY + 1], [x + s * 11, EY + 6]], 5); }   // eyes screwed shut (> <), bracing
    else if (kind === 'blank') {   // memory wiped: the light goes out of the eyes (pale irises, no sparkle)
      const rx = F.eyes === 'narrow' ? 11 : 15, ry = F.eyes === 'narrow' ? 8 : 18;
      g.fillStyle = '#fff'; g.strokeStyle = ink; g.lineWidth = 3; g.beginPath(); g.ellipse(x, EY, rx, ry, 0, 0, 7); g.fill(); g.stroke();
      fillE(x, EY + 1, rx * 0.6, ry * 0.62, '#c3b4e6'); fillE(x, EY + 1, rx * 0.34, ry * 0.36, '#ded5f4');
    }
    else if (kind === 'angry') { fillE(x, EY + 3, 8, 9); }
    else if (kind === 'serious') {   // the upper lid comes down level over the eye, the look stays steady
      const an = F.eyes === 'anime' || F.eyes === 'sparkle', rx = an ? 15 : F.eyes === 'small' ? 7 : 8.5, ry = an ? 18 : 13, yi = EY - ry * 0.45, yo = EY - ry * 0.55, xi = x - s * (rx + 2), xo = x + s * (rx + 2);
      g.save(); g.beginPath(); g.moveTo(xi, yi); g.lineTo(xo, yo); g.lineTo(xo, EY + 40); g.lineTo(xi, EY + 40); g.closePath(); g.clip();
      if (an) { g.fillStyle = '#fff'; g.strokeStyle = ink; g.lineWidth = 3; g.beginPath(); g.ellipse(x, EY, rx, ry, 0, 0, 7); g.fill(); g.stroke(); fillE(x + s * 0.5, EY + 2, 8, 12, F.iris || '#3b2a1e'); fillE(x - 3.5, EY - 3, 3, 3, '#fff'); }
      else fillE(x, EY + 1, rx, ry);
      g.restore(); line([[xi, yi], [xo, yo]], an ? 4.2 : 3.6);
    }
    else if (F.eyes === 'anime' || F.eyes === 'sparkle') {
      const big = kind === 'shock' || kind === 'scared' ? 1.2 : 1;
      g.fillStyle = '#fff'; g.strokeStyle = ink; g.lineWidth = 3;
      g.beginPath(); g.ellipse(x, EY, 15 * big, 18 * big, 0, 0, 7); g.fill(); g.stroke();
      fillE(x + s, EY + (kind === 'sad' ? 4 : 2), 8 * big, 12 * big, F.iris || (F.eyes === 'sparkle' ? '#3b2a1e' : ink));
      fillE(x - 4, EY - 5, 3.5, 3.5, '#fff'); fillE(x + 3, EY + 6, 1.8, 1.8, '#fff');
    } else {
      let rx = 8, ry = 13;
      if (F.eyes === 'small') { rx = 6; ry = 8; }
      if (F.eyes === 'kind') { rx = 7; ry = 10; }
      if (F.eyes === 'narrow') { rx = 10; ry = 5; }
      if (kind === 'shock' || kind === 'scared') { rx *= 1.35; ry *= 1.35; }
      if (F.eyes === 'lidded' && kind !== 'shock' && kind !== 'scared') {
        fillE(x, EY + 2, rx, ry * 0.8); g.fillStyle = 'rgba(0,0,0,0)';
        line([[x - 12, EY - 4], [x + 12, EY - 4]], 4); // heavy lid
        g.save(); g.globalCompositeOperation = 'destination-out'; g.fillRect(x - 14, EY - 20, 28, 15); g.restore();
      } else fillE(x, EY + (kind === 'sad' ? 3 : 0), rx, ry);
      if (kind === 'shock' || kind === 'scared' || F.eyes === 'kind') fillE(x - 2.5, EY - 5, 2.6, 2.6, '#fff');
    }
    if (F.bags && kind !== 'sleep') arc(x, EY + 6, 11, 0.2, 0.8, 2, 'rgba(90,60,40,0.55)');
    if (F.lashes && kind !== 'sleep' && kind !== 'laugh') for (const k of [0, 1]) line([[x + s * (5 + k * 3), EY - 9 + k * 4], [x + s * (12 + k * 3), EY - 14 + k * 4]], 2.5);
    // brows
    const bc = F.browColor || ink, bw = F.brows === 'bushy' ? 8 : F.brows === 'thick' ? 6 : F.brows === 'thin' ? 3 : 4.5;
    const by = EY - (F.eyes === 'small' ? 20 : 26);
    // inner end of the brow is the one nearer the face centre (x - s*…)
    if (F.brows === null) { /* 3D eyebrows (hair) */ }
    else if (kind === 'angry' || kind === 'brace') line([[x - s * 12, by + 8], [x + s * 12, by - 3]], bw + 1, bc);              // inner low  = cross / straining
    else if (kind === 'confused') { if (s === 1) arc(x, by - 4, 13, 1.15, 1.85, bw, bc); else line([[x - 12, by + 4], [x + 12, by + 2]], bw, bc); }   // one brow up, one down
    else if (kind === 'sad' || kind === 'scared' || kind === 'cry') line([[x - s * 12, by - 5], [x + s * 12, by + 3]], bw, bc); // inner high = worried
    else if (kind === 'shock') arc(x, by - 2, 13, 1.15, 1.85, bw, bc);
    else if (kind === 'blank') line([[x - 12, by], [x + 12, by]], bw, bc);   // brows go flat
    else if (kind === 'serious') line([[x - s * 13, by + 6.5], [x + s * 13, by + 2.8]], Math.max(bw, 4.5), bc);   // straight and low
    else if ((F.raisedOne || F.brows === 'raised') && s === 1 && kind !== 'sleep') arc(x, by - 6, 13, 1.15, 1.85, bw, bc);
    else if (F.brows === 'arch') arc(x, by + 4, 14, 1.2, 1.8, bw, bc);
    else if (F.brows === 'stern') line([[x - s * 13, by + 5], [x + s * 12, by - 2]], 5, bc);
    else if (F.brows) line([[x - 12, by], [x + 12, by - (F.brows === 'raised' ? 2 : 0)]], bw, bc);
  }
  if (F.paint) {   // two short tear strokes under each eye, a diamond between the brows (the Enigmata mask)
    for (const s of [-1, 1]) for (const [y0, y1] of [[EY + 25, EY + 31], [EY + 37, EY + 42]]) line([[cx + s * (EX + 1), y0], [cx + s * (EX + 1), y1]], 4.6, F.paint);
    if (F.diamond) { g.fillStyle = F.paint; g.beginPath(); g.moveTo(cx, EY - 36); g.lineTo(cx + 6.5, EY - 25); g.lineTo(cx, EY - 14); g.lineTo(cx - 6.5, EY - 25); g.fill(); }
  }
  if (F.cheeks) for (const s of [-1, 1]) line([[cx + s * 46, EY + 22], [cx + s * 40, MY + 2]], 2.2, 'rgba(80,50,40,0.45)');
  if (F.nose) arc(cx, MY - 24, 9, 0.1, 0.9, 3, 'rgba(110,70,50,0.6)');
  if (F.rednose) { fillE(cx, MY - 22, 11, 9, 'rgba(225,70,80,0.8)'); fillE(cx - 3, MY - 25, 3.5, 2.5, 'rgba(255,220,220,0.8)'); }
  if (F.dimples && kind !== 'serious') for (const s of [-1, 1]) arc(cx + s * 40, MY + 2, 5, s > 0 ? 0.6 : -0.6, s > 0 ? 1.2 : 0.0, 2.4, 'rgba(90,50,40,0.6)');
  if (F.glasses === 'half') for (const s of [-1, 1]) { arc(cx + s * EX, EY - 2, 17, 0, 1, 3.5, '#b08a3a'); line([[cx + s * EX - 17, EY - 2], [cx + s * EX + 17, EY - 2]], 3.5, '#b08a3a'); if (s === 1) line([[cx - EX + 17, EY - 2], [cx + EX - 17, EY - 2]], 2.5, '#b08a3a'); }
  if (F.monocle) { g.strokeStyle = '#d4a632'; g.lineWidth = 4; g.beginPath(); g.arc(cx + EX, EY, 18, 0, 7); g.stroke(); g.fillStyle = 'rgba(200,230,255,0.18)'; g.fill(); line([[cx + EX + 13, EY + 13], [cx + EX + 30, EY + 50], [cx + EX + 24, EY + 90]], 2, '#d4a632'); }
  if (F.glasses === 'cateye') {
    for (const s of [-1, 1]) {
      const x = cx + s * EX; g.strokeStyle = '#2a1a22'; g.lineWidth = 4.5; g.beginPath();
      g.moveTo(x - s * 16, EY - 8); g.quadraticCurveTo(x, EY - 18, x + s * 24, EY - 20);   // swept-up outer corner
      g.quadraticCurveTo(x + s * 20, EY + 16, x, EY + 15); g.quadraticCurveTo(x - s * 18, EY + 12, x - s * 16, EY - 8); g.stroke();
      g.fillStyle = 'rgba(200,230,255,0.12)'; g.fill();
    }
    line([[cx - EX + 16, EY - 6], [cx + EX - 16, EY - 6]], 3.5, '#2a1a22');
    for (const s of [-1, 1]) line([[cx + s * (EX + 22), EY - 14], [cx + s * (EX + 34), EY + 30], [cx + s * (EX + 40), EY + 80]], 2, '#c9a54a');  // glasses chain
  }
  else if (F.glasses === 'square') for (const s of [-1, 1]) { g.strokeStyle = F.glassColor || '#6b4a2a'; g.lineWidth = 4; g.beginPath(); g.roundRect(cx + s * EX - 20, EY - 16, 40, 30, 5); g.stroke(); if (s === 1) line([[cx - EX + 20, EY - 4], [cx + EX - 20, EY - 4]], 3, F.glassColor || '#6b4a2a'); }
  else if (F.glasses && F.glasses !== 'half') for (const s of [-1, 1]) { g.strokeStyle = F.glassColor || '#6b4a2a'; g.lineWidth = 3.5; g.beginPath(); g.arc(cx + s * EX, EY, 19, 0, 7); g.stroke(); if (s === 1) line([[cx - EX + 19, EY - 2], [cx + EX - 19, EY - 2]], 3, F.glassColor || '#6b4a2a'); }
  if (F.scar) { const x = cx - EX; line([[x - 6, EY - 34], [x + 4, EY - 14]], 4, '#8a3a32'); line([[x + 7, EY + 6], [x + 13, EY + 20]], 4, '#8a3a32'); for (const t of [0.3, 0.7]) { const ax = x - 6 + 10 * t, ay = EY - 34 + 20 * t; line([[ax - 5, ay + 2], [ax + 5, ay - 2]], 2.5, '#8a3a32'); } }
  if (F.bandage) { g.save(); g.translate(cx + 46, EY + 34); g.rotate(-0.5); g.fillStyle = '#f0c48e'; g.strokeStyle = '#b8875a'; g.lineWidth = 2.5; g.beginPath(); g.roundRect(-22, -8, 44, 16, 8); g.fill(); g.stroke(); g.fillStyle = '#e2a874'; g.fillRect(-7, -6, 14, 12); g.fillStyle = 'rgba(150,100,60,0.6)'; for (const dx of [-15, -11, 11, 15]) for (const dy of [-3, 3]) { g.beginPath(); g.arc(dx, dy, 1.2, 0, 7); g.fill(); } g.restore(); }
  if (kind === 'sad') fillE(cx + EX + 5, EY + 28, 4.5, 8, '#5ab4ff');
  if (kind === 'cry') for (const sd of [-1, 1]) {   // two tear streams running from the eyes down the cheeks
    g.strokeStyle = 'rgba(90,180,255,0.9)'; g.lineWidth = 7; g.beginPath(); g.moveTo(cx + sd * (EX - 2), EY + 8); g.quadraticCurveTo(cx + sd * (EX + 6), EY + 40, cx + sd * (EX + 2), EY + 70); g.stroke();
    fillE(cx + sd * (EX + 2), EY + 74, 5, 7, '#5ab4ff'); }
  if (kind === 'scared') { fillE(cx + 52, EY - 18, 4, 7, '#7cc8ff'); }
  // mouth
  let my = MY;
  if (F.mustache) {
    g.fillStyle = F.mustache;
    for (const s of [-1, 1]) { g.beginPath(); g.ellipse(cx + s * 14, MY - 4, 17, 9, s * -0.25, 0, 7); g.fill(); }
    g.beginPath(); g.ellipse(cx, MY - 7, 8, 7, 0, 0, 7); g.fill();
    if (F.mustacheLine) { g.strokeStyle = F.mustacheLine; g.lineWidth = 2; for (const s of [-1, 1]) { g.beginPath(); g.ellipse(cx + s * 14, MY - 4, 17, 9, s * -0.25, 0, 7); g.stroke(); } }
    my = MY + 12;
  }
  if (F.pencil) { line([[cx - 22, MY - 6], [cx - 4, MY - 10]], 3.5, F.pencil); line([[cx + 4, MY - 10], [cx + 22, MY - 6]], 3.5, F.pencil); arc(cx - 25, MY - 10, 4, 0.2, 1.2, 2.5, F.pencil); arc(cx + 25, MY - 10, 4, 1.8, 2.8, 2.5, F.pencil); my = MY + 4; }
  if (F.mSpace) my = MY + F.mSpace;   // room for a 3D mustache above the mouth
  const lip = F.lip || ink, lw = F.lip ? 4 : 4.5;
  const openMouth = (w, h) => {
    g.fillStyle = '#2a0f12'; g.beginPath(); g.moveTo(cx - w, my - 6); g.quadraticCurveTo(cx, my - 2, cx + w, my - 6); g.quadraticCurveTo(cx + w * 0.8, my + h, cx, my + h); g.quadraticCurveTo(cx - w * 0.8, my + h, cx - w, my - 6); g.fill();
    g.fillStyle = '#fff'; g.fillRect(cx - w * 0.68, my - 5, w * 1.36, 5);
    if (F.gap) { g.fillStyle = '#2a0f12'; g.fillRect(cx - 2, my - 5, 4, 5); }
    if (F.goldTooth) { g.fillStyle = '#f2c230'; g.fillRect(cx + w * 0.22, my - 5, w * 0.22, 5); }
    g.fillStyle = '#e06b7d'; g.beginPath(); g.ellipse(cx, my + h - 8, w * 0.45, 5, 0, 0, 7); g.fill();
    if (F.lipFill) { g.strokeStyle = F.lip; g.lineWidth = 3; g.stroke(); }
  };
  if (talk > 0) {   // lip sync: open / close with the voice
    if (talk === 1) { fillE(cx, my + 2, 10, 5, '#2a0f12'); if (F.lipFill) { g.strokeStyle = F.lip; g.lineWidth = 3; g.stroke(); } }
    else if (kind === 'shock' || kind === 'scared') { fillE(cx, my + 4, talk === 2 ? 10 : 12, talk === 2 ? 11 : 16, '#2a0f12'); if (F.lipFill) { g.strokeStyle = F.lip; g.lineWidth = 3; g.stroke(); } }   // startled talking: a round mouth
    else if (kind === 'sad' || kind === 'cry') {   // sad talking: an arch, corners down, never a grin
      const w = talk === 2 ? 13 : 16, h = talk === 2 ? 14 : 20; g.fillStyle = '#2a0f12'; g.beginPath(); g.moveTo(cx - w, my + h - 4); g.quadraticCurveTo(cx - w * 0.9, my - 7, cx, my - 7); g.quadraticCurveTo(cx + w * 0.9, my - 7, cx + w, my + h - 4); g.quadraticCurveTo(cx, my + h - 9, cx - w, my + h - 4); g.fill();
      if (F.lipFill) { g.strokeStyle = F.lip; g.lineWidth = 3; g.stroke(); }
    }
    else if (talk === 2) openMouth(15, 14);
    else openMouth(19, 22);
    return;
  }
  if (F.noSmile && (kind === 'smile' || kind === 'happy')) arc(cx, my + 22, 22, 1.3, 1.7, lw, lip);
  else if (F.grin && (kind === 'smile' || kind === 'happy')) {
    g.fillStyle = '#efe8d2'; g.strokeStyle = ink; g.lineWidth = 3.5; g.beginPath();
    g.moveTo(cx - 38, my - 10); g.quadraticCurveTo(cx, my + 22, cx + 38, my - 10); g.quadraticCurveTo(cx, my + 8, cx - 38, my - 10); g.fill(); g.stroke();
    g.lineWidth = 1.6; for (let k = -4; k <= 4; k++) { const tx = cx + k * 7.5; line([[tx, my + 2 - Math.abs(k) * 1.6], [tx, my + 10 - Math.abs(k) * 2.4]], 1.6); }
  }
  else if (smugK) { g.strokeStyle = lip; g.lineWidth = lw; g.beginPath(); g.moveTo(cx - 14, my + 2); g.quadraticCurveTo(cx + 6, my + 6, cx + 20, my - 8); g.stroke(); }
  else if (kind === 'smile') {
    if (F.toothy) {   // a wide D-shaped grin showing the top teeth
      g.fillStyle = '#2a0f12'; g.beginPath(); g.moveTo(cx - 26, my - 6); g.quadraticCurveTo(cx, my - 2, cx + 26, my - 6); g.quadraticCurveTo(cx + 20, my + 16, cx, my + 16); g.quadraticCurveTo(cx - 20, my + 16, cx - 26, my - 6); g.fill();
      g.fillStyle = '#fff'; g.beginPath(); g.moveTo(cx - 24, my - 5); g.quadraticCurveTo(cx, my - 1, cx + 24, my - 5); g.lineTo(cx + 21, my + 3); g.quadraticCurveTo(cx, my + 6, cx - 21, my + 3); g.fill();
      if (F.goldTooth) { g.fillStyle = '#f2c230'; g.fillRect(cx + 7, my - 3, 6, 6.5); }
    }
    else if (F.lipFill) { g.fillStyle = F.lip; g.beginPath(); g.moveTo(cx - 20, my - 2); g.quadraticCurveTo(cx, my + 16, cx + 20, my - 2); g.quadraticCurveTo(cx, my + 6, cx - 20, my - 2); g.fill(); }
    else if (F.gap) openMouth(16, 14);
    else arc(cx, my - 18, 20, 0.25, 0.75, lw, lip);
  } else if (kind === 'neutral' || kind === 'blink') line([[cx - 10, my + 1], [cx + 10, my - 1]], lw, lip);
  else if (kind === 'sad') arc(cx, my + 16, 15, 1.25, 1.75, lw, lip);
  else if (kind === 'serious') { g.strokeStyle = lip; g.lineWidth = lw * INK_W; g.beginPath(); g.moveTo(cx - 13, my + 2.4); g.quadraticCurveTo(cx, my - 0.6, cx + 13, my + 2.4); g.stroke(); }   // closed, level
  else if (kind === 'cry') { g.fillStyle = '#2a0f12'; g.beginPath(); g.moveTo(cx - 18, my + 12); g.quadraticCurveTo(cx, my - 6, cx + 18, my + 12); g.quadraticCurveTo(cx, my + 4, cx - 18, my + 12); g.fill(); }   // wobbly open sob
  else if (kind === 'happy') openMouth(22, 22);
  else if (kind === 'laugh') openMouth(25, 30);
  else if (kind === 'shock') fillE(cx, my + 6, 9, 13, '#2a0f12');
  else if (kind === 'scared') { line([[cx - 16, my + 4], [cx - 8, my - 1], [cx, my + 4], [cx + 8, my - 1], [cx + 16, my + 4]], 4, lip); }
  else if (kind === 'angry') arc(cx, my + 18, 16, 1.2, 1.8, lw + 1, lip);
  else if (kind === 'brace') { g.fillStyle = '#fff'; g.strokeStyle = ink; g.lineWidth = 3.5; g.beginPath(); g.rect(cx - 20, my - 7, 40, 14); g.fill(); g.stroke(); line([[cx - 20, my], [cx + 20, my]], 2, ink); for (const k of [-10, 0, 10]) line([[cx + k, my - 7], [cx + k, my + 7]], 2, ink); }   // teeth gritted
  else if (kind === 'confused') line([[cx - 14, my + 4], [cx - 5, my - 1], [cx + 4, my + 3], [cx + 14, my - 3]], lw, lip);   // a crooked, unsure mouth
  else if (kind === 'blank') fillE(cx, my + 2, 7, 4.5, '#2a0f12');   // mouth hanging a little open
  else if (kind === 'sleep') { fillE(cx, my + 2, 5, 4, '#2a0f12'); g.fillStyle = '#7cc8ff'; g.globalAlpha = 0.85; g.beginPath(); g.arc(cx + 18, my + 2, 7, 0, 7); g.fill(); g.globalAlpha = 1; }
}
