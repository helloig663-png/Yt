-- StoryDirector (LocalScript). The server clones this into your PlayerGui on Play.
-- It is the "Moon Animator" of this setup: every frame it evaluates story.json at time t and
--   * moves/turns every actor and plays Roblox's default R6 walk/idle/emote animations
--   * swaps faces, updates the friend counters (pop / up / crash effects), carries/drops props
--   * flies the camera through the shot list (eased moves, FOV, subtle handheld shake)
--   * draws the word-chunk captions and fires the SFX cues
-- Press P to play (and again to restart). Record the window with OBS at 1080x1920.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local StarterGui = game:GetService("StarterGui")
local SoundService = game:GetService("SoundService")

ReplicatedStorage:WaitForChild("StoryReady")
local pkg = ReplicatedStorage:WaitForChild("StoryShort")
local Story = require(pkg:WaitForChild("StoryData"))
local Config = require(pkg:WaitForChild("Config"))
local T = require(pkg:WaitForChild("Timeline"))
local MapBuilder = require(pkg:WaitForChild("MapBuilder"))
local okModels, ModelData = pcall(function()
	return require(pkg:WaitForChild("ModelData", 5))
end)
ModelData = okModels and ModelData or {}
local Lighting = game:GetService("Lighting")
local Debris = game:GetService("Debris")
local actorsFolder = workspace:WaitForChild("StoryActors")
local player = Players.LocalPlayer
local camera = workspace.CurrentCamera

-- Core GUI off -------------------------------------------------------------------------------
if Config.HIDE_CORE_GUI then
	task.spawn(function()
		for _ = 1, 20 do
			local ok = pcall(function()
				StarterGui:SetCoreGuiEnabled(Enum.CoreGuiType.All, false)
				StarterGui:SetCore("TopbarEnabled", false)
			end)
			if ok then
				break
			end
			task.wait(0.25)
		end
	end)
end

