local _, ns = ...
if GetLocale() ~= "ruRU" then
	return
end

local L = ns.L
L["%s • Lv. %d"] = "%s • Ур. %d"
L["Class and level unknown"] = "Класс и уровень неизвестны"
L["No macros saved for this character"] = "У персонажа нет сохранённых макросов"
L["Character macro"] = "Макрос персонажа"
L["General macro"] = "Общий макрос"
L["General macros for all characters"] = "Общие макросы для всех персонажей"
