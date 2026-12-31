"use strict";

// Optional replication under Skulpt. Standard CPython uses reproduce.py.
async function replay(Sk, standard, sources, expected) {
    const modules = Object.assign({}, standard);
    for (const [name, source] of Object.entries(sources)) {
        modules["src/lib/" + name] = source;
    }
    let output = "";
    Sk.configure({
        __future__: Sk.python3,
        execLimit: 300000,
        read(name) {
            if (typeof modules[name] !== "string") throw new Error("Missing module " + name);
            return modules[name];
        },
        output(chunk) { output += chunk; }
    });
    const names = [...sources["test_model.py"].matchAll(/^    def (test_\w+)\(self\):/gm)];
    if (names.length === 0) throw new Error("No model tests");
    const lines = ["import json", "from test_model import ModelTests"];
    for (const [, name] of names) {
        lines.push("test = ModelTests()", "test." + name + "()",
                   "assert test.assertFailed == 0, '" + name + "'");
    }
    lines.push("from study01 import evidence", "from finite import certificate",
               "result = evidence()", "result['certificate'] = certificate()",
               "print(json.dumps(result))");
    await Sk.misceval.asyncToPromise(() =>
        Sk.importMainWithBody("replication", false, lines.join("\n") + "\n", true));
    const ordered = value => {
        if (Array.isArray(value)) return value.map(ordered);
        if (value === null || typeof value !== "object") return value;
        return Object.fromEntries(Object.keys(value).sort().map(k => [k, ordered(value[k])]));
    };
    const bytes = JSON.stringify(ordered(JSON.parse(output))) + "\n";
    if (bytes !== expected) throw new Error("The evidence differs");
    return {tests: names.length, bytes: bytes.length, match: true};
}

if (typeof module !== "undefined" && require.main === module) {
    const fs = require("fs");
    const read = name => fs.readFileSync(name, "utf8");
    const Sk = require("skulpt");
    const sources = {};
    for (const name of ["console_core/event_matrix.py", "console_core/decision_engine.py",
                        "backend/handoff.py", "research/study01.py", "research/finite.py",
                        "research/test_model.py"]) {
        sources[name.split("/").pop()] = read(name);
    }
    replay(Sk, Sk.builtinFiles.files, sources, read("research/evidence.json"))
        .then(result => console.log(JSON.stringify(result)))
        .catch(error => { console.error(String(error)); process.exitCode = 1; });
}
