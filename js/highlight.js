// Tiny syntax highlighter. Input raw text; output safe HTML.
const esc = s => s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
const kw = s => new Set(s.split(" "));
const ASM_OPS = kw("mov push pop call ret retn retf jmp je jne jz jnz ja jae jb jbe jg jge jl jle jc jnc jo jno js jns jp jnp jcxz loop loope loopne add sub mul imul div idiv inc dec cmp test and or xor not neg shl shr sal sar rol ror rcl rcr lea xchg nop int iret into cli sti cld std lodsb lodsw lodsd stosb stosw stosd movsb movsw movsd scasb scasw scasd cmpsb cmpsw cmpsd rep repe repne repz repnz hlt cwd cdq cbw movzx movsx pushad popad pushf popf pushfd popfd enter leave in out bswap bt bts btr btc bsf bsr setz setnz sete setne xadd cmpxchg cpuid rdtsc sahf lahf clc stc cmc xlat lds les lgdt sgdt sidt lidt sldt str cmovz cmovnz cmove cmovne wait sysenter sysexit");
const ASM_REG = kw("eax ebx ecx edx esi edi ebp esp ax bx cx dx si di bp sp al ah bl bh cl ch dl dh cs ds es fs gs ss cr0 cr2 cr3 cr4 dr0 dr1 dr2 dr3 dr6 dr7");
const ASM_DIR = kw("db dw dd dq dt equ org end ends segment proc endp assume offset ptr byte word dword qword short near far dup struc struct macro endm include includelib invoke extrn public global extern .model .code .data .data? .stack .386 .386p .486 .586 .686 .if .else .elseif .endif .while .endw .repeat .until .const .startup .exit locals proc local uses addr");
const C_KW = kw("auto break case char const continue default do double else enum extern float for goto if int long register return short signed sizeof static struct switch typedef union unsigned void volatile while class public private protected new delete template this operator virtual bool true false BYTE WORD DWORD HANDLE HWND LPVOID LPSTR");
const PY_KW = kw("and as assert async await break class continue def del elif else except False finally for from global if import in is lambda None nonlocal not or pass raise return True try while with yield self");
const RS_KW = kw("as async await break const continue crate dyn else enum extern false fn for if impl in let loop match mod move mut pub ref return self Self static struct super trait true type unsafe use where while");
const GO_KW = kw("break case chan const continue default defer else fallthrough for func go goto if import interface map package range return select struct switch type var true false nil");
const PL_KW = kw("my our local sub if elsif else unless while until for foreach do last next redo return use require package print printf say die warn chomp chop split join push pop shift unshift keys values exists delete defined ref bless");
const JAVA_KW = kw("abstract assert boolean break byte case catch char class const continue default do double else enum extends final finally float for goto if implements import instanceof int interface long native new package private protected public return short static strictfp super switch synchronized this throw throws transient try void volatile while true false null");
const SH_KW = kw("if then else elif fi for while until do done case esac in function return exit export local readonly shift trap eval exec source echo printf test");
const VB_KW = kw("sub function end private public dim set if then else elseif for to step next each in do loop while wend with on error resume goto select case call exit option explicit as string integer long boolean object variant single double byte nothing empty null true false and or not xor mod byval byref new const redim preserve open close print input output append line freefile kill name filecopy mkdir rmdir chdir createobject getobject shell msgbox inputbox chr asc instr left right mid len rnd int randomize replace split join ubound lbound typeof isobject isnumeric now second minute hour day month year vbcr vblf vbcrlf vbtab me thisdocument activedocument normaltemplate application commandbars vbproject vbcomponents codemodule");
const BAT_KW = kw("echo off on set if else goto call for in do pause exit cd md mkdir rd del copy move ren type cls rem path choice shift errorlevel exist not nul");

