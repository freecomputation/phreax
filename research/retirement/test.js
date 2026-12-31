"use strict";

const {verify, expect} = require("./verify");
const {checkAll, platform, summary} = require("./lab");

function test(read, digest) {
    const results = checkAll(read, digest);
    const stats = summary(results);
    expect(stats.boots === 7 && stats.trials === 42 && stats.requests === 2313 &&
           stats.service_processes === 1104 && stats.injected_exits === 26 &&
           stats.longest_streak === 1000, "trial totals");
    const plan = JSON.parse(read("trials.json")).recovery;
    let rejected = 0;
    function reject(label, edit) {
        const record = JSON.parse(read("evidence/recovery.json"));
        const index = prefix => {
            const n = record.lines.findIndex(s => s.startsWith(prefix));
            expect(n >= 0, "missing mutation target " + label);
            return n;
        };
        const field = (prefix, k, value) => {
            const n = index(prefix);
            const words = record.lines[n].split(" ");
            const old = words[k];
            words[k] = String(value);
            expect(old !== words[k], "ineffective mutation " + label);
            record.lines[n] = words.join(" ");
        };
        edit(record, index, field);
        try {
            verify(record, plan, digest);
        } catch {
            rejected++;
            return;
        }
        throw Error("accepted " + label);
    }
    reject("wrong account", (r, i, f) => f("CLIENT", 2, 0));
    reject("reopened file", (r, i, f) => f("MEASURE 25 ", 5, 0));
    reject("new client", (r, i, f) => f("MEASURE 25 ", 6, 1));
    reject("guest clock", (r, i, f) => f("ACK NEW 12 ", 8, "0.00"));
    reject("observer clock", (r, i) => { r.times[i("ACK NEW 12 ")] = -1; });
    reject("zero descriptors", (r, i, f) => f("MEASURE 25 ", 4, 0));
    reject("bad restore", (r, i, f) => f("READY ", 6, 1));
    reject("wrong exit", (r, i, f) => f("REAP 2 ", 3, 0));
    reject("unreaped service", (r, i) => {
        const n = i("REAP 2 ");
        r.lines.splice(n, 1);
        r.times.splice(n, 1);
    });
    reject("repeated write", (r, i, f) => f("ACK SEEN ", 1, "NEW"));
    reject("lost write", (r, i, f) => f("ACK NEW 25 ", 1, "SEEN"));
    reject("wrong running sum", (r, i, f) => f("ACK NEW 25 ", 4, 1));
    reject("log content", r => {
        const n = r.lines.findIndex(line => line.endsWith("  effects"));
        r.lines[n] = "0".repeat(64) + "  effects";
    });
    reject("network traffic", r => { r.network_frames++; });
    reject("truncated", r => { r.times.pop(); r.lines.pop(); });
    reject("extra event", r => { r.times.push(r.times.at(-1)); r.lines.push("ACK"); });
    return {...stats, rejected};
}

if (require.main === module) {
    const fs = require("fs");
    const path = require("path");
    const read = name => fs.readFileSync(path.join(__dirname, name), "utf8");
    console.log(JSON.stringify(test(read, platform().digest)));
}

module.exports = {test};