-- Default Roblox R6 animations (the classic Animate script's, owned by Roblox) -----------------
local ANIM_IDS = {
	idle = "rbxassetid://180435571",
	walk = "rbxassetid://180426354",
	wave = "rbxassetid://128777973",
	point = "rbxassetid://128853357",
	cheer = "rbxassetid://129423030",
	laugh = "rbxassetid://129423131",
}
-- story anim name -> tracks to play together
local ANIM_MAP = {
	wave = { "wave" },
	cheer = { "cheer" },
	laugh = { "laugh" },
	pointlaugh = { "laugh", "point" },
	sad = {},
}
local DEFAULT_FACE = "rbxasset://textures/face.png"
local GROUND_Y = 0.2

local tracks = T.buildTracks(Story)

-- Actor setup ----------------------------------------------------------------------------------
local actors = {}
for id in pairs(Story.actors) do
	local model = actorsFolder:WaitForChild(id, 20)
	if not model then
		warn("[StoryShort] missing actor", id)
		continue
	end
	local hum = model:WaitForChild("Humanoid")
	local animator = hum:WaitForChild("Animator")
	local hrp = model:WaitForChild("HumanoidRootPart")
	local head = model:WaitForChild("Head")
	local torso = model:WaitForChild("Torso") -- R6
	local a = {
		id = id,
		model = model,
		hrp = hrp,
		head = head,
		faceStyle = Story.actors[id].faceStyle or "classic",
		hipOffset = model:GetAttribute("GroundOffset") or 3,
		face = head:FindFirstChild("face"),
		neck = torso:FindFirstChild("Neck"),
		rShoulder = torso:FindFirstChild("Right Shoulder"),
		lShoulder = torso:FindFirstChild("Left Shoulder"),
		rHip = torso:FindFirstChild("Right Hip"),
		lHip = torso:FindFirstChild("Left Hip"),
		torso = torso,
		rArm = model:FindFirstChild("Right Arm"),
		lArm = model:FindFirstChild("Left Arm"),
		box = model:FindFirstChild("CarryBox"),
		gui = head:FindFirstChild("FriendCounter"),
		tracks = {},
		animOn = {},
		last = {},
	}
	a.neckC0 = a.neck and a.neck.C0
	a.rC0 = a.rShoulder and a.rShoulder.C0
	a.lC0 = a.lShoulder and a.lShoulder.C0
	a.rHC0 = a.rHip and a.rHip.C0
	a.lHC0 = a.lHip and a.lHip.C0
	if a.gui then
		a.holder = a.gui.Holder
		a.scale = a.holder:FindFirstChildOfClass("UIScale")
		a.label = a.holder.Number
		a.icon = a.holder.Icon
		a.sparkles = head:FindFirstChild("SparkleAttachment") and head.SparkleAttachment:FindFirstChild("Sparkles")
	end
	for name, assetId in pairs(ANIM_IDS) do
		local anim = Instance.new("Animation")
		anim.AnimationId = assetId
		local ok, track = pcall(function()
			return animator:LoadAnimation(anim)
		end)
		if ok then
			track.Looped = true
			if name == "idle" then
				track.Priority = Enum.AnimationPriority.Idle
			elseif name == "walk" then
				track.Priority = Enum.AnimationPriority.Movement
			elseif name == "point" then
				track.Priority = Enum.AnimationPriority.Action2
			else
				track.Priority = Enum.AnimationPriority.Action
			end
			a.tracks[name] = track
		end
	end
	if a.tracks.idle then
		a.tracks.idle:Play(0)
		a.tracks.idle.TimePosition = math.random() * 2
	end
	actors[id] = a
end

-- Captions ---------------------------------------------------------------------------------------
local gui = Instance.new("ScreenGui")
gui.Name = "StoryCaptions"
gui.IgnoreGuiInset = true
gui.ResetOnSpawn = false
gui.DisplayOrder = 10
gui.Parent = player:WaitForChild("PlayerGui")

local CAPTION_Y = 0.68 -- matches the reference shorts (one word, ~68% down)
local function captionLabel(name, z)
	local l = Instance.new("TextLabel")
	l.Name = name
	l.BackgroundTransparency = 1
	l.AnchorPoint = Vector2.new(0.5, 0.5)
	l.Position = UDim2.fromScale(0.5, CAPTION_Y)
	l.Size = UDim2.fromScale(0.9, 0.1)
	l.FontFace = Font.new("rbxasset://fonts/families/SourceSansPro.json", Enum.FontWeight.Heavy)
	l.TextColor3 = Color3.new(1, 1, 1)
	l.RichText = true
	l.TextWrapped = false
	l.ZIndex = z
	l.Text = ""
	l.Parent = gui
	local sc = Instance.new("UIScale")
	sc.Parent = l
	return l, sc
end
local capShadow, capShadowScale = captionLabel("Shadow", 1)
capShadow.TextColor3 = Color3.new(0, 0, 0)
capShadow.TextTransparency = 0.3
local capShadowStroke = Instance.new("UIStroke")
capShadowStroke.Color = Color3.new(0, 0, 0)
capShadowStroke.Transparency = 0.3
capShadowStroke.LineJoinMode = Enum.LineJoinMode.Round
capShadowStroke.Parent = capShadow
capShadow.RichText = false
local capLabel, capScale = captionLabel("Caption", 2)
local capStroke = Instance.new("UIStroke")
capStroke.Color = Color3.new(0, 0, 0)
capStroke.LineJoinMode = Enum.LineJoinMode.Round
capStroke.Parent = capLabel

local hint = Instance.new("TextLabel")
hint.BackgroundTransparency = 0.4
hint.BackgroundColor3 = Color3.new(0, 0, 0)
hint.TextColor3 = Color3.new(1, 1, 1)
hint.Font = Enum.Font.SourceSansBold
hint.TextScaled = true
hint.Size = UDim2.fromScale(0.6, 0.035)
hint.AnchorPoint = Vector2.new(0.5, 0)
hint.Position = UDim2.fromScale(0.5, 0.02)
hint.Text = "Press P to play  -  " .. (Story.title or "")
hint.Parent = gui

-- Sounds -----------------------------------------------------------------------------------------
local soundFolder = Instance.new("Folder")
soundFolder.Name = "StorySounds"
soundFolder.Parent = SoundService
local function makeSound(id, vol)
	if not id or id == "" then
		return nil
	end
	local s = Instance.new("Sound")
	s.SoundId = id
	s.Volume = vol
	s.Parent = soundFolder
	return s
end
local narration = makeSound(Config.NARRATION_ID, 1)
local music = makeSound(Config.MUSIC_ID, Config.MUSIC_VOLUME)
local sfxTemplates = {}
for name, id in pairs(Config.SOUND_IDS) do
	sfxTemplates[name] = makeSound(id, Config.SFX_VOLUME)
end

-- Helpers ----------------------------------------------------------------------------------------
local NUM_COLORS = {
	white = Color3.new(1, 1, 1),
	red = Color3.fromRGB(255, 74, 74),
	green = Color3.fromRGB(89, 255, 122),
	yellow = Color3.fromRGB(255, 225, 74),
}

local function wobble(t, s)
	return math.sin(t * 13.1 + s) * 0.5 + math.sin(t * 7.3 + s * 2.1) * 0.35 + math.sin(t * 23.7 + s * 0.7) * 0.15
end

local dropped = Instance.new("Folder")
dropped.Name = "StoryDropped"
dropped.Parent = workspace

local function crossed(lastT, t, at)
	return lastT < at and at <= t
end

local props = {}
local function resolveLook(look, t)
	if look.prop and props[look.prop] then
		return props[look.prop].rootCF.Position + Vector3.new(0, look.y or 0, 0)
	end
	if look.actor then
		local a = actors[look.actor]
		if a then
			return a.hrp.Position + Vector3.new(0, look.y - a.hipOffset, 0)
		end
		local x, z = T.actorState(tracks[look.actor], t)
		return Vector3.new(x, GROUND_Y + look.y, z)
	end
	return Vector3.new(look[1], look[2], look[3])
end

-- Props (shared/models.json, embedded as ModelData) ------------------------------------------------
local propFolder = Instance.new("Folder")
propFolder.Name = "StoryProps"
propFolder.Parent = workspace
for id, pd in pairs(Story.props or {}) do
	local parts = ModelData[pd.model]
	if not parts then
		warn("[StoryShort] missing model", pd.model)
		continue
	end
	local P = { def = pd, parts = {}, evs = {}, scale = -1, rootCF = CFrame.new() }
	local m = Instance.new("Model")
	m.Name = id
	for _, p in ipairs(parts) do
		local color = p.c and (pd.colors or {})[p.c] or nil
		local part = MapBuilder.makePart(p, color)
		local entry = {
			part = part,
			pos = part.Position, -- makePart already placed it in model space (incl. Egg clipping tweaks)
			rot = part.CFrame.Rotation,
			size = part.Size,
			transp = p.transp or 0,
			side = p.tag == "wingL" and -1 or (p.tag == "wingR" and 1 or 0),
			pivot = p.pivot and Vector3.new(p.pivot[1], p.pivot[2], p.pivot[3]) or Vector3.zero,
		}
		if p.tag == "light" then
			local spot = Instance.new("SpotLight")
			spot.Face = Enum.NormalId.Front
			spot.Brightness = 6
			spot.Range = 45
			spot.Angle = 50
			spot.Shadows = true
			spot.Color = Color3.fromRGB(255, 241, 200)
			spot.Parent = part
		end
		part.Parent = m
		table.insert(P.parts, entry)
	end
	m.Parent = propFolder
	for _, e in ipairs(Story.actions) do
		if e.prop == id then
			table.insert(P.evs, e)
		end
	end
	table.sort(P.evs, function(x, y)
		return x.t < y.t
	end)
	props[id] = P
end

local function boneCF(a, bone)
	if bone == "back" then
		return a.torso.CFrame * CFrame.new(0, 0, 0.5)
	elseif bone == "chest" then
		return a.torso.CFrame * CFrame.new(0, 0.2, -0.5)
	elseif bone == "rhand" and a.rArm then
		return a.rArm.CFrame * CFrame.new(0, -1.1, 0)
	elseif bone == "lhand" and a.lArm then
		return a.lArm.CFrame * CFrame.new(0, -1.1, 0)
	elseif bone == "head" then
		return a.head.CFrame
	elseif bone == "root" then
		return a.hrp.CFrame * CFrame.new(0, -a.hipOffset, 0)
	end
	return a.torso.CFrame
end

local function updateProps(t)
	for _, P in pairs(props) do
		local st = T.propState(P.def, P.evs, t)
		local d = P.def
		local hov = d.hover and math.sin(t * (d.hover.freq or 2) + (d.hover.phase or 0)) * (d.hover.amp or 0.3) or 0
		local base
		if st.attach and actors[st.attach.actor] then
			local o, r = st.attach.offset, st.attach.rot
			base = boneCF(actors[st.attach.actor], st.attach.bone) * CFrame.new(o[1], o[2], o[3])
				* CFrame.Angles(math.rad(r[1]), math.rad(r[2]), math.rad(r[3]))
		else
			base = CFrame.new(st.pos[1], st.pos[2], st.pos[3])
		end
		local root = base * CFrame.Angles(0, math.rad(st.yaw), 0) * CFrame.new(0, hov, 0)
			* CFrame.Angles(math.rad(st.pitch or 0), 0, math.rad(st.roll or 0))
		P.rootCF = root
		local sc = st.scale
		local flap = d.flap and math.sin(t * (d.flap.freq or 6)) * (d.flap.amp or 0.5) or 0
		for _, e in ipairs(P.parts) do
			if P.scale ~= sc then
				e.part.Size = e.size * sc
			end
			local cf = CFrame.new(e.pos * sc) * e.rot
			if e.side ~= 0 and flap ~= 0 then
				local pv = e.pivot * sc
				cf = CFrame.new(pv) * CFrame.Angles(0, 0, e.side * flap) * CFrame.new(-pv) * cf
			end
			e.part.CFrame = root * cf
			e.part.Transparency = st.visible and e.transp or 1
			local sl = e.part:FindFirstChildOfClass("SpotLight")
			if sl then
				sl.Enabled = st.visible
			end
		end
		P.scale = sc
	end
end

-- Lighting presets ({a:"light", preset, d}) ----------------------------------------------------------
local PRESETS = {
	day = { clock = (Story.lighting and Story.lighting.clockTime) or 16.4, bright = 3, amb = Color3.fromRGB(110, 110, 120), out = Color3.fromRGB(140, 140, 150), fogEnd = 900, fog = Color3.fromRGB(200, 205, 210), lamps = 0 },
	dusk = { clock = 18.3, bright = 2, amb = Color3.fromRGB(110, 90, 110), out = Color3.fromRGB(130, 100, 120), fogEnd = 600, fog = Color3.fromRGB(120, 90, 110), lamps = 1 },
	night = { clock = 0.5, bright = 1.2, amb = Color3.fromRGB(70, 80, 120), out = Color3.fromRGB(95, 105, 150), fogEnd = 320, fog = Color3.fromRGB(16, 18, 36), lamps = 1 },
}
local lightKeys = {}
for _, e in ipairs(Story.actions) do
	if e.a == "light" then
		table.insert(lightKeys, e)
	end
end
table.sort(lightKeys, function(x, y)
	return x.t < y.t
end)
local nightLights = {}
local mapModel = workspace:FindFirstChild("StoryMap")
if mapModel then
	for _, d in ipairs(mapModel:GetDescendants()) do
		if d:IsA("PointLight") and d.Name == "NightLight" then
			table.insert(nightLights, d)
		end
	end
end
local function updateLighting(t)
	if #lightKeys == 0 then
		return
	end
	local cur = PRESETS[(Story.lighting and Story.lighting.preset) or "day"]
	local prev, u = cur, 1
	for _, k in ipairs(lightKeys) do
		if k.t <= t then
			prev, cur = cur, PRESETS[k.preset]
			u = T.clamp01((t - k.t) / (k.d or 0.01))
		end
	end
	local function L(a, b)
		return a + (b - a) * u
	end
	-- ClockTime wraps at 24: go the short way round
	local c0, c1 = prev.clock, cur.clock
	if c1 - c0 > 12 then
		c0 += 24
	elseif c0 - c1 > 12 then
		c1 += 24
	end
	Lighting.ClockTime = L(c0, c1) % 24
	Lighting.Brightness = L(prev.bright, cur.bright)
	Lighting.Ambient = prev.amb:Lerp(cur.amb, u)
	Lighting.OutdoorAmbient = prev.out:Lerp(cur.out, u)
	local atmo = Lighting:FindFirstChildOfClass("Atmosphere")
	if atmo then
		atmo.Color = prev.fog:Lerp(cur.fog, u)
	end
	local lampsOn = L(prev.lamps, cur.lamps) > 0.5
	for _, l in ipairs(nightLights) do
		l.Enabled = lampsOn
	end
end

-- Particle effects ({a:"fx", kind:"fire"|"shards"|"sparkle"|"smoke", at, dir, d, n}) ----------------
local fxKeys = {}
for _, e in ipairs(Story.actions) do
	if e.a == "fx" then
		table.insert(fxKeys, e)
	end
end
local FX = {
	fire = { color = ColorSequence.new({ ColorSequenceKeypoint.new(0, Color3.fromRGB(255, 240, 140)), ColorSequenceKeypoint.new(0.5, Color3.fromRGB(255, 140, 40)), ColorSequenceKeypoint.new(1, Color3.fromRGB(200, 40, 20)) }), size = 2.5, speed = 22, life = 0.5, light = 1, spread = 18, rate = 90 },
	smoke = { color = ColorSequence.new(Color3.fromRGB(120, 120, 126)), size = 2.2, speed = 3, life = 1.2, light = 0, spread = 40, rate = 30 },
	shards = { color = ColorSequence.new(Color3.fromRGB(250, 244, 220)), size = 0.3, speed = 9, life = 0.9, light = 0, spread = 180, burst = 30, accel = Vector3.new(0, -30, 0) },
	sparkle = { color = ColorSequence.new(Color3.fromRGB(255, 240, 120)), size = 0.5, speed = 4, life = 1, light = 1, spread = 180, burst = 24 },
}
local function fxOrigin(e)
	if e.at.prop and props[e.at.prop] then
		local l = e.at["local"] or { 0, 0, 0 }
		return (props[e.at.prop].rootCF * CFrame.new(l[1], l[2], l[3])).Position
	elseif e.at.actor and actors[e.at.actor] then
		local a = actors[e.at.actor]
		return a.hrp.Position + Vector3.new(0, (e.at.y or 3) - a.hipOffset, 0)
	end
	return Vector3.new(e.at[1], e.at[2], e.at[3])
end
local function fireFx(t, lastT)
	for _, e in ipairs(fxKeys) do
		if crossed(lastT, t, e.t) then
			local k = FX[e.kind] or FX.sparkle
			local o = fxOrigin(e)
			local dir = e.dir and Vector3.new(e.dir[1], e.dir[2], e.dir[3]).Unit or Vector3.new(0, 1, 0)
			local holder = Instance.new("Part")
			holder.Anchored, holder.CanCollide, holder.Transparency, holder.Size = true, false, 1, Vector3.one * 0.2
			holder.CFrame = CFrame.lookAt(o, o + dir) * CFrame.Angles(math.rad(-90), 0, 0) -- emitter +Y along dir
			local pe = Instance.new("ParticleEmitter")
			pe.Color = k.color
			pe.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, k.size * 0.4 * (e.size or 1)), NumberSequenceKeypoint.new(1, k.size * (e.size or 1)) })
			pe.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0), NumberSequenceKeypoint.new(1, 1) })
			pe.Lifetime = NumberRange.new(k.life * 0.7, k.life)
			pe.Speed = NumberRange.new(k.speed * 0.8, k.speed)
			pe.SpreadAngle = Vector2.new(k.spread, k.spread)
			pe.LightEmission = k.light
			pe.Acceleration = k.accel or Vector3.zero
			pe.Rate = 0
			pe.Parent = holder
			holder.Parent = dropped
			if k.burst then
				pe:Emit(e.n or k.burst)
			else
				pe.Rate = k.rate
				task.delay(e.d or 0.8, function()
					pe.Enabled = false
				end)
			end
			Debris:AddItem(holder, (e.d or 1) + 3)
		end
	end
