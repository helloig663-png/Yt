-- ActorBuilder (ModuleScript in ReplicatedStorage.StoryShort) - SERVER ONLY
-- Builds a blocky R15 character for each actor in story.json:
--   * body colours = shirt / pants / skin / shoes (looks dressed with zero catalog IDs)
--   * optional real catalog clothing / hair / a whole avatar (Config.lua)
--   * blocky hair from shared/hair.json welded to the Head
--   * the friend-counter BillboardGui and a hidden carry box
local Players = game:GetService("Players")

local ActorBuilder = {}

local function c3(t)
	return Color3.fromRGB(t[1], t[2], t[3])
end

local function weldTo(part, target)
	local w = Instance.new("WeldConstraint")
	w.Part0 = target
	w.Part1 = part
	w.Parent = part
end

local function makeNumberGui(head)
	local bb = Instance.new("BillboardGui")
	bb.Name = "FriendCounter"
	bb.Adornee = head
	bb.Size = UDim2.fromScale(2.6, 0.975) -- studs
	bb.StudsOffsetWorldSpace = Vector3.new(0, 2.3, 0)
	bb.LightInfluence = 0
	bb.AlwaysOnTop = false
	bb.MaxDistance = 1000

	local holder = Instance.new("Frame")
	holder.Name = "Holder"
	holder.BackgroundTransparency = 1
	holder.AnchorPoint = Vector2.new(0.5, 0.5)
	holder.Position = UDim2.fromScale(0.5, 0.5)
	holder.Size = UDim2.fromScale(1, 1)
	holder.Parent = bb
	local scale = Instance.new("UIScale")
	scale.Parent = holder

	local layout = Instance.new("UIListLayout")
	layout.FillDirection = Enum.FillDirection.Horizontal
	layout.HorizontalAlignment = Enum.HorizontalAlignment.Center
	layout.VerticalAlignment = Enum.VerticalAlignment.Center
	layout.Padding = UDim.new(0.02, 0)
	layout.Parent = holder

	-- little person icon (two rounded frames with a stroke)
	local icon = Instance.new("Frame")
	icon.Name = "Icon"
	icon.BackgroundTransparency = 1
	icon.Size = UDim2.fromScale(0.2, 0.8)
	icon.LayoutOrder = 1
	icon.Parent = holder
	local headDot = Instance.new("Frame")
	headDot.Name = "Head"
	headDot.AnchorPoint = Vector2.new(0.5, 0)
	headDot.Position = UDim2.fromScale(0.5, 0.05)
	headDot.Size = UDim2.fromScale(0.5, 0.36)
	headDot.Parent = icon
	Instance.new("UICorner", headDot).CornerRadius = UDim.new(1, 0)
	local bodyDot = Instance.new("Frame")
	bodyDot.Name = "Body"
	bodyDot.AnchorPoint = Vector2.new(0.5, 1)
	bodyDot.Position = UDim2.fromScale(0.5, 0.95)
	bodyDot.Size = UDim2.fromScale(0.95, 0.4)
	bodyDot.Parent = icon
	Instance.new("UICorner", bodyDot).CornerRadius = UDim.new(0.5, 0)
	for _, f in ipairs({ headDot, bodyDot }) do
		f.BorderSizePixel = 0
		local s = Instance.new("UIStroke")
		s.Name = "Stroke"
		s.Color = Color3.new(0, 0, 0)
		s.Thickness = 3
		s.Parent = f
	end

	local label = Instance.new("TextLabel")
	label.Name = "Number"
	label.BackgroundTransparency = 1
	label.AutomaticSize = Enum.AutomaticSize.X
	label.Size = UDim2.fromScale(0, 1)
	label.Font = Enum.Font.FredokaOne
	label.TextScaled = false
	label.TextSize = 40
	label.TextColor3 = Color3.new(1, 1, 1)
	label.Text = "0"
	label.LayoutOrder = 2
	label.Parent = holder
	local stroke = Instance.new("UIStroke")
	stroke.Name = "Stroke"
	stroke.Color = Color3.new(0, 0, 0)
	stroke.Thickness = 4
	stroke.LineJoinMode = Enum.LineJoinMode.Round
	stroke.Parent = label

	local att = Instance.new("Attachment")
	att.Name = "SparkleAttachment"
	att.Position = Vector3.new(0, 2.3, 0)
	att.Parent = head
	local pe = Instance.new("ParticleEmitter")
	pe.Name = "Sparkles"
	pe.Texture = "rbxasset://textures/particles/sparkles_main.dds"
	pe.Rate = 0
	pe.Lifetime = NumberRange.new(0.4, 0.8)
	pe.Speed = NumberRange.new(4, 8)
	pe.SpreadAngle = Vector2.new(180, 180)
	pe.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.5), NumberSequenceKeypoint.new(1, 0) })
	pe.LightEmission = 1
	pe.Color = ColorSequence.new(Color3.fromRGB(255, 242, 122), Color3.fromRGB(125, 255, 154))
	pe.Parent = att

	bb.Parent = head
	return bb
end

