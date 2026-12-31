"use strict";

// Deterministic, offline typesetting. All byte offsets below assume ASCII.
const LISTINGS = [
    "console_core/event_matrix.py",
    "console_core/decision_engine.py",
    "backend/handoff.py",
    "research/study01.py",
    "research/finite.py",
    "research/test_model.py",
    "console_core/observations.py",
    "backend/transfer.py",
    "research/test_transport.py",
    "research/reproduce.py",
    "research/replay.js",
    "research/unpack.py",
    "research/book.js",
    "research/identity.py",
    "research/audit.js",
];
const ASSETS = LISTINGS.concat(["research/manuscript.md", "research/notes.json",
                                "research/evidence.json", "research/identity.json", "LICENSE"]);
const NAVY = "0.055 0.122 0.196";
const MUTED = "0.276 0.344 0.416";
const TEAL = "0.0 0.393 0.398";
const AMBER = "0.68 0.245 0.071";
const PALE = "0.92 0.955 0.957";
const LINE = "0.79 0.852 0.86";
const WHITE = "1 1 1";
const MONO = "F3";
const CODE = String.fromCharCode(96).repeat(3);

function insist(ok, message) {
    if (!ok) throw new Error(message);
}

function label(n) {
    return String(n).padStart(2, "0");
}

function escapePDF(s) {
    return String(s).replace(/[\\()]/g, c => "\\" + c);
}

