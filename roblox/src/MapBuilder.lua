-- MapBuilder (ModuleScript in ReplicatedStorage.StoryShort)
-- Turns the shared map JSON (shared/maps/*.json, embedded by tools/build_roblox.py) into Parts.
-- Works in edit mode (Command Bar) and at runtime.

local MapBuilder = {}

local ALIAS = { LeadGlass = "Glass", Wet = "SmoothPlastic", WetGloss = "Glass" }   -- preview-only looks -> the nearest Studio material

local function material(name)
	name = ALIAS[name] or name
	local ok, m = pcall(function()
		return (Enum.Material)[name]
	end)
	return (ok and m) or Enum.Material.SmoothPlastic
end

-- One JSON part -> one Roblox part. Shared by the map, the prop models and the sign texts.
-- Ball with unequal sizes (and "Egg") = ellipsoid: a block Part with a SpecialMesh Sphere (fills the part's box), like catalog hair.
function MapBuilder.makePart(p, color)
	local part
	local ellipsoid = p.shape == "Egg" or p.shape == "Rock" or p.shape == "Flame" or (p.shape == "Ball" and not (p.size[1] == p.size[2] and p.size[2] == p.size[3]))   -- Rock/Flame: ellipsoids in Studio
	if p.shape == "Ball" and not ellipsoid then
		part = Instance.new("Part")
		part.Shape = Enum.PartType.Ball
	elseif p.shape == "Wedge" then
		part = Instance.new("WedgePart") -- tall face at +Z, slope down toward -Z (same as the JSON)
	elseif p.shape == "Cylinder" or p.shape == "Hex" or p.shape == "Cone" then   -- Hex/Cone: a prism / a point in the preview; a cylinder in Studio
		part = Instance.new("Part")
		part.Shape = Enum.PartType.Cylinder -- length runs along X, same as the JSON
	else
		part = Instance.new("Part")
	end
	part.Name = p.name or "Part"
	part.Anchored = true
	part.CanCollide = false
	part.Size = Vector3.new(p.size[1], p.size[2], p.size[3])
	local r = p.rot or { 0, 0, 0 }
	local py = p.pos[2]
	if p.shape == "Egg" and p.clipTop then -- lower half of a hatched egg: a squashed ellipsoid, its bottom hidden in the ground
		local H = p.size[2]
		part.Size = Vector3.new(p.size[1], 2 * H * p.clipTop * 0.85, p.size[3])
		py = p.pos[2] - H / 2 + H * p.clipTop * 0.15
	elseif p.shape == "Egg" and p.clipBottom then -- the cap that flies off
		local H = p.size[2]
		part.Size = Vector3.new(p.size[1] * 0.9, 2 * H * (1 - p.clipBottom) * 0.9, p.size[3] * 0.9)
		py = p.pos[2] + H / 2 - H * (1 - p.clipBottom) * 0.9
	end
	part.CFrame = CFrame.new(p.pos[1], py, p.pos[3]) * CFrame.Angles(math.rad(r[1]), math.rad(r[2]), math.rad(r[3]))
	local c = color or p.color or { 200, 200, 200 }
	part.Color = Color3.fromRGB(c[1], c[2], c[3])
	part.Material = material(p.mat)
	part.Transparency = p.transp or 0
	part.CastShadow = not p.noShadow
	part.TopSurface = Enum.SurfaceType.Smooth
	part.BottomSurface = Enum.SurfaceType.Smooth
	if ellipsoid then
		local mesh = Instance.new("SpecialMesh")
		mesh.MeshType = Enum.MeshType.Sphere
		mesh.Parent = part
	end
	if p.mat == "Neon" then
		local light = Instance.new("PointLight")
		light.Name = "NightLight"
		light.Brightness = 1.2
		light.Range = 22
		light.Color = part.Color
		light.Enabled = false -- turned on by the Director's night lighting
		light.Parent = part
	end
	if p.text then
		local gui = Instance.new("SurfaceGui")
		gui.Face = Enum.NormalId[p.text.face or "Front"]
		gui.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
		gui.PixelsPerStud = 60
		local label = Instance.new("TextLabel")
		label.Size = UDim2.fromScale(1, 1)
		local bg = p.text.bg or c
		label.BackgroundColor3 = Color3.fromRGB(bg[1], bg[2], bg[3])
		local tc = p.text.color or { 255, 255, 255 }
		label.TextColor3 = Color3.fromRGB(tc[1], tc[2], tc[3])
		label.Text = p.text.text
		label.TextScaled = true
		label.FontFace = Font.new("rbxasset://fonts/families/SourceSansPro.json", Enum.FontWeight.Heavy)
		label.Parent = gui
		gui.Parent = part
	end
	return part
end

function MapBuilder.build(mapData, parent)
	local model = Instance.new("Model")
	model.Name = "StoryMap"
	for i, p in ipairs(mapData.parts) do
		local part = MapBuilder.makePart(p)
		part.Name = p.name or ("Part" .. i)
		part.CanCollide = true
		part.Parent = model
	end
	model.Parent = parent
	return model
end

-- Studio look close to what these channels use: bright Future lighting, soft shadows,
-- a little bloom and saturation. Everything is wrapped in pcall because a few Lighting
-- properties can only be set from Studio (Command Bar), not from a running game.
function MapBuilder.applyLighting(cfg)
	local Lighting = game:GetService("Lighting")
	pcall(function()
		(Lighting).Technology = Enum.Technology.Future
	end)
	Lighting.ClockTime = (cfg and cfg.clockTime) or 16.4 -- warm late-afternoon sun, long shadows
	Lighting.GeographicLatitude = 30
	Lighting.Brightness = 3.2
	Lighting.EnvironmentDiffuseScale = 1
	Lighting.EnvironmentSpecularScale = 1
	Lighting.OutdoorAmbient = Color3.fromRGB(128, 120, 112)
	Lighting.Ambient = Color3.fromRGB(70, 66, 62)
	Lighting.ColorShift_Top = Color3.fromRGB(255, 226, 190)
	Lighting.ShadowSoftness = 0.2
	Lighting.GlobalShadows = true
	Lighting.ExposureCompensation = 0.15

	local function ensure(className, name)
		local inst = Lighting:FindFirstChild(name)
		if not inst then
			inst = Instance.new(className)
			inst.Name = name
			inst.Parent = Lighting
		end
		return inst
	end
	-- grade toward the reference frames: warm, saturated, punchy, soft bloom
	local cc = ensure("ColorCorrectionEffect", "StoryColor")
	cc.TintColor = Color3.fromRGB(255, 242, 226)
	cc.Saturation = 0.22
	cc.Contrast = 0.12
	cc.Brightness = 0.02
	local bloom = ensure("BloomEffect", "StoryBloom")
	bloom.Intensity = 0.55
	bloom.Size = 32
	bloom.Threshold = 1.2
	local rays = ensure("SunRaysEffect", "StorySunRays")
	rays.Intensity = 0.04
	rays.Spread = 0.6
	local atmo = ensure("Atmosphere", "StoryAtmosphere")
	atmo.Density = 0.28
	atmo.Offset = 0.15
	atmo.Color = Color3.fromRGB(214, 206, 196)
	atmo.Decay = Color3.fromRGB(140, 130, 120)
	atmo.Glare = 0.2
	atmo.Haze = 1
	ensure("Sky", "StorySky") -- Roblox's default skybox already has realistic cumulus clouds
	local clouds = workspace.Terrain:FindFirstChildOfClass("Clouds") or Instance.new("Clouds")
	clouds.Cover = 0.5
	clouds.Density = 0.7
	clouds.Parent = workspace.Terrain
end

return MapBuilder
