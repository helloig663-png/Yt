-- Config (ModuleScript in ReplicatedStorage.StoryShort)
-- The ONLY file you should need to edit by hand. Everything else is generated from story.json.

local Config = {}

-- Playback ---------------------------------------------------------------------------------
Config.AUTO_START_DELAY = nil -- seconds after spawning before auto-play; nil = wait for the P key
Config.PLAY_KEY = Enum.KeyCode.P -- start / restart the short
Config.SHOW_CAPTIONS = true -- false if you prefer to add captions in CapCut
Config.HIDE_CORE_GUI = true -- hides chat/leaderboard/backpack etc. for a clean recording
Config.CAMERA_SHAKE = 1.0 -- multiplier for the subtle handheld shake (0 = locked off)

-- Faces ------------------------------------------------------------------------------------
-- Upload roblox/faces/*.png as images (Asset Manager > Bulk Import) and paste each image ID,
-- e.g. classic_smile = "rbxassetid://1234567890". Keys are <faceStyle>_<expression>.
-- Empty = the default Roblox smile for that expression.
Config.FACE_IDS = {
	classic_smile = "", classic_neutral = "", classic_sad = "", classic_happy = "", classic_laugh = "",
	lashes_smile = "", lashes_happy = "", lashes_laugh = "", lashes_shock = "",
	mustache_smile = "",
	anime_smile = "", anime_laugh = "",
}

-- Clothing (the classic 2D shirts/pants in the reference shorts) ------------------------------
-- Upload roblox/clothing/<actor>_shirt.png and <actor>_pants.png as images and paste the image IDs.
-- With these set, the actors look like the preview; without them they wear plain body colours.
Config.CLOTHING = {
	me = { shirt = "", pants = "" },
	jake = { shirt = "", pants = "" },
	j1 = { shirt = "", pants = "" },
	j2 = { shirt = "", pants = "" },
	mia = { shirt = "", pants = "" },
	m1 = { shirt = "", pants = "" },
	m2 = { shirt = "", pants = "" },
	w1 = { shirt = "", pants = "" },
	w2 = { shirt = "", pants = "" },
	leo = { shirt = "", pants = "" },
}

-- Sound ------------------------------------------------------------------------------------
-- NARRATION_ID: upload your voiceover (read from SCRIPT.md, ~23 s, starts at 0.0) as Audio.
-- SOUND_IDS: SFX cue names used in story.json "sfx". roblox/sfx/*.mp3 are placeholder versions you
-- can upload, or pick nicer ones from the Creator Store (Toolbox > Audio).
Config.NARRATION_ID = ""
Config.MUSIC_ID = "" -- roblox/sfx/music_bed.mp3 or any calm piano track
Config.MUSIC_VOLUME = 0.25
Config.SOUND_IDS = {
	riser = "",
	whoosh = "",
	pop = "",
	sparkle = "",
	womp = "",
	ding = "",
	crash = "",
}
Config.SFX_VOLUME = 0.6

-- Outfits (optional) -----------------------------------------------------------------------
-- Real catalog items override CLOTHING and the built-in hair. Add entries keyed by actor id:
--   me   = { shirt = <shirt id>, pants = <pants id>, hair = "<hair id>,<hair id>", face = <face id> },
--   jake = { userId = <user id> }, -- copy a whole avatar (e.g. your alt account)
-- Copy the numbers from the catalog / profile page URLs.
Config.OUTFITS = {}

return Config