function symbols(name, source) {
    const names = [];
    const parents = [];
    const lines = source.trimEnd().split("\n");
    lines.forEach((line, i) => {
        if (name.endsWith(".py")) {
            const found = /^( *)(?:class|def) (\w+)/.exec(line);
            if (!found) return;
            const depth = found[1].length;
            while (parents.length && parents[parents.length - 1].depth >= depth) parents.pop();
            parents.push({name: found[2], depth});
            let at = i;
            while (at && lines[at - 1].trimStart().startsWith("@")) at--;
            names.push({name: parents.map(p => p.name).join("."), at});
        } else {
            const f = /^(?:async )?function (\w+)\(/.exec(line);
            const arrow = /^\s*const (\w+) = (?:\w+|\([^)]*\)) =>/.exec(line);
            const method = /^\s+(read|output)\(\w+\) \{/.exec(line);
            if (f || arrow) names.push({name: (f || arrow)[1], at: i});
            if (method) names.push({name: "config." + method[1], at: i});
        }
    });
    return names;
}

function catalog(files, notes, digest) {
    insist(Object.keys(notes).length === LISTINGS.length, "unexpected annotation file");
    return LISTINGS.map((name, i) => {
        const source = files[name];
        const lines = source.trimEnd().split("\n");
        const book = notes[name];
        const groups = symbols(name, source);
        const keys = ["_", ...groups.map(g => g.name)];
        insist(new Set(keys).size === keys.length, "duplicate symbol in " + name);
        for (const key of keys) {
            insist(book && book[key] && book[key].length > 30, "missing note " + name + " " + key);
        }
        insist(Object.keys(book).every(k => keys.includes(k)), "obsolete notes in " + name);
        const sections = [{name: "_", at: 0}, ...groups];
        sections.forEach((s, k) => {
            s.end = k + 1 < sections.length ? sections[k + 1].at : lines.length;
            s.note = book[s.name];
        });
        return {name, ordinal: label(i + 1), lines, sections, sha: digest(source)};
    });
}

function markdown(files, listings) {
    const output = [files["research/manuscript.md"].trimEnd(), "", "## Source atlas", "",
        "Each entry gives the role of a structure and its first source line. " +
        "The complete listing follows the commentary. The PDF also embeds the exact files.", ""];
    for (const entry of listings) {
        const language = entry.name.endsWith(".js") ? "javascript" : "python";
        output.push("## Appendix " + entry.ordinal + " / " + entry.name, "",
                    entry.sections[0].note, "", "SHA-256  " + entry.sha, "");
        for (const s of entry.sections.slice(1)) {
            output.push("**L" + (s.at + 1) + " / " + s.name + "**", "", s.note, "");
        }
        output.push(CODE + language, files[entry.name].trimEnd(), CODE, "");
    }
    return output.join("\n");
}

function width(text, size, font) {
    if (font === MONO || font === "F5") return text.length * size * 0.6;
    const lower = [444,500,444,500,444,333,500,500,278,278,500,278,778,
                   500,500,500,500,333,389,278,500,500,722,500,500,444];
    const upper = [722,667,667,722,611,556,722,722,333,389,722,611,889,
                   722,722,556,722,667,556,611,722,722,944,722,722,611];
    let units = 0;
    for (const c of text) {
        const n = c.charCodeAt(0);
        if (font === "F2") {
            if (n >= 97 && n <= 122) units += lower[n - 97];
            else if (n >= 65 && n <= 90) units += upper[n - 65];
            else if (" ,.'".includes(c)) units += 260;
            else units += 510;
        } else {
            units += " .,:;ijl'".includes(c) ? 320 : ("mwMW@%".includes(c) ? 970 :
                     ("ABCDEFGHIJKLMNOPQRSTUVWXYZ".includes(c) ? 755 : 612));
        }
    }
    return size * units / 1000;
}

function wrap(text, size, font, available) {
    const result = [];
    let current = "";
    for (const word of text.split(/\s+/)) {
        const trial = current ? current + " " + word : word;
        if (current && width(trial, size, font) > available) {
            result.push(current);
            current = word;
        } else current = trial;
    }
    if (current) result.push(current);
    return result;
}

function page(tag) {
    return {tag, commands: [], links: [], rows: 0};
}

function box(p, x, y, w, h, color) {
    insist(x >= 0 && y >= 0 && x + w <= 612 && y + h <= 792, "rectangle bounds");
    const rect = [x, 792 - y - h, w, h].map(n => Number(n.toFixed(2)));
    p.commands.push(color + " rg " + rect.join(" ") + " re f");
}

function write(p, x, y, text, size = 11, font = "F1", color = NAVY, max = 564 - x) {
    if (!text) return;
    const scale = Math.min(size, Math.floor(max * 100 / width(text, 1, font)) / 100);
    insist(y > 0 && y < 792 && x >= 0 && scale >= 6.6, "text bounds " + text.slice(0, 65));
    p.commands.push(color + " rg BT /" + font + " " + scale + " Tf " + x + " " +
                    (792 - y).toFixed(2) + " Td (" + escapePDF(text) + ") Tj ET");
    p.rows++;
}

function section(book, title, tag) {
    book.index.push({title, number: book.pages.length + 1, tag});
    book.current = page(tag);
    book.pages.push(book.current);
    book.top = 74;
}

function room(book, height) {
    if (book.top + height > 732) {
        const tag = book.current.tag;
        book.current = page(tag);
        book.pages.push(book.current);
        book.top = 67;
    }
    insist(book.top + height <= 732, "block taller than page");
}

function prose(book, text, style = "normal") {
    const note = style === "note";
    const quote = style === "quote";
    const font = quote ? "F4" : (note ? "F1" : "F2");
    const bib = style === "reference";
    const size = bib ? 11.65 : (quote ? 12 : (note ? 9.5 : 12.25));
    const step = bib ? 14.9 : (quote ? 16 : (note ? 12.6 : 15.8));
    const lines = wrap(text, size, font, quote ? 455 : (note ? 474 : 476));
    const height = lines.length * step + (quote ? 24 : (note ? 7 : 10));
    room(book, height);
    if (quote) {
        box(book.current, 58, book.top - 3, 495, height - 7, PALE);
        box(book.current, 58, book.top - 3, 3, height - 7, TEAL);
        book.top += 4;
    }
    for (const line of lines) {
        write(book.current, quote || note ? 74 : 62, book.top + size, line, size, font,
              note ? MUTED : NAVY);
        book.top += step;
    }
    book.top += quote ? 20 : (note ? 7 : 10);
}

function block(book, lines) {
    room(book, lines.length * 13 + 22);
    box(book.current, 58, book.top, 495, lines.length * 13 + 13, PALE);
    book.top += 6;
    for (const line of lines) {
        write(book.current, 70, book.top + 10, line, 9.25, MONO, NAVY, 472);
        book.top += 13;
    }
    book.top += 16;
}


function cover(title) {
    const p = page("Cover");
    const aqua = "0.416 0.86 0.81";
    const sky = "0.718 0.808 0.855";
    const gold = "0.991 0.708 0.357";
    box(p, 0, 0, 612, 792, NAVY);
    write(p, 52, 61, "FREE COMPUTATION", 11, "F4", WHITE);
    write(p, 412, 61, "SYSTEMS RESEARCH   01", 9.5, MONO, aqua);
    box(p, 52, 80, 508, 1, sky);
    write(p, 52, 128, "THE LIVING SYSTEM    /    VOLUME I", 11, MONO, aqua);
    const words = ["Trinity:", "Conversional Processing and",
                   "the Preservation of Computational",
                   "Identity Through Total",
                   "Operating System Replacement"];
    insist(words.join(" ") === title, "check cover line breaks");
    words.forEach((s, i) => write(p, 50, 212 + i * 42, s, i ? 33 : 57, i ? "F2" : "F4", WHITE, 510));
    write(p, 53, 435, "by Free Computation", 17, "F2", sky);
    for (let i = 0; i < 7; i++) {
        const x = 53 + i * 74;
        for (let n = 0; n < 7; n++) {
            box(p, x, 508 + n * 10, 62, 6, n <= i ? aqua : "0.202 0.306 0.382");
        }
        write(p, x + 25, 602, label(i + 1), 10, MONO, sky);
    }
    box(p, 53, 540, 506, 2, gold);
    write(p, 53, 638, "THE SHIP OF THESEUS EXPERIMENT", 10, "F4", aqua);
    write(p, 53, 660, "Seven stages of replacement. One continuing computation.", 14, "F2", WHITE);
    box(p, 52, 697, 508, 1, sky);
    write(p, 52, 726, "Study 01   /   The Handoff", 12, "F4", WHITE);
    write(p, 355, 726, "WORKING DRAFT   /   DEC 2026", 10, MONO, gold);
    return p;
}

function contents(book) {
    const groups = [book.index.slice(0, 15), book.index.slice(15)];
    groups.forEach((entries, i) => {
        const p = book.pages[i + 1];
        const step = Math.min(28, Math.floor(567 / entries.length));
        insist(step >= 16, "extend the contents");
        write(p, 58, 93, i ? "The Handoff and the source atlas" : "The research program", 24, "F4");
        write(p, 59, 121, "CONTENTS    " + label(i + 1) + " / 02", 10, MONO, TEAL);
        entries.forEach((entry, j) => {
            const y = 153 + step * j;
            if (entry.tag.startsWith("A")) box(p, 55, y - 12, 499, step - 1, PALE);
            write(p, 61, y, entry.tag, 9, "F5", TEAL, 35);
            write(p, 105, y, entry.title, 10.5, "F1", NAVY, 396);
            write(p, 518, y, String(entry.number).padStart(3), 10.5, "F5", NAVY);
            p.links.push({x: 55, y: y - 12, w: 499, h: step - 1, dest: entry.number});
        });
        if (!i) {
            box(p, 58, 602, 494, 1, LINE);
            write(p, 60, 635, "HOW TO READ THIS EDITION", 10, MONO, TEAL);
            write(p, 60, 661, "Study 01 reports model results. The full experiment is proposed.", 13, "F2");
            write(p, 60, 682, "The source atlas explains each file. The PDF includes the kit.", 13, "F2");
        }
    });
}

function ink(p, n, total) {
    box(p, 55, 46, 500, 0.8, LINE);
    box(p, 55, 748, 500, 0.8, LINE);
    write(p, 56, 35, "TRINITY    /    THE LIVING SYSTEM", 9, "F5", TEAL);
    write(p, 365, 35, p.tag, 9, MONO, MUTED, 189);
    write(p, 56, 767, "FREE COMPUTATION   /   RESEARCH DRAFT", 8.5, MONO, MUTED);
    write(p, 363, 767, "CONTENTS", 8.5, "F5", TEAL);
    write(p, 462, 767, String(n).padStart(3, "0") + "   /   " + total, 9, "F5");
    const volume = p.tag.startsWith("A") || (p.tag[0] === "C" && Number(p.tag.slice(1)) > 15);
    p.links.push({x: 357, y: 755, w: 58, h: 16, dest: volume ? 3 : 2});
}

function figure(book, name, evidence, identity) {
    const captions = {
        identity: "Same replies, different instance histories",
        witness: "Requested delay in seconds at the twentieth frame",
        curve: "Ambiguous endings by length",
        handoff: "One published result per observation",
        routing: "Which worker supplied each result at cut 24?"
    };
    const heights = {identity: 122, witness: 107, curve: 149, handoff: 122, routing: 143};
    const h = heights[name];
    insist(h, "unknown figure " + name);
    room(book, h + 12);
    const p = book.current;
    const y = book.top;
    box(p, 58, y, 496, h, PALE);
    write(p, 71, y + 17, "FIG " + label(++book.figures), 9, "F5", TEAL);
    write(p, 130, y + 17, captions[name], 10, "F4");
    if (name === "identity") {
        const series = [identity.continuous_history, identity.replay_history];
        series.forEach((rows, i) => {
            const line = y + 59 + 22 * i;
            write(p, 71, line, i ? "Restarted" : "Continuous", 10, "F1");
            rows.forEach(([n, , instance]) => {
                const x = 152 + 12 * (n - 1);
                const color = instance === 1 ? TEAL : AMBER;
                box(p, x, line - 11, 11, 14, color);
                write(p, x + 3, line - 1, String(instance), 8, "F5", WHITE);
            });
        });
        write(p, 152, y + 37, "Instance at each challenge, numbered from 1 to 32", 9, MONO, MUTED);
        write(p, 71, y + 108, "Replies agree. Each new instance replays the prefix.", 10, "F1");
    } else if (name === "witness") {
        const values = evidence.witness.rows[19].slice(7);
        values.forEach((seconds, i) => {
            const line = y + 40 + 22 * i;
            write(p, 72, line + 5, i ? "B" : "A", 10, "F5");
            box(p, 103, line - 6, 3 * seconds, 12, i ? TEAL : AMBER);
            write(p, 112 + 3 * seconds, line + 4, seconds + " s", 10, "F5");
        });
        write(p, 72, y + 92, "Inputs 2 through 20 agree. Only the initial memory reading differs.", 10, "F1");
    } else if (name === "curve") {
        evidence.certificate.rows.forEach(([n, , ambiguous, remaining]) => {
            const x = 85 + (n - 1) * 23;
            box(p, x, y + 102 - 2 * ambiguous, 8, 2 * ambiguous, AMBER);
            box(p, x + 8, y + 102 - 2 * remaining, 8, 2 * remaining, TEAL);
            write(p, x + 2, y + 115, label(n), 8, MONO);
            write(p, x + 1, y + 32, String(ambiguous).padStart(2), 8, "F5", AMBER);
        });
        box(p, 81, y + 102, 463, 0.6, MUTED);
        write(p, 70, y + 135, "Different outputs (counts above bars)", 9, "F4", AMBER);
        write(p, 320, y + 135, "Different successor states", 9, "F4", TEAL);
    } else if (name === "routing") {
        const rows = evidence.campaign.rows.filter(row => row[0] === 24);
        rows.forEach((row, i) => {
            const line = y + 50 + 18 * i;
            write(p, 70, line, row[1], 9, MONO);
            row[5].split("").forEach((who, k) => {
                const x = 153 + k * 12;
                box(p, x, line - 10, 11, 13, who === "A" ? NAVY : TEAL);
                write(p, x + 3, line, who, 8, MONO, WHITE);
            });
        });
        box(p, 440, y + 35, 1, 77, AMBER);
        write(p, 398, y + 31, "24 | 25", 9, MONO, AMBER);
        write(p, 71, y + 130, "A   original", 9, "F5");
        write(p, 153, y + 130, "B   replacement", 9, "F5", TEAL);
        write(p, 325, y + 130, "32 observations per row", 9, MONO, MUTED);
    } else {
        ["Input", "Original", "Compare", "Publish"].forEach((s, i) => {
            const x = 73 + 124 * i;
            box(p, x, y + 33, 93, 21, i === 3 ? TEAL : NAVY);
            write(p, x + 12, y + 47, s, 10, "F4", WHITE);
            if (i !== 3) write(p, x + 98, y + 47, "->", 10, "F5", TEAL);
        });
        write(p, 73, y + 76, "Control   ------>   full reply checked at each position", 10, MONO);
        write(p, 73, y + 94, "Candidate  ----->   replay at cut, then compare each new reply", 10, MONO);
        write(p, 73, y + 111, "A rejected reply is dropped. The original stays current.", 9, "F1", TEAL);
    }
    book.top += h + 12;
}


function chapter(book, raw, index, evidence, identity) {
    const [title, ...lines] = raw.trimEnd().split("\n");
    const tag = "C" + label(index + 1);
    section(book, title, tag);
    const part = index < 15 ? "RESEARCH PROGRAM" : "STUDY 01";
    write(book.current, 59, 79, tag + "   /   " + part, 9, "F5", TEAL);
    write(book.current, 58, 108, title, 22, "F4", NAVY, 495);
    book.top = 126;
    let code = null;
    for (const rawLine of lines) {
        if (rawLine.startsWith(CODE)) {
            if (code) {
                block(book, code);
                code = null;
            } else code = [];
            continue;
        }
        if (code) {
            code.push(rawLine);
            continue;
        }
        if (!rawLine.trim()) continue;
        const fig = /^<!-- FIGURE (\w+) -->$/.exec(rawLine);
        if (fig) {
            figure(book, fig[1], evidence, identity);
            continue;
        }
        if (rawLine.startsWith("### ")) {
            room(book, 94);
            write(book.current, 61, book.top + 15, rawLine.slice(4), 12, "F4", TEAL);
            book.top += 23;
            continue;
        }
        const urls = [];
        const line = rawLine.replace(/\[([^\]]+)\]\((https?:\/\/[^)]+)\)/g, (_, label, url) => {
            urls.push(url);
            return label;
        });
        const lead = /^\*\*(.+?)\*\* (.+)$/.exec(line);
        if (lead && /^\d+ \//.test(lead[1])) {
            const note = lead[2];
            room(book, 23 + wrap(note, 12.25, "F2", 476).length * 15.8 + 10);
            write(book.current, 61, book.top + 13, lead[1], 10.5, "F4", TEAL, 488);
            book.top += 18;
            prose(book, note);
            continue;
        }
        if (urls.length) {
            const length = wrap(line, 11.65, "F2", 476).length * 14.9 + 10;
            room(book, length);
            const y = book.top;
            prose(book, line, "reference");
            urls.forEach((url, i) => {
                const w = 484 / urls.length;
                const x = 59 + i * w;
                book.current.links.push({x, y, w, h: length - 3, url});
                box(book.current, x, y + length - 6, w - 5, 0.5, LINE);
            });
        } else if (line.startsWith("> ")) prose(book, line.slice(2), "quote");
        else prose(book, line.replace(/\*\*/g, ""));
    }
    insist(code === null, "open code fence");
}

