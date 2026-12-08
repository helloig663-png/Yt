-- StoryServer (Script). Lives inside the inserted "StoryShort" folder in Workspace.
-- On Play it: moves the shared modules to ReplicatedStorage, builds the map (unless you already
-- built/edited one in Workspace.StoryMap), applies lighting, spawns every actor, and gives each
-- player the Director LocalScript (camera, animation, captions).
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local root = script.Parent
Players.CharacterAutoLoads = false -- no player avatar in the shot

local shared = root:WaitForChild("Shared")
shared.Name = "StoryShort"
shared.Parent = ReplicatedStorage

local Story = require(shared.StoryData)
local MapData = require(shared.MapData)
local Hair = require(shared.HairData)
local Config = require(shared.Config)
local MapBuilder = require(shared.MapBuilder)
local ActorBuilder = require(shared.ActorBuilder)

if not workspace:FindFirstChild("StoryMap") then
	MapBuilder.build(MapData, workspace)
end
MapBuilder.applyLighting(Story.lighting)

local folder = Instance.new("Folder")
folder.Name = "StoryActors"
for id, spec in pairs(Story.actors) do
	local ok, err = pcall(function()
		local model = ActorBuilder.build(id, spec, Hair, Config)
		local hrp = model:FindFirstChild("HumanoidRootPart")
		local hum = model:FindFirstChildOfClass("Humanoid")
		local y = 0.2 + hum.HipHeight + hrp.Size.Y / 2
		model:PivotTo(CFrame.new(spec.start[1], y, spec.start[2]) * CFrame.Angles(0, math.rad(spec.start[3]), 0))
		model.Parent = folder
	end)
	if not ok then
		warn("[StoryShort] could not build actor", id, err)
	end
end
folder.Parent = workspace

local ready = Instance.new("BoolValue")
ready.Name = "StoryReady"
ready.Value = true
ready.Parent = ReplicatedStorage

local director = root:WaitForChild("StoryDirector")
local function giveDirector(player)
	local gui = Instance.new("ScreenGui")
	gui.Name = "StoryDirectorHost"
	gui.ResetOnSpawn = false
	local d = director:Clone()
	d.Enabled = true
	d.Parent = gui
	gui.Parent = player:WaitForChild("PlayerGui")
end
Players.PlayerAdded:Connect(giveDirector)
for _, p in ipairs(Players:GetPlayers()) do
	giveDirector(p)
end
