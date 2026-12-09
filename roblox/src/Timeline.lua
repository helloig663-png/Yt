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
				{ t0 = -1e9, t1 = -1e9, p0 = { a.start[1], a.start[2] }, p1 = { a.start[1], a.start[2] }, y0 = a.start[3], y1 = a.start[3], h0 = a.h or 0, h1 = a.h or 0, walk = false },
			},
			rides = {},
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
				local yaw = a.yaw or math.deg(math.atan2(-dx, -dz)) -- LookVector = (-sin y, 0, -cos y)
				table.insert(tr.segs, { t0 = a.t, t1 = a.t + math.max(dist, 0.01) / a.speed, p0 = p, p1 = a.to, y0 = yaw, y1 = yaw, h0 = last.h1, h1 = a.h or last.h1, walk = true, speed = a.speed })
			elseif a.a == "place" then
				table.insert(tr.segs, { t0 = a.t, t1 = a.t, p0 = a.pos, p1 = a.pos, y0 = a.yaw, y1 = a.yaw, h0 = a.h or 0, h1 = a.h or 0, walk = false })
			elseif a.a == "turn" then
				table.insert(tr.segs, { t0 = a.t, t1 = a.t + (a.d or 0.3), p0 = last.p1, p1 = last.p1, y0 = last.y1, y1 = a.yaw, h0 = last.h1, h1 = last.h1, walk = false })
			elseif a.a == "ride" then
				table.insert(tr.rides, { t = a.t, on = a.on, offset = a.offset or { 0, 1.2, -1.3 }, yaw = a.yaw or 0 })
			elseif a.a == "unride" then
				table.insert(tr.rides, { t = a.t, on = nil })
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

-- returns x, z, yawDegrees, walking, speed, height (studs above the ground)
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
	local h = Timeline.lerp(seg.h0 or 0, seg.h1 or 0, u)
	return x, z, yaw, walking, seg.speed or 0, h
end

function Timeline.riding(tr, t)
	local r = nil
	for _, e in ipairs(tr.rides) do
		if e.t <= t then
			r = e.on and e or nil
		end
	end
	return r
end

-- Custom R6 poses (radians, same names AND signs as preview/engine.js ANIMS: +S/Hx = limb forward,
-- +rSz/-lSz = arm out to the side, +neckX = head tips BACK, +leanX = torso leans back). Applied on top of the
-- Roblox animations through the Motor6D C0s by the Director.
local CARRY = { rSx = 1.45, rSz = -0.05, lSx = 1.45, lSz = 0.05 }
Timeline.POSES = {
	carry = function()
		return CARRY
	end,
	hold = function()
		return { rSx = 1.35, rSz = -0.1, neckX = 0.05 }
	end,
	point = function()
		return { rSx = 1.57, neckY = -0.1 }
	end,
	sit = function()
		return { rHx = 1.5, lHx = 1.5, rSx = 0.35, lSx = 0.35, rSz = -0.15, lSz = 0.15 }
	end,
	scared = function(t)
		local j = math.sin(t * 55) * 0.035
		return { rSx = 0.55, lSx = 0.55, rSz = -0.35, lSz = 0.35, neckX = 0.12, twist = j, leanX = 0.05 + j }
	end,
	shiver = function(t)
		local j = math.sin(t * 60) * 0.04
		return { twist = j, neckY = j * 2, rSz = 0.12, lSz = -0.12 }
	end,
	lookdown = function()
		return { neckX = -0.42, leanX = -0.05 }
	end,
	lookup = function()
		return { neckX = 0.35 }
	end,
	hug = function()
		return { rSx = 1.3, lSx = 1.3, rSz = 0.6, lSz = -0.6 }
	end,
	crouch = function()
		return { rHx = 0.9, lHx = 0.9, leanX = -0.35, rSx = 0.6, lSx = 0.6 }
	end,
	arms_out = function()
		return { rSz = 1.4, lSz = -1.4 }
	end,
	facepalm = function()
		return { rSx = 2.2, rSz = 0.5, neckX = -0.3 }
	end,
	nod = function(t)
		return { neckX = -0.2 * math.abs(math.sin(t * 6)) }
	end,
	headshake = function(t)
		return { neckY = 0.35 * math.sin(t * 9) }
	end,
	sad = function()
		return { neckX = -0.25, leanX = -0.06 }
	end,
	dust = function(t)
		return { rSx = 1.15, rSz = -0.2 + 0.35 * math.sin(t * 9), neckX = -0.15 }
	end,
	yell = function()
		return { rSx = 1.9, rSz = 0.55, lSx = 1.9, lSz = -0.55, neckX = 0.15, leanX = 0.06 }
	end,
	climb = function(t)
		local c = math.sin(t * 7)
		return { rSx = 2.7 + 0.35 * c, lSx = 2.7 - 0.35 * c, rHx = 0.6 + 0.5 * c, lHx = 0.6 - 0.5 * c }
	end,
	jump = function()
		return { rSz = 2.6, lSz = -2.6, rHx = 0.4, lHx = -0.3 }
	end,
}

-- prop state at time t (mirror of propState in preview/engine.js)
function Timeline.propState(def, evs, t)
	local st = { pos = table.clone(def.pos or { 0, 0, 0 }), yaw = def.yaw or 0, scale = def.scale or 1, visible = def.visible ~= false, attach = def.attach, pitch = 0, roll = 0 }
	for _, e in ipairs(evs) do
		if e.t > t then
			break
		end
		if e.a == "wobble" then
			local lt2, d = t - e.t, e.d or 0.5
			if lt2 < d then
				local k = 1 - lt2 / d
				st.roll = (e.amp or 10) * math.sin(lt2 * 34) * k
				st.pitch = (e.amp or 10) * 0.5 * math.sin(lt2 * 27 + 1) * k
			end
		elseif e.a == "show" then
			st.visible = true
		elseif e.a == "hide" then
			st.visible = false
		elseif e.a == "place" then
			st.pos = table.clone(e.pos)
			st.yaw = e.yaw or st.yaw
			st.scale = e.scale or st.scale
			st.attach = nil
		elseif e.a == "move" then
			local u = (Timeline.EASE[e.ease] or Timeline.EASE.inout)(clamp01((t - e.t) / (e.d or 1)))
			for i = 1, 3 do
				st.pos[i] = Timeline.lerp(st.pos[i], e.to[i], u)
			end
			if e.yaw then
				st.yaw = Timeline.lerp(st.yaw, e.yaw, u)
			end
			if e.scale then
				st.scale = Timeline.lerp(st.scale, e.scale, u)
			end
			if e.pitch then
				st.pitch = Timeline.lerp(st.pitch, e.pitch, u)
			end
			if e.roll then
				st.roll = Timeline.lerp(st.roll, e.roll, u)
			end
			st.attach = nil
		elseif e.a == "scale" then
			st.scale = Timeline.lerp(st.scale, e.to, (Timeline.EASE[e.ease] or Timeline.EASE.out)(clamp01((t - e.t) / (e.d or 0.5))))
		elseif e.a == "attach" then
			st.attach = { actor = e.actor, bone = e.bone or "rhand", offset = e.offset or { 0, 0, 0 }, rot = e.rot or { 0, 0, 0 } }
		elseif e.a == "detach" then
			st.attach = nil
			st.pos = table.clone(e.pos)
			st.yaw = e.yaw or st.yaw
		end
	end
	return st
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
