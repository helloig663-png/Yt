-- MapBuilder (ModuleScript in ReplicatedStorage.StoryShort)
-- Turns the shared map JSON (shared/maps/*.json, embedded by tools/build_roblox.py) into Parts.
-- Works in edit mode (Command Bar) and at runtime.

local MapBuilder = {}

local function material(name)
	local ok, m = pcall(function()
		return (Enum.Material)[name]
	end)
	return (ok and m) or Enum.Material.SmoothPlastic
end

function MapBuilder.build(mapData, parent)
	local model = Instance.new("Model")
	model.Name = "StoryMap"
	for i, p in ipairs(mapData.parts) do
		local part
		if p.shape == "Ball" then
			local b = Instance.new("Part")
			b.Shape = Enum.PartType.Ball
			part = b
		elseif p.shape == "Cylinder" then
			local c = Instance.new("Part")
			c.Shape = Enum.PartType.Cylinder -- length runs along X, same as the JSON
			part = c
		else
			part = Instance.new("Part")
		end
		part.Name = p.name or ("Part" .. i)
		part.Anchored = true
		part.Size = Vector3.new(p.size[1], p.size[2], p.size[3])
		local r = p.rot or { 0, 0, 0 }
		part.CFrame = CFrame.new(p.pos[1], p.pos[2], p.pos[3])
			* CFrame.Angles(math.rad(r[1]), math.rad(r[2]), math.rad(r[3]))
		part.Color = Color3.fromRGB(p.color[1], p.color[2], p.color[3])
		part.Material = material(p.mat)
		part.Transparency = p.transp or 0
		part.CastShadow = not p.noShadow
		part.TopSurface = Enum.SurfaceType.Smooth
		part.BottomSurface = Enum.SurfaceType.Smooth
		if p.mat == "Neon" then
			local light = Instance.new("PointLight")
			light.Brightness = 0.6
			light.Range = 14
			light.Color = part.Color
			light.Enabled = false -- daytime; set true for night stories
			light.Parent = part
		end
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
	Lighting.ClockTime = (cfg and cfg.clockTime) or 14.5
	Lighting.Brightness = 3
	Lighting.EnvironmentDiffuseScale = 1
	Lighting.EnvironmentSpecularScale = 0.6
	Lighting.OutdoorAmbient = Color3.fromRGB(140, 140, 150)
	Lighting.Ambient = Color3.fromRGB(80, 80, 90)
	Lighting.ShadowSoftness = 0.25
	Lighting.GlobalShadows = true

	local function ensure(className, name)
		local inst = Lighting:FindFirstChild(name)
		if not inst then
			inst = Instance.new(className)
			inst.Name = name
			inst.Parent = Lighting
		end
		return inst
	end
	local cc = ensure("ColorCorrectionEffect", "StoryColor")
	cc.Saturation = 0.12
	cc.Contrast = 0.05
	cc.Brightness = 0.01
	local bloom = ensure("BloomEffect", "StoryBloom")
	bloom.Intensity = 0.35
	bloom.Size = 24
	bloom.Threshold = 1.6
	local atmo = ensure("Atmosphere", "StoryAtmosphere")
	atmo.Density = 0.25
	atmo.Offset = 0.1
	atmo.Color = Color3.fromRGB(199, 220, 242)
	atmo.Decay = Color3.fromRGB(120, 150, 190)
	atmo.Glare = 0
	atmo.Haze = 0.6
	ensure("Sky", "StorySky")
	local clouds = workspace.Terrain:FindFirstChildOfClass("Clouds") or Instance.new("Clouds")
	clouds.Cover = 0.45
	clouds.Density = 0.6
	clouds.Parent = workspace.Terrain
end

return MapBuilder