function appendix(book, entry) {
    const tag = "A" + entry.ordinal;
    section(book, entry.name, tag);
    write(book.current, 59, 79, tag + "   /   SOURCE ATLAS", 9, "F5", TEAL);
    write(book.current, 58, 106, entry.name, 17, "F5");
    write(book.current, 60, 126, "SHA-256  " + entry.sha, 9.4, MONO, MUTED);
    book.top = 144;
    for (const s of entry.sections) {
        const count = wrap(s.note, 9.5, "F1", 474).length;
        const heading = s.name === "_" ? "Module and inputs" : s.name;
        const n = Math.min(13, s.end - s.at);
        room(book, 32 + 12.6 * count + n * 10.6);
        box(book.current, 58, book.top, 496, 0.7, LINE);
        write(book.current, 60, book.top + 14, "L" + (s.at + 1), 9.2, "F5", AMBER, 40);
        write(book.current, 109, book.top + 14, heading, 10.1, "F5", TEAL, 440);
        book.top += 19;
        prose(book, s.note, "note");
        for (let i = s.at; i < s.end; i++) {
            const line = entry.lines[i];
            if (i === entry.lines.length - 19) room(book, 19 * 10.6);
            if (line === "" && book.top + 21.2 > 732) continue;
            room(book, 10.6);
            const p = book.current;
            write(p, 50, book.top + 8.2, String(i + 1).padStart(4), 7.3, MONO, MUTED, 22);
            box(p, 72, book.top, 0.7, 10.6, LINE);
            const accent = /^ *(#|\/\/)/.test(line);
            write(p, 78, book.top + 8.2, line, 8.2, MONO, accent ? TEAL : NAVY, 483);
            book.top += 10.6;
        }
        book.top += 8;
    }
}

function stream(data, fields = "") {
    return "<< /Length " + data.length + " " + fields + ">>\nstream\n" + data + "\nendstream";
}

function attachment(name, source, digest) {
    const hex = [];
    for (let i = 0; i < source.length; i += 48) {
        let line = "";
        for (const c of source.slice(i, i + 48)) line += c.charCodeAt(0).toString(16).padStart(2, "0");
        hex.push(line);
    }
    const mark = "%TRINITY01 " + name + " " + source.length + " " + digest(source);
    return mark + "\n" + stream(hex.join("\n") + ">", "/Type /EmbeddedFile /Filter /ASCIIHexDecode ");
}

function serialize(book, files, digest, title) {
    const objects = [null];
    const add = data => objects.push(data) - 1;
    const ref = number => number + " 0 R";
    const root = add(null);
    const pages = add(null);
    const outlines = add(null);
    const fonts = ["Helvetica", "Times-Roman", "Courier", "Helvetica-Bold", "Courier-Bold"];
    const resources = fonts.map((face, i) => {
        const obj = add("<< /Type /Font /Subtype /Type1 /BaseFont /" + face + " >>");
        return "/F" + (i + 1) + " " + ref(obj);
    }).join(" ");
    const ids = book.pages.map(() => add(null));
    const target = n => "[" + ref(ids[n - 1]) + " /Fit]";
    book.pages.forEach((p, i) => {
        const content = add(stream(p.commands.join("\n")));
        const links = p.links.map(a => {
            const points = [a.x, 792 - a.y - a.h, a.x + a.w, 792 - a.y];
            const action = a.url ? "/A << /S /URI /URI (" + escapePDF(a.url) + ") >>" :
                                   "/Dest " + target(a.dest);
            const rect = points.map(x => x.toFixed(2)).join(" ");
            return ref(add("<< /Type /Annot /Subtype /Link /Rect [" + rect +
                           "] /Border [0 0 0] " + action + " >>"));
        });
        objects[ids[i]] = "<< /Type /Page /Parent " + ref(pages) +
            " /MediaBox [0 0 612 792] /Resources << /Font << " + resources + " >> >>" +
            " /Contents " + ref(content) + " /Annots [" + links.join(" ") + "] >>";
    });
    objects[pages] = "<< /Type /Pages /Count " + ids.length + " /Kids [" + ids.map(ref).join(" ") + "] >>";
    const marks = book.index.map(() => add(null));
    book.index.forEach((e, i) => {
        const prev = i ? " /Prev " + ref(marks[i - 1]) : "";
        const next = i + 1 < marks.length ? " /Next " + ref(marks[i + 1]) : "";
        objects[marks[i]] = "<< /Title (" + escapePDF(e.tag + "   " + e.title) + ") /Parent " +
                            ref(outlines) + prev + next + " /Dest " + target(e.number) + " >>";
    });
    objects[outlines] = "<< /Type /Outlines /First " + ref(marks[0]) +
                        " /Last " + ref(marks[marks.length - 1]) + " /Count " + marks.length + " >>";
    const names = ASSETS.map(name => [name.replace(/\//g, "__"), name]).sort();
    const entries = names.map(([flat, name]) => {
        const file = add(attachment(name, files[name], digest));
        const spec = add("<< /Type /Filespec /F (" + flat + ") /Desc (" + name +
                         ") /EF << /F " + ref(file) + " >> >>");
        return "(" + flat + ") " + ref(spec);
    });
    const info = add("<< /Title (" + escapePDF(title) + ") /Author (Free Computation)" +
                     " /Subject (The Living System / Volume I / Study 01) >>");
    objects[root] = "<< /Type /Catalog /Pages " + ref(pages) + " /Outlines " + ref(outlines) +
                    " /Names << /EmbeddedFiles << /Names [" + entries.join(" ") + "] >> >> >>";
    let pdf = "%PDF-1.7\n";
    const offsets = ["0000000000 65535 f "];
    for (let i = 1; i < objects.length; i++) {
        insist(objects[i], "unresolved object " + i);
        offsets.push(String(pdf.length).padStart(10, "0") + " 00000 n ");
        pdf += i + " 0 obj\n" + objects[i] + "\nendobj\n";
    }
    const start = pdf.length;
    pdf += "xref\n0 " + objects.length + "\n" + offsets.join("\n") + "\n";
    pdf += "trailer\n<< /Size " + objects.length + " /Root " + ref(root) + " /Info " + ref(info) +
           " >>\nstartxref\n" + start + "\n%%EOF\n";
    insist(pdf.length <= 4000000 && !/[^\x20-\x7e\n]/.test(pdf), "PDF kit bounds");
    return pdf;
}

function build(files, digest) {
    for (const name of ASSETS) {
        const data = files[name];
        insist(data && data.endsWith("\n") && !/[^\x20-\x7e\n]/.test(data), "source encoding " + name);
    }
    const listings = catalog(files, JSON.parse(files["research/notes.json"]), digest);
    const manuscript = files["research/manuscript.md"];
    const evidence = JSON.parse(files["research/evidence.json"]);
    const identity = JSON.parse(files["research/identity.json"]);
    const title = manuscript.split("\n")[0].slice(2);
    const book = {index: [], pages: [cover(title), page("CONTENTS I"), page("CONTENTS II")], figures: 0};
    const chapters = manuscript.split(/^## /m).slice(1);
    chapters.forEach((s, i) => chapter(book, s, i, evidence, identity));
    for (const item of listings) appendix(book, item);
    contents(book);
    book.pages.forEach((p, i) => {
        insist(p.rows > 0, "empty page " + (i + 1));
        if (i > 0) ink(p, i + 1, book.pages.length);
    });
    const stats = {pages: book.pages.length, chapters: chapters.length, figures: book.figures,
                   listings: listings.length, attachments: ASSETS.length,
                   structures: listings.reduce((n, e) => n + e.sections.length - 1, 0)};
    return {pdf: serialize(book, files, digest, title), md: markdown(files, listings), stats};
}

if (typeof module !== "undefined" && require.main === module) {
    const fs = require("fs");
    const path = require("path");
    const crypto = require("crypto");
    const root = path.dirname(__dirname);
    const files = {};
    for (const name of ASSETS) files[name] = fs.readFileSync(path.join(root, name), "utf8");
    const result = build(files, s => crypto.createHash("sha256").update(s).digest("hex"));
    for (const type of ["pdf", "md"]) {
        const target = path.join(__dirname, "the-living-system." + type);
        if (process.argv.length === 3 && process.argv[2] === "--check") {
            insist(fs.readFileSync(target, "utf8") === result[type], "stale " + target);
        } else {
            insist(process.argv.length === 2, "expected no arguments or --check");
            fs.writeFileSync(target, result[type], "utf8");
        }
    }
    console.log(JSON.stringify(result.stats));
}
