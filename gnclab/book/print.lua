-- Pandoc filter of the textbook (gnclab/book).
--   ::: check      "Check your code / results" box (gnclabcheck)
--   ::: exercise   numbered exercise; its first bold text is the label
--   `inline code`  may break after _ . / , ( so that long names fit the line
--   ```            a code block without a language is styled like the others
--   $$display$$    scaled down to the text width if it is wider (gnclabdisplay)
local function latex(s) return pandoc.RawBlock("latex", s) end

local function wrap(el, env)
  local out = { latex("\\begin{" .. env .. "}") }
  for _, block in ipairs(el.content) do out[#out + 1] = block end
  out[#out + 1] = latex("\\end{" .. env .. "}")
  return out
end

function Div(el)
  if el.classes:includes("check") then
    return wrap(el, "gnclabcheck")
  elseif el.classes:includes("exercise") then
    local first = el.content[1]
    if first and first.t == "Para" and first.content[1] and first.content[1].t == "Strong" then
      local label = pandoc.utils.stringify(first.content[1])
      first.content[1] = pandoc.RawInline("latex", "\\gnclabexlabel{" .. label .. "}")
    end
    return wrap(el, "gnclabexercise")
  end
end

local TEX = {
  ["\\"] = "\\textbackslash{}", ["{"] = "\\{", ["}"] = "\\}", ["$"] = "\\$",
  ["&"] = "\\&", ["#"] = "\\#", ["%"] = "\\%", ["_"] = "\\_",
  ["^"] = "\\textasciicircum{}", ["~"] = "\\textasciitilde{}",
  ["'"] = "\\textquotesingle{}", ["`"] = "\\textasciigrave{}",
}
local BREAK = { ["_"] = true, ["."] = true, ["/"] = true, [","] = true, ["("] = true }

function Code(el)
  local out = {}
  for _, c in utf8.codes(el.text) do
    local ch = utf8.char(c)
    out[#out + 1] = TEX[ch] or ch
    if BREAK[ch] then out[#out + 1] = "\\allowbreak{}" end
  end
  return pandoc.RawInline("latex", "\\texttt{" .. table.concat(out) .. "}")
end

function CodeBlock(el)
  if #el.classes == 0 then
    el.classes:insert("text")
    return el
  end
end

function Math(el)
  if el.mathtype == "DisplayMath" then
    return pandoc.RawInline("latex", "\\gnclabdisplay{" .. el.text .. "}")
  end
end
