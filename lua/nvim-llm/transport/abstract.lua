local Transport = {}
Transport.__index = Transport

---@diagnostic disable: unused-local
function Transport:new(command, args, callbacks) end

function Transport:start() end

function Transport:send(message) end

function Transport:stop() end

return Transport
---@diagnostic enable: unused-local
