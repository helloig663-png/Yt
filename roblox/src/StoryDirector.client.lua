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
		box = model:FindFirstChild("CarryBox"),
		gui = head:FindFirstChild("FriendCounter"),
		tracks = {},
		animOn = {},
		last = {},
	}
	a.neckC0 = a.neck and a.neck.C0
	a.rC0 = a.rShoulder and a.rShoulder.C0
	a.lC0 = a.lShoulder and a.lShoulder.C0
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

local function resolveLook(look, t)
	if look.actor then
		local x, z = T.actorState(tracks[look.actor], t)
		return Vector3.new(x, GROUND_Y + look.y, z)
	end
	return Vector3.new(look[1], look[2], look[3])
end

local dropped = Instance.new("Folder")
dropped.Name = "StoryDropped"
dropped.Parent = workspace

local function crossed(lastT, t, at)
	return lastT < at and at <= t
end

-- Per-frame evaluation -----------------------------------------------------------------------------
local function updateActors(t, lastT)
	for id, a in pairs(actors) do
		local tr = tracks[id]
		local x, z, yaw, walking, speed = T.actorState(tr, t)
		a.hrp.CFrame = CFrame.new(x, GROUND_Y + a.hipOffset, z) * CFrame.Angles(0, math.rad(yaw), 0)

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
		if a.neck and a.neckC0 then
			-- R6 Neck C0's local X axis points to the character's left, so +angle tips the head down
			a.neck.C0 = sad and (a.neckC0 * CFrame.Angles(math.rad(16), 0, 0)) or a.neckC0
		end

		-- carried prop: arms forward
		local carrying = T.carrying(tr, t)
		if a.box then
			a.box.Transparency = carrying and 0 or 1
		end
		if a.rShoulder and a.rC0 then
			-- R6 shoulders swing around their C0 Z axis (= the character's +X on the right, -X on the left)
			a.rShoulder.C0 = carrying and (a.rC0 * CFrame.Angles(0, 0, math.rad(80))) or a.rC0
			a.lShoulder.C0 = carrying and (a.lC0 * CFrame.Angles(0, 0, math.rad(-80))) or a.lC0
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
	updateCamera(t)
	updateCaptions(t)
	lastT = t
end)
