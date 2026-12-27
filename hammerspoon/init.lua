-- Karabiner cannot see the software key events TailRemote posts. Keep these rules in step with
-- ../karabiner/karabiner.json.

local event = hs.eventtap.event
local keys = hs.keycodes.map
local masks = event.rawFlagMasks

local LEFT_OPTION = masks.alternate | masks.deviceLeftAlternate

local leftCommandReplacements = {
  [keys.left] = LEFT_OPTION,
  [keys.right] = LEFT_OPTION,
  [keys.delete] = LEFT_OPTION,
  [keys.forwarddelete] = LEFT_OPTION,
  [keys.tab] = masks.control | masks.deviceLeftControl,
}

local slackLineKeys = {
  [keys.home] = keys.left,
  [keys["end"]] = keys.right,
}

local heldSlackLineKeys = {}

-- hs.application.applicationForPID logs an error for hardware events, whose source PID is 0.
local function isFromTailRemote(e)
  local pid = e:getProperty(event.properties.eventSourceUnixProcessID)
  for _, app in ipairs(hs.application.applicationsForBundleID("com.reddawn.tailremote")) do
    if app:pid() == pid then
      return true
    end
  end
  return false
end

local function isSlackFrontmost()
  local app = hs.application.frontmostApplication()
  return app ~= nil and app:bundleID() == "com.tinyspeck.slackmacgap"
end

-- TailRemote 2.4.0 sets the Command flag without a left or right device flag.
local function hasLeftCommand(flags)
  return flags & masks.command ~= 0
    and (flags & masks.deviceLeftCommand ~= 0 or flags & masks.deviceRightCommand == 0)
end

local function replaceLeftCommand(flags, replacement)
  flags = flags & ~masks.deviceLeftCommand
  if flags & masks.deviceRightCommand == 0 then
    flags = flags & ~masks.command
  end
  return flags | replacement
end

-- Modifiers or the frontmost app can change before release, so a key-up follows its key-down.
local function shouldRemapSlackLineKey(e, key, flags)
  if e:getType() == event.types.keyUp then
    local held = heldSlackLineKeys[key]
    heldSlackLineKeys[key] = nil
    return held
  end
  local remap = flags & (masks.command | masks.control | masks.alternate) == 0 and isSlackFrontmost()
  heldSlackLineKeys[key] = remap or nil
  return remap
end

-- Global because Hammerspoon stops an event tap once Lua garbage-collects it.
tailRemoteKeys = hs.eventtap.new({ event.types.keyDown, event.types.keyUp }, function(e)
  local key = e:getKeyCode()
  local flags = e:rawFlags()

  local replacement = leftCommandReplacements[key]
  if replacement and hasLeftCommand(flags) then
    if isFromTailRemote(e) then
      e:rawFlags(replaceLeftCommand(flags, replacement))
    end
    return false
  end

  local arrow = slackLineKeys[key]
  if arrow and isFromTailRemote(e) and shouldRemapSlackLineKey(e, key, flags) then
    e:setKeyCode(arrow)
    -- macOS sets the numeric-pad and Fn flags on arrow keys.
    e:rawFlags(flags | masks.command | masks.deviceLeftCommand | masks.numericPad | masks.secondaryFn)
  end
  return false
end)
tailRemoteKeys:start()