function ActorBuilder.build(id, spec, hairStyles, cfg)
	local outfit = (cfg and cfg.OUTFITS and cfg.OUTFITS[id]) or {}
	local desc
	if outfit.userId and outfit.userId > 0 then
		local ok, d = pcall(function()
			return Players:GetHumanoidDescriptionFromUserId(outfit.userId)
		end)
		if ok then
			desc = d
		end
	end
	if not desc then
		desc = Instance.new("HumanoidDescription")
		desc.HeadColor = c3(spec.skin)
		desc.TorsoColor = c3(spec.shirt)
		desc.LeftArmColor = c3(spec.shirt)
		desc.RightArmColor = c3(spec.shirt)
		desc.LeftLegColor = c3(spec.pants)
		desc.RightLegColor = c3(spec.pants)
		desc.Shirt = outfit.shirt or 0
		desc.Pants = outfit.pants or 0
		desc.HairAccessory = outfit.hair or ""
		desc.HatAccessory = outfit.hat or ""
		desc.Face = outfit.face or 0
	end

	local model = Players:CreateHumanoidModelFromDescription(desc, Enum.HumanoidRigType.R15)
	model.Name = id
	for _, s in ipairs(model:GetDescendants()) do
		if s:IsA("LocalScript") or s:IsA("Script") then
			s:Destroy() -- the Director drives every animation itself
		end
	end
	local hum = model:FindFirstChildOfClass("Humanoid")
	hum.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None
	hum.HealthDisplayType = Enum.HumanoidHealthDisplayType.AlwaysOff
	hum.NameDisplayDistance = 0
	if not hum:FindFirstChildOfClass("Animator") then
		Instance.new("Animator").Parent = hum
	end
	local hrp = model:WaitForChild("HumanoidRootPart")
	hrp.Anchored = true

	local usingRealAvatar = outfit.userId and outfit.userId > 0
	if not usingRealAvatar then
		-- per-part colours so short sleeves / hands / shoes read like the preview
		local skin, shirt, pants, shoes = c3(spec.skin), c3(spec.shirt), c3(spec.pants), c3(spec.shoes)
		local short = spec.sleeves == "short"
		for _, side in ipairs({ "Left", "Right" }) do
			local upper = model:FindFirstChild(side .. "UpperArm")
			local lower = model:FindFirstChild(side .. "LowerArm")
			local hand = model:FindFirstChild(side .. "Hand")
			local foot = model:FindFirstChild(side .. "Foot")
			if upper then upper.Color = shirt end
			if lower then lower.Color = short and skin or shirt end
			if hand then hand.Color = skin end
			if foot then foot.Color = shoes end
		end
		local bc = model:FindFirstChildOfClass("BodyColors")
		if bc then
			bc:Destroy() -- otherwise BodyColors would repaint the per-part colours
		end
		for _, n in ipairs({ "UpperTorso", "LowerTorso" }) do
			local p = model:FindFirstChild(n)
			if p then p.Color = shirt end
		end
		for _, side in ipairs({ "Left", "Right" }) do
			for _, n in ipairs({ "UpperLeg", "LowerLeg" }) do
				local p = model:FindFirstChild(side .. n)
				if p then p.Color = pants end
			end
		end

		-- blocky hair (skip if a real hair accessory was given)
		local head = model:FindFirstChild("Head")
		if head and (outfit.hair == nil or outfit.hair == "") then
			local k = head.Size.Y / 1.2
			for i, h in ipairs(hairStyles[spec.hair] or {}) do
				local p = Instance.new("Part")
				p.Name = "Hair" .. i
				p.Size = Vector3.new(h.size[1], h.size[2], h.size[3]) * k
				local col = h.c
				if col == "hair" then
					col = spec.hairColor
				elseif col == "hat" then
					col = spec.hatColor or spec.hairColor
				end
				p.Color = c3(col)
				p.Material = Enum.Material.SmoothPlastic
				p.TopSurface = Enum.SurfaceType.Smooth
				p.BottomSurface = Enum.SurfaceType.Smooth
				p.CanCollide = false
				p.CanQuery = false
				p.Massless = true
				local r = h.rot or { 0, 0, 0 }
				p.CFrame = head.CFrame
					* CFrame.new(h.pos[1] * k, h.pos[2] * k, h.pos[3] * k)
					* CFrame.Angles(math.rad(r[1]), math.rad(r[2]), math.rad(r[3]))
				weldTo(p, head)
				p.Parent = model
			end
		end
	end

	-- carried box (hidden until a "prop" action turns it on)
	local torso = model:FindFirstChild("UpperTorso")
	if torso then
		local box = Instance.new("Part")
		box.Name = "CarryBox"
		box.Size = Vector3.new(1.9, 1.5, 1.4)
		box.Color = Color3.fromRGB(196, 152, 100)
		box.Material = Enum.Material.Cardboard
		box.CanCollide = false
		box.Massless = true
		box.Transparency = 1
		box.CFrame = torso.CFrame * CFrame.new(0, -0.1, -1.3)
		weldTo(box, torso)
		box.Parent = model
	end

	makeNumberGui(model:FindFirstChild("Head"))
	return model
end

return ActorBuilder