end


-- Per-frame evaluation -----------------------------------------------------------------------------
local function updateActors(t, lastT)
	for id, a in pairs(actors) do
		local tr = tracks[id]
		local x, z, yaw, walking, speed, h = T.actorState(tr, t)
		-- custom poses (Timeline.POSES), blended in/out over 0.15 s like the preview
		local pose = { rSx = 0, rSz = 0, lSx = 0, lSz = 0, rHx = 0, lHx = 0, neckX = 0, neckY = 0, leanX = 0, twist = 0 }
		if T.carrying(tr, t) then
			for k, v in pairs(T.POSES.carry()) do
				pose[k] = v
			end
		end
		for _, an in ipairs(tr.anims) do
			local f = T.POSES[an.name]
			if f and t >= an.t0 and t < an.t1 + 0.2 then
				local lt = t - an.t0
				local w = t < an.t1 and T.clamp01(lt / 0.15) or T.clamp01(1 - (t - an.t1) / 0.2)
				for k, v in pairs(f(lt)) do
					if pose[k] ~= nil and not (walking and (k == "rHx" or k == "lHx")) then
						pose[k] = T.lerp(pose[k], v, w)
					end
				end
			end
		end
		if walking and speed > 9 then
			pose.leanX -= 0.22 * T.clamp01((speed - 9) / 6)
		end
		a.hrp.CFrame = CFrame.new(x, GROUND_Y + a.hipOffset + h, z) * CFrame.Angles(0, math.rad(yaw), 0)
			* CFrame.Angles(pose.leanX, pose.twist, 0)
		a.pose = pose

		local walk = a.tracks.walk
		if walk then
			if walking and not walk.IsPlaying then
				walk:Play(0.15)
			elseif not walking and walk.IsPlaying then
				walk:Stop(0.15)
			end
			if walking then
				walk:AdjustSpeed(math.max(0.3, speed / 10))
			end
		end

		-- emotes / overlay animations
		local sad = false
		for i, an in ipairs(tr.anims) do
			local active = t >= an.t0 and t < an.t1
			if an.name == "sad" and active then
				sad = true
			end
			if active ~= (a.animOn[i] == true) then
				for _, name in ipairs(ANIM_MAP[an.name] or { an.name }) do
					local track = a.tracks[name]
					if track then
						if active then
							track:Play(0.15)
						else
							track:Stop(0.2)
						end
					end
				end
				a.animOn[i] = active
			end
		end
		local _ = sad
		-- apply the pose through the Motor6D C0s (R6): shoulder/hip C0 local Z = the character's +X on the
		-- right (-X on the left), local X = the character's -Z on the right (+Z on the left).
		-- R6 Neck C0's local X points to the character's left, so +angle tips the head DOWN (preview +neckX = back).
		local p = a.pose
		if a.neck and a.neckC0 then
			a.neck.C0 = a.neckC0 * CFrame.Angles(-p.neckX, 0, p.neckY)
		end
		if a.rShoulder and a.rC0 then
			a.rShoulder.C0 = a.rC0 * CFrame.Angles(-p.rSz, 0, p.rSx)
			a.lShoulder.C0 = a.lC0 * CFrame.Angles(p.lSz, 0, -p.lSx)
		end
		if a.rHip and a.rHC0 then
			a.rHip.C0 = a.rHC0 * CFrame.Angles(0, 0, p.rHx)
			a.lHip.C0 = a.lHC0 * CFrame.Angles(0, 0, -p.lHx)
		end
		local carrying = T.carrying(tr, t)
		if a.box then
			a.box.Transparency = carrying and 0 or 1
		end
		for _, p in ipairs(tr.props) do
			if p.drop and crossed(lastT, t, p.t) and a.box then
				local b = a.box:Clone()
				for _, c in ipairs(b:GetChildren()) do
					c:Destroy()
				end
				b.Anchored = true
				b.Transparency = 0
				local look = a.hrp.CFrame.LookVector
				local pos = Vector3.new(x, GROUND_Y + 0.75, z) + look * 1.6 + Vector3.new(0.9, 0, 0.8)
				b.CFrame = CFrame.new(pos) * CFrame.Angles(0, 0.4, 0)
				b.Parent = dropped
			end
		end

		-- face
		local f = T.stepAt(tr.faces, t).face
		if a.face and a.last.face ~= f then
			local id2 = Config.FACE_IDS[a.faceStyle .. "_" .. f]
			a.face.Texture = (id2 and id2 ~= "") and id2 or DEFAULT_FACE
			a.last.face = f
		end

		-- friend counter
		if a.label then
			local n, ni = T.stepAt(tr.nums, t)
			local nt = t - n.t
			local shown, color, scale = n.value, n.color, 1
			if a.gui then
				a.gui.Enabled = n.value ~= nil -- stories without counters
			end
			if n.fx == "pop" and nt < 0.35 then
				scale = 1 + 0.6 * (1 - T.EASE.out(nt / 0.35))
			elseif n.fx == "up" then
				if nt < 0.12 then
					shown, color, scale = 0, "red", 1 + nt * 2
				else
					scale = 1 + 0.7 * (1 - T.EASE.out(T.clamp01((nt - 0.12) / 0.4)))
				end
			elseif n.fx == "crash" then
				local prev = tr.nums[ni - 1].value
				local u = T.clamp01(nt / 0.55)
				shown = math.round(T.lerp(prev, n.value, T.EASE["in"](u)))
				if u < 1 then
					color = (math.floor(nt * 20) % 2 == 1) and "red" or "white"
					scale = 1.1
				else
					color = "red"
					scale = 1 + 0.35 * (1 - T.EASE.out(T.clamp01((nt - 0.55) / 0.3)))
				end
			end
			if (n.fx == "up" or (n.fx == "pop" and n.value > 0)) and crossed(lastT, t, n.t) and a.sparkles then
				a.sparkles:Emit(n.fx == "up" and 24 or 12)
			end
			a.label.Text = tostring(shown)
			local c = NUM_COLORS[color] or NUM_COLORS.white
			a.label.TextColor3 = c
			for _, part in ipairs({ a.icon.Head, a.icon.Body }) do
				part.BackgroundColor3 = c
			end
			a.scale.Scale = scale
			local h = a.gui.AbsoluteSize.Y
			if h > 0 then
				a.label.TextSize = math.floor(h * 0.78)
				a.label.Stroke.Thickness = math.max(1, h * 0.07)
				a.icon.Head.Stroke.Thickness = math.max(1, h * 0.045)
				a.icon.Body.Stroke.Thickness = math.max(1, h * 0.045)
			end
		end
	end
	-- riders sit on their host (e.g. a kid carried in someone's arms)
	for id, a in pairs(actors) do
		local r = T.riding(tracks[id], t)
		if r and actors[r.on] then
			local o = r.offset
			a.hrp.CFrame = actors[r.on].hrp.CFrame * CFrame.new(o[1], o[2], o[3]) * CFrame.Angles(0, math.rad(r.yaw or 0), 0)
		end
	end
end

local function updateCamera(t)
	local shot = Story.shots[1]
	for _, s in ipairs(Story.shots) do
		if s.t <= t then
			shot = s
		end
	end
	local ease = T.EASE[shot.ease] or T.EASE.inout
	local u = ease(T.clamp01((t - shot.t) / shot.d))
	local p0 = Vector3.new(shot.from.pos[1], shot.from.pos[2], shot.from.pos[3])
	local p1 = Vector3.new(shot.to.pos[1], shot.to.pos[2], shot.to.pos[3])
	local pos = p0:Lerp(p1, u)
	local look = resolveLook(shot.from.look, t):Lerp(resolveLook(shot.to.look, t), u)
	local sh = (shot.shake or 0.012) * Config.CAMERA_SHAKE
	pos += Vector3.new(wobble(t, 1) * sh, wobble(t, 2) * sh, 0)
	look += Vector3.new(wobble(t, 3) * sh * 0.5, wobble(t, 4) * sh * 0.5, 0)
	camera.CameraType = Enum.CameraType.Scriptable
	camera.FieldOfView = T.lerp(shot.fov[1], shot.fov[2], u)
	camera.CFrame = CFrame.lookAt(pos, look)
end

local lastCaption = nil
local function updateCaptions(t)
	if not Config.SHOW_CAPTIONS then
		capLabel.Visible, capShadow.Visible = false, false
		return
	end
	local cap = T.stepAt(Story.captions, t)
	if cap.t > t then
		cap = nil
	end
	if cap ~= lastCaption then
		local rich, plain = "", ""
		if cap and cap.text ~= "" then
			rich, plain = T.captionRich(cap.text)
		end
		capLabel.Text = rich
		capShadow.Text = plain
		lastCaption = cap
	end
	local vh = camera.ViewportSize.Y
	local size = math.floor(vh * 0.0437) -- 84 px on a 1920 px tall frame
	capLabel.TextSize = size
	capShadow.TextSize = size
	capStroke.Thickness = math.max(1, size * 0.055)
	capShadowStroke.Thickness = math.max(1, size * 0.055)
	capShadow.Position = UDim2.new(0.5, size * 0.036, CAPTION_Y, size * 0.071)
	local age = cap and (t - cap.t) or 1
	local pop = age < 0.08 and (1.1 - 0.1 * T.EASE.out(age / 0.08)) or 1
	capScale.Scale = pop
	capShadowScale.Scale = pop
end

local function fireSounds(t, lastT)
	for _, e in ipairs(Story.sfx or {}) do
		if crossed(lastT, t, e.t) then
			local tmpl = sfxTemplates[e.name]
			if tmpl then
				local s = tmpl:Clone()
				s.Parent = soundFolder
				s:Play()
				s.Ended:Once(function()
					s:Destroy()
				end)
			end
		end
	end
end

-- Transport ----------------------------------------------------------------------------------------
local playing = false
local finished = false
local startClock = 0
local lastT = -1

local function reset()
	for _, a in pairs(actors) do
		for name, track in pairs(a.tracks) do
			if name ~= "idle" then
				track:Stop(0)
			end
		end
		a.animOn = {}
		a.last = {}
	end
	dropped:ClearAllChildren()
	lastCaption = nil
	lastT = -1
end

local function play()
	reset()
	hint.Visible = false
	playing = true
	finished = false
	startClock = os.clock()
	for _, s in ipairs({ narration, music }) do
		if s then
			s.TimePosition = 0
			s:Play()
		end
	end
end

UserInputService.InputBegan:Connect(function(input, processed)
	if not processed and input.KeyCode == Config.PLAY_KEY then
		play()
	end
end)

if Config.AUTO_START_DELAY then
	task.delay(Config.AUTO_START_DELAY, play)
end

print(string.format("[StoryShort] '%s' ready (%.1fs, %d shots). Press P to play.", Story.title, Story.duration, #Story.shots))
print("[StoryShort] Tip: Test > Device > add a custom 1080x1920 device so the framing matches the preview.")
for id, a in pairs(actors) do
	local key = a.faceStyle .. "_smile"
	if Config.FACE_IDS[key] == nil then
		warn("[StoryShort] no FACE_IDS entry for", key, "(actor " .. id .. ") - using the default face")
	end
end

RunService.RenderStepped:Connect(function()
	local t = 0
	if playing then
		t = math.min(os.clock() - startClock, Story.duration)
		fireSounds(t, lastT)
		if t >= Story.duration then
			playing = false
			finished = true
		end
	elseif finished then
		t = Story.duration -- hold the last frame
	end
	updateActors(t, lastT)
	updateProps(t)
	updateLighting(t)
	if playing then
		fireFx(t, lastT)
	end
	updateCamera(t)
	updateCaptions(t)
	lastT = t
end)
