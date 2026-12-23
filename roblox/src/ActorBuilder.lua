-- ActorBuilder (ModuleScript in ReplicatedStorage.StoryShort) - SERVER ONLY
-- Builds an R6 character for each actor in story.json, like the reference shorts:
--   * classic 2D clothing: Shirt/Pants templates from Config.CLOTHING (upload roblox/clothing/*.png),
--     or real catalog items / a whole avatar from Config.OUTFITS. With neither, plain body colours.
--   * rounded hair/hats from shared/hair.json (ellipsoids) welded to the Head, unless a catalog hair is set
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
	bb.StudsOffsetWorldSpace = Vector3.new(0, 2.5, 0)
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
	Instance.new("UIScale").Parent = holder

	local layout = Instance.new("UIListLayout")
	layout.FillDirection = Enum.FillDirection.Horizontal
	layout.HorizontalAlignment = Enum.HorizontalAlignment.Center
	layout.VerticalAlignment = Enum.VerticalAlignment.Center
	layout.Padding = UDim.new(0.02, 0)
	layout.Parent = holder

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
	label.FontFace = Font.new("rbxasset://fonts/families/SourceSansPro.json", Enum.FontWeight.Heavy)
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
	att.Position = Vector3.new(0, 2.5, 0)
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

local function nonEmpty(s)
	return s ~= nil and s ~= ""
end

function ActorBuilder.build(id, spec, hairStyles, cfg)
	local outfit = (cfg and cfg.OUTFITS and cfg.OUTFITS[id]) or {}
	local clothing = (cfg and cfg.CLOTHING and cfg.CLOTHING[id]) or {}
	local useAvatar = outfit.userId and outfit.userId > 0
	local desc
	if useAvatar then
		local ok, d = pcall(function()
			return Players:GetHumanoidDescriptionFromUserId(outfit.userId)
		end)
		if ok then
			desc = d
		else
			useAvatar = false
		end
	end
	local hasTemplates = nonEmpty(clothing.shirt) or nonEmpty(clothing.pants)
	if not desc then
		desc = Instance.new("HumanoidDescription")
		local skin = c3(spec.skin)
		local shirtCol = spec.shirt.color and c3(spec.shirt.color) or skin
		local pantsCol = spec.pants.color and c3(spec.pants.color) or skin
		local longSleeves = ({ hoodie = true, sweater = true, shirt_tie = true, long = true })[spec.shirt.style]
		local bareLegs = ({ shorts = true, skirt = true })[spec.pants.style]
		desc.HeadColor = skin
		if hasTemplates then
			-- the template draws the clothes; the body shows through as skin, like a real Roblox avatar
			desc.TorsoColor, desc.LeftArmColor, desc.RightArmColor = skin, skin, skin
			desc.LeftLegColor, desc.RightLegColor = skin, skin
		else
			desc.TorsoColor = shirtCol
			desc.LeftArmColor = longSleeves and shirtCol or skin
			desc.RightArmColor = longSleeves and shirtCol or skin
			desc.LeftLegColor = bareLegs and skin or pantsCol
			desc.RightLegColor = bareLegs and skin or pantsCol
		end
		if spec.bodyColors then
			-- per-part body colours, like the classic noob (yellow head and arms, blue torso, green legs)
			local bc = spec.bodyColors
			if bc.torso then
				desc.TorsoColor = c3(bc.torso)
			end
			if bc.arms then
				desc.LeftArmColor, desc.RightArmColor = c3(bc.arms), c3(bc.arms)
			end
			if bc.legs then
				desc.LeftLegColor, desc.RightLegColor = c3(bc.legs), c3(bc.legs)
			end
		end
		desc.Shirt = outfit.shirt or 0
		desc.Pants = outfit.pants or 0
		desc.HairAccessory = outfit.hair or ""
		desc.HatAccessory = outfit.hat or ""
		desc.Face = outfit.face or 0
	end

	local model = Players:CreateHumanoidModelFromDescription(desc, Enum.HumanoidRigType.R6)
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

	if not useAvatar and not outfit.shirt and nonEmpty(clothing.shirt) then
		local s = model:FindFirstChildOfClass("Shirt") or Instance.new("Shirt")
		s.ShirtTemplate = clothing.shirt
		s.Parent = model
	end
	if not useAvatar and not outfit.pants and nonEmpty(clothing.pants) then
		local p = model:FindFirstChildOfClass("Pants") or Instance.new("Pants")
		p.PantsTemplate = clothing.pants
		p.Parent = model
	end

	-- rounded hair / hats (skip if a real hair accessory or avatar was given)
	local head = model:FindFirstChild("Head")
	if head and not useAvatar and not nonEmpty(outfit.hair) then
		for i, h in ipairs(hairStyles[spec.hair] or {}) do
			if h.shape == "mesh" then -- sculpted hair (tools/hair_sculpt.py) is preview-only: set outfit.hair to a catalog hair in Studio
				continue
			end
			local p = Instance.new("Part")
			p.Name = "Hair" .. i
			p.Size = Vector3.new(h.size[1], h.size[2], h.size[3])
			local col = h.c
			if col == "hair" then
				col = spec.hairColor
			elseif col == "hair2" then
				col = spec.hairColor2 or spec.hairColor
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
			local cylTurn = CFrame.new()
			if h.shape == "ball" then
				local mesh = Instance.new("SpecialMesh")
				mesh.MeshType = Enum.MeshType.Sphere -- ellipsoid that fills the part's size
				mesh.Parent = p
			elseif h.shape == "cyl" then
				-- upright cylinder (top hats, chef hats): Roblox cylinders run along X, so turn it 90 degrees
				p.Shape = Enum.PartType.Cylinder
				p.Size = Vector3.new(h.size[2], h.size[1], h.size[3])
				cylTurn = CFrame.Angles(0, 0, math.rad(90))
			end
			local r = h.rot or { 0, 0, 0 }
			p.CFrame = head.CFrame
				* CFrame.new(h.pos[1], h.pos[2], h.pos[3])
				* CFrame.Angles(math.rad(r[1]), math.rad(r[2]), math.rad(r[3]))
				* cylTurn
			weldTo(p, head)
			p.Parent = model
		end
	end

	-- 3D layered clothing (spec.layers, from tools/layers.py): parts welded to a body part so they move with it.
	-- Fabric patterns become the fabric's main colour here (Material Fabric); the preview draws the pattern.
	local LAYER_ON = { torso = "Torso", rarm = "Right Arm", larm = "Left Arm", rleg = "Right Leg", lleg = "Left Leg", head = "Head", hips = "Torso" }
	if spec.layers and not useAvatar then
		for i, L in ipairs(spec.layers) do
			local target = model:FindFirstChild(LAYER_ON[L.on] or "Torso")
			if target then
				local p = (L.shape == "wedge") and Instance.new("WedgePart") or Instance.new("Part")
				p.Name = "Layer" .. i
				p.Size = Vector3.new(L.size[1], L.size[2], L.size[3])
				p.Color = c3(L.fabric and L.fabric.color or L.c)
				p.Material = L.glow and Enum.Material.Neon or (L.shiny and Enum.Material.Metal or (L.fabric and Enum.Material.Fabric or Enum.Material.SmoothPlastic))
				p.TopSurface = Enum.SurfaceType.Smooth
				p.BottomSurface = Enum.SurfaceType.Smooth
				p.CanCollide = false
				p.CanQuery = false
				p.Massless = true
				p.CastShadow = not L.noShadow
				if L.shape == "decal" then
					-- a picture layer (Path mark / badge): an invisible thin part carrying a Decal on its front.
					-- Upload shared/marks/<file>.png to Roblox and put the asset id in L.asset ("rbxassetid://...").
					p.Size = Vector3.new(L.size[1], L.size[2], 0.02)
					p.Transparency = 1
					p.CastShadow = false
					local d = Instance.new("Decal")
					d.Face = Enum.NormalId.Front
					d.Texture = L.asset or ""
					d.Parent = p
				end
				local turn = CFrame.new()
				if L.shape == "ball" then
					local mesh = Instance.new("SpecialMesh")
					mesh.MeshType = Enum.MeshType.Sphere
					mesh.Parent = p
				elseif L.shape == "cyl" then
					p.Shape = Enum.PartType.Cylinder
					p.Size = Vector3.new(L.size[2], L.size[1], L.size[3])
					turn = CFrame.Angles(0, 0, math.rad(90))
				end
				local r = L.rot or { 0, 0, 0 }
				local base = target.CFrame
				if L.on == "hips" then
					base = base * CFrame.new(0, -1, 0) -- bottom of the torso
				end
				p.CFrame = base
					* CFrame.new(L.pos[1], L.pos[2], L.pos[3])
					* CFrame.Angles(math.rad(r[1]), math.rad(r[2]), math.rad(r[3]))
					* turn
				weldTo(p, target)
				p.Parent = model
			end
		end
	end

	-- carried box (hidden until a "prop" action turns it on)
	local torso = model:FindFirstChild("Torso")
	if torso then
		local box = Instance.new("Part")
		box.Name = "CarryBox"
		box.Size = Vector3.new(1.9, 1.5, 1.4)
		box.Color = Color3.fromRGB(190, 146, 98)
		box.Material = Enum.Material.Cardboard
		box.CanCollide = false
		box.Massless = true
		box.Transparency = 1
		box.CFrame = torso.CFrame * CFrame.new(0, 0, -1.3)
		weldTo(box, torso)
		box.Parent = model
	end

	-- how far the root sits above the soles of the feet (R6: legs 2 + half the root = 3)
	local minY = math.huge
	for _, n in ipairs({ "Left Leg", "Right Leg" }) do
		local leg = model:FindFirstChild(n)
		if leg then
			minY = math.min(minY, leg.Position.Y - leg.Size.Y / 2)
		end
	end
	model:SetAttribute("GroundOffset", (minY < math.huge) and (hrp.Position.Y - minY) or 3)

	makeNumberGui(head)
	return model
end

return ActorBuilder