function lang(name) {
  const e = (name.split(".").pop() || "").toLowerCase();
  if (["asm", "inc", "mac", "s", "lst"].includes(e)) return "asm";
  if (["c", "h", "cpp", "hpp", "cc"].includes(e)) return "c";
  if (["vbs", "bas", "vba", "frm", "cls"].includes(e)) return "vb";
  if (["py"].includes(e)) return "py";
  if (["rs"].includes(e)) return "rs";
  if (["go"].includes(e)) return "go";
  if (["pl", "pm"].includes(e)) return "pl";
  if (["java"].includes(e)) return "java";
  if (["sh", "bash"].includes(e)) return "sh";
  if (["bat", "cmd"].includes(e)) return "bat";
  if (["pas", "php", "js"].includes(e)) return "c";
  return null;
}
export function languageOf(name) { return lang(name); }

const HASH_LANGS = new Set(["py", "pl", "sh"]);
const KW_MAP = { c: C_KW, py: PY_KW, rs: RS_KW, go: GO_KW, pl: PL_KW, java: JAVA_KW, sh: SH_KW };

function tokenize(line, L) {
  let out = "", i = 0;
  const w = (cls, s) => out += `<span class="${cls}">${esc(s)}</span>`;
  if (L === "bat") {
    const m = line.match(/^(\s*@?)(rem\b.*|::.*)$/i); if (m) { return esc(m[1]) + `<span class="tk-c">${esc(m[2])}</span>`; }
    if (/^\s*:\w/.test(line)) return `<span class="tk-l">${esc(line)}</span>`;
  }
  const re = L === "asm"
    ? /(;.*$)|("(?:[^"]*)"|'(?:[^']*)')|(\b(?:0x[0-9a-f]+|[0-9][0-9a-f]*h|[0-9]+)\b|\$)|([A-Za-z_.@?$][\w.@?$]*)|(\s+|.)/gi
    : L === "vb"
      ? /('.*$|\brem\b.*$)|("(?:""|[^"])*")|(\b(?:&[hH][0-9a-fA-F]+|[0-9]+(?:\.[0-9]+)?)\b)|([A-Za-z_]\w*)|(\s+|.)/gi
      : HASH_LANGS.has(L)
        ? /(#.*$)|("(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*')|(\b(?:0x[0-9a-f]+|[0-9]+)\b)|([A-Za-z_][\w]*)|(\s+|.)/gi
        : /(\/\/.*$|\/\*.*?\*\/|\/\*.*$)|("(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*')|(\b(?:0x[0-9a-f]+|[0-9]+)\b)|([A-Za-z_#][\w]*)|(\s+|.)/gi;
  let m, first = true;
  if (L === "asm") { const lm = line.match(/^([A-Za-z_@?$.][\w@?$.]*)(:{1,2})/); if (lm) { w("tk-l", lm[0]); i = lm[0].length; first = false; } }
  re.lastIndex = i;
  while ((m = re.exec(line))) {
    if (m[1]) w("tk-c", m[1]);
    else if (m[2]) w("tk-s", m[2]);
    else if (m[3]) w("tk-n", m[3]);
    else if (m[4]) {
      const t = m[4], lo = t.toLowerCase();
      if (L === "asm") {
        if (ASM_OPS.has(lo)) w("tk-k", t); else if (ASM_REG.has(lo)) w("tk-r", t); else if (ASM_DIR.has(lo)) w("tk-d", t);
        else if (/^(invoke|call)$/.test(lo)) w("tk-k", t); else out += esc(t);
      } else if (L === "vb") { if (VB_KW.has(lo)) w("tk-k", t); else out += esc(t); }
      else if (L === "bat") { if (BAT_KW.has(lo)) w("tk-k", t); else out += esc(t); }
      else if (L === "c") { if (t[0] === "#") w("tk-d", t); else if (C_KW.has(t)) w("tk-k", t); else out += esc(t); }
      else { const set = KW_MAP[L] || C_KW; if (set.has(t)) w("tk-k", t); else out += esc(t); }
    } else out += esc(m[5]);
    if (m[0] === "") re.lastIndex++;
  }
  return out;
}
const ASM_STRONG_LINE = /^\s*(?:[A-Za-z_@?.$][\w@?.$]*:{1,2}\s*)?(?:(?:mov|movzx|movsx|push|pop|call|retn?|retf|jmp|je|jne|jz|jnz|ja|jae|jb|jbe|jg|jge|jl|jle|jc|jnc|js|jns|jo|jno|loop|loope|loopne|jcxz|lea|xor|add|sub|cmp|test|neg|inc|dec|shl|shr|sal|sar|rol|ror|rcl|rcr|int|xchg|div|idiv|mul|imul|syscall|sysenter|bswap|bt|bts|btr|btc|setz|setnz|cmovz|cmovnz)\s+(?:byte|word|dword|qword|ptr|short|near|far|offset|\[|@|0x[0-9a-f]+|[0-9]+[0-9a-f]*h\b|[re]?[abcd]x\b|[re]?[sd]i\b|[re]?[bs]p\b|[abcd][lh]\b|[cdefgs]s\b|[A-Za-z_.$][\w.$]*\s*(?:,|;|\[|$))|(?:and|or|in|out)\s+[^;\n]+,\s*[^;\n]+|(?:[A-Za-z_@?.$][\w@?.$]*\s+)?(?:equ|db|dw|dd|dq|dt|org|assume|segment|ends|proc|endp|macro|endm|include|includelib|extern|extrn|global|public|title)\b|\.(?:model|code|data|data\?|stack|386|386p|486|586|686|if|else|elseif|endif|while|endw|const|startup|exit|text|globl|byte|word|long|asciz|ascii)\b)/i;
const ASM_SOLO_LINE = /^\s*(?:[A-Za-z_@?.$][\w@?.$]*:{1,2}\s*(?:;.*)?|;.*|(?:nop|ret|retn|retf|iret|cli|sti|cld|std|clc|stc|cmc|cwd|cdq|cbw|hlt|pusha|popa|pushad|popad|pushf|popf|pushfd|popfd|lodsb|lodsw|lodsd|stosb|stosw|stosd|movsb|movsw|movsd|scasb|scasw|scasd|cmpsb|cmpsw|cmpsd|rep\s+\w+|leave|syscall|cpuid|rdtsc|sahf|lahf)\s*(?:;.*)?)$/i;
const C_STRONG_LINE = /^\s*(?:#\s*(?:include|define|ifdef|ifndef|endif|pragma|if|else)\b|(?:static\s+|const\s+|extern\s+|unsigned\s+)?(?:int|void|char|long|short|float|double|struct|typedef|enum)\s+[A-Za-z_]\w*\s*(?:\(|;|=|\[|\*)|return\b[^.]*;|printf\s*\(|fprintf\s*\(|malloc\s*\(|memcpy\s*\()/;
const VB_STRONG_LINE = /^\s*(?:(?:Private|Public)\s+)?(?:Sub|Function)\s+[A-Za-z_]\w*\s*\(|^\s*On\s+Error\s+(?:Resume\s+Next|GoTo)\b|^\s*(?:Dim|ReDim)\s+[A-Za-z_]\w*(?:\s+As\s+\w+|\s*\(|,|\s*:|\s*'|\s*$)|^\s*End\s+(?:Sub|Function|With|If|Select)\b|^\s*With\s+[A-Za-z_]\w*\.|^\s*Option\s+Explicit\b|CreateObject\s*\(|WScript\.|VBProject\./i;

function looksLikeProse(line) {
  const t = line.trim();
  if (!t || t.startsWith(";") || t.startsWith("//") || t.startsWith("/*")) return false;
  if (ASM_STRONG_LINE.test(t) || C_STRONG_LINE.test(t) || VB_STRONG_LINE.test(t)) return false;
  // Prose tends to have several space-separated lowercase words and sentence punctuation
  const words = t.match(/\b[a-z]{2,}\b/g) || [];
  return words.length >= 4 && !/[{};='"]/.test(t);
}

function highlightMixed(text) {
  const lines = text.split("\n");
  const out = new Array(lines.length);
  // Mark lines belonging to embedded ASM, C, or VBA/VBScript blocks
  let mode = null; // null | "asm" | "c" | "vb"
  for (let i = 0; i < lines.length; i++) {
    const l = lines[i];
    const tr = l.trim();
    if (!tr) { out[i] = ""; continue; }
    if (mode === "vb") {
      if (VB_STRONG_LINE.test(l) || tr.startsWith("'") || /^[-=_*]{6,}$/.test(tr) === false) {
        if (/^[-=_*]{6,}$/.test(tr)) { mode = null; out[i] = esc(l); continue; }
        if (!VB_STRONG_LINE.test(l) && looksLikeProse(l) && !/^\s*(?:If|For|Set|Do|Loop|While|Wend|Else|ElseIf|Next|Exit|Call|MsgBox|Shell|Application\.|CommandBars|KeyBindings|\.)/i.test(l)) {
          mode = null; out[i] = esc(l); continue;
        }
        out[i] = tokenize(l, "vb");
        if (/^\s*End\s+(?:Sub|Function)\b/i.test(l) && (i + 1 >= lines.length || !lines[i + 1].trim() || looksLikeProse(lines[i + 1]))) mode = null;
        continue;
      }
      mode = null; out[i] = esc(l); continue;
    }
    if (mode === "asm") {
      if (ASM_STRONG_LINE.test(l) || ASM_SOLO_LINE.test(l)) { out[i] = tokenize(l, "asm"); continue; }
      if (looksLikeProse(l) || /^[-=_*]{6,}$/.test(tr)) { mode = null; out[i] = esc(l); continue; }
      // short ambiguous line inside an asm block (e.g. "end main")
      out[i] = tokenize(l, "asm");
      continue;
    }
    if (mode === "c") {
      if (looksLikeProse(l)) { mode = null; out[i] = esc(l); continue; }
      out[i] = tokenize(l, "c");
      if (/^}\s*$/.test(tr) && (i + 1 >= lines.length || !lines[i + 1].trim() || looksLikeProse(lines[i + 1]))) mode = null;
      continue;
    }
    // Not currently in a block: detect entry
    if (VB_STRONG_LINE.test(l)) {
      mode = "vb";
      out[i] = tokenize(l, "vb");
    } else if (ASM_STRONG_LINE.test(l)) {
      mode = "asm";
      out[i] = tokenize(l, "asm");
    } else if (/^\s*;/.test(l)) {
      // only color leading `;` comments if an ASM line follows soon
      let found = false;
      for (let j = i + 1; j < Math.min(lines.length, i + 18); j++) {
        if (ASM_STRONG_LINE.test(lines[j])) { found = true; break; }
        if (lines[j].trim() && !/^\s*;/.test(lines[j])) break;
      }
      if (found) { mode = "asm"; out[i] = tokenize(l, "asm"); }
      else out[i] = esc(l);
    } else if (C_STRONG_LINE.test(l)) {
      mode = "c";
      out[i] = tokenize(l, "c");
    } else {
      out[i] = esc(l);
    }
  }
  return out.join("\n");
}

export function highlight(text, name) {
  const L = lang(name);
  if (!L) return highlightMixed(text);
  return text.split("\n").map(l => tokenize(l, L)).join("\n");
}
// ANSI SGR -> HTML (for .ans files)
export function ansiToHtml(text) {
  const pal = ["#000", "#a00", "#0a0", "#a50", "#00a", "#a0a", "#0aa", "#aaa", "#555", "#f55", "#5f5", "#ff5", "#55f", "#f5f", "#5ff", "#fff"];
  let fg = 7, bg = 0, bold = false, out = "";
  const parts = text.split(/\x1b\[([0-9;]*)m/);
  const strip = s => esc(s.replace(/\x1b\[[0-9;?]*[A-Za-ln-z]/g, ""));
  for (let i = 0; i < parts.length; i++) {
    if (i % 2 === 0) { if (parts[i]) out += `<span style="color:${pal[bold && fg < 8 ? fg + 8 : fg]};background:${pal[bg]}">${strip(parts[i])}</span>`; }
    else for (const c of (parts[i] || "0").split(";").map(Number)) {
      if (c === 0) { fg = 7; bg = 0; bold = false; } else if (c === 1) bold = true; else if (c === 22) bold = false;
      else if (c >= 30 && c <= 37) fg = c - 30; else if (c >= 40 && c <= 47) bg = c - 40;
      else if (c >= 90 && c <= 97) fg = c - 90 + 8;
    }
  }
  return out;
}
