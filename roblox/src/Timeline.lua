-- Timeline (ModuleScript in ReplicatedStorage.StoryShort)
-- Pure functions that turn story.json "actions" into per-actor tracks and evaluate them at a time t.
-- This is a line-for-line port of the evaluation in preview/engine.js so Studio and the preview agree.

local Timeline = {}

local function clamp01(x)
	return math.clamp(x, 0, 1)
end
Timeline.clamp01 = clamp01

function Timeline.lerp(a, b, u)
	return a + (b - a) * u
end

Timeline.EASE = {
	linear = function(u)
		return u
	end,
	out = function(u)
		return 1 - (1 - u) ^ 3
	end,
	["in"] = function(u)
		return u * u * u
	end,
	inout = function(u)
		if u < 0.5 then
			return 4 * u * u * u
		end
		return 1 - ((-2 * u + 2) ^ 3) / 2
	end,
}

local function smooth(u)
	return u * u * (3 - 2 * u)
end

local function shortestYaw(a, b, u)
	local d = ((b - a + 540) % 360) - 180
	return a + d * u
end

function Timeline.buildTracks(story)
	local tracks = {}
	for id, a in pairs(story.actors) do
		tracks[id] = {
			segs = {
				{ t0 = -1e9, t1 = -1e9, p0 = { a.start[1], a.start[2] }, p1 = { a.start[1], a.start[2] }, y0 = a.start[3], y1 = a.start[3], walk = false },
			},
			anims = {},
			faces = { { t = -1e9, face = a.face or "smile" } },
			nums = { { t = -1e9, value = a.num, fx = nil, color = (a.num == 0) and "red" or "white" } },
			props = {},
		}
	end
	local acts = table.clone(story.actions)
	table.sort(acts, function(x, y)
		return x.t < y.t
	end)
	for _, a in ipairs(acts) do
		local tr = tracks[a.actor]
		if tr then
			local last = tr.segs[#tr.segs]
			if a.a == "walk" then
				local p = last.p1
				local dx, dz = a.to[1] - p[1], a.to[2] - p[2]
				local dist = math.sqrt(dx * dx + dz * dz)
				local yaw = math.deg(math.atan2(-dx, -dz)) -- LookVector = (-sin y, 0, -cos y)
				table.insert(tr.segs, { t0 = a.t, t1 = a.t + dist / a.speed, p0 = p, p1 = a.to, y0 = yaw, y1 = yaw, walk = true, speed = a.speed })
			elseif a.a == "place" then
				table.insert(tr.segs, { t0 = a.t, t1 = a.t, p0 = a.pos, p1 = a.pos, y0 = a.yaw, y1 = a.yaw, walk = false })
			elseif a.a == "turn" then
				table.insert(tr.segs, { t0 = a.t, t1 = a.t + (a.d or 0.3), p0 = last.p1, p1 = last.p1, y0 = last.y1, y1 = a.yaw, walk = false })
			elseif a.a == "anim" then
				table.insert(tr.anims, { t0 = a.t, t1 = a.t + a.d, name = a.name })
			elseif a.a == "face" then
				table.insert(tr.faces, { t = a.t, face = a.face })
			elseif a.a == "num" then
				table.insert(tr.nums, { t = a.t, value = a.value, fx = a.fx, color = a.color or "white" })
			elseif a.a == "prop" then
				table.insert(tr.props, { t = a.t, on = a.on })
			elseif a.a == "drop" then
				table.insert(tr.props, { t = a.t, on = false, drop = true })
			end
		end
	end
	return tracks
end

-- returns x, z, yawDegrees, walking, speed
function Timeline.actorState(tr, t)
	local seg, idx = tr.segs[1], 1
	for i, s in ipairs(tr.segs) do
		if s.t0 <= t then
			seg, idx = s, i
		end
	end
	local u = 1
	if seg.t1 > seg.t0 then
		u = clamp01((t - seg.t0) / (seg.t1 - seg.t0))
	end
	local x = Timeline.lerp(seg.p0[1], seg.p1[1], u)
	local z = Timeline.lerp(seg.p0[2], seg.p1[2], u)
	local yaw
	if seg.walk then
		local prevYaw = idx > 1 and tr.segs[idx - 1].y1 or seg.y0
		yaw = shortestYaw(prevYaw, seg.y1, smooth(clamp01((t - seg.t0) / 0.2)))
	else
		yaw = shortestYaw(seg.y0, seg.y1, smooth(u))
	end
	local walking = seg.walk and t < seg.t1
	return x, z, yaw, walking, seg.speed or 0
end

function Timeline.stepAt(list, t)
	local r, ri = list[1], 1
	for i, e in ipairs(list) do
		if e.t <= t then
			r, ri = e, i
		end
	end
	return r, ri
end

function Timeline.carrying(tr, t)
	local on = false
	for _, p in ipairs(tr.props) do
		if p.t <= t then
			on = p.on
		end
	end
	return on
end

-- "{y}47." -> RichText with colours; a colour tag colours the rest of the chunk.
local COLORS = { y = "#FFE14A", r = "#FF4F4F", g = "#59FF7A" }
function Timeline.captionRich(text)
	local out, plain, cur = {}, {}, nil
	for word in string.gmatch(text, "%S+") do
		local tag, rest = string.match(word, "^{([yrg])}(.*)$")
		if tag then
			cur = COLORS[tag]
			word = rest
		end
		table.insert(plain, word)
		if cur then
			table.insert(out, string.format('<font color="%s">%s</font>', cur, word))
		else
			table.insert(out, word)
		end
	end
	return table.concat(out, " "), table.concat(plain, " ")
end

return Timeline
