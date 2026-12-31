"use strict";

// Independent binary evaluator. Bits are consumed most significant first.
// Healthy fixed signals, no expiry, no sleep, one boot. No Trinity imports.
function result(word, length) {
    let lastLow = -1;
    let lastChange = 0;
    let previous = -1;
    let event = 0;
    for (let i = 0; i < length; i++) {
        const prefix = word >>> (length - i - 1);
        const good = prefix & 1;
        if (!good) lastLow = i;
        let waiting = 0;
        if (good && lastLow >= 0 && i - lastLow < 3) {
            const adjacent = prefix ^ (prefix >>> 1);
            let changes = 0;
            for (let k = 0; k < Math.min(i, 7); k++) changes += (adjacent >>> k) & 1;
            const required = changes >= 3 ? 3 : 2;
            waiting = Math.max(0, required - (i - lastLow));
        }
        // 0 means low, 1 ready, 2 and 3 have one or two confirmations left.
        const state = good ? 1 + waiting : 0;
        event = 0;
        if (state !== previous) {
            lastChange = i;
            if (previous < 0) event = 1;
            else if (previous === 1) event = 2;
            else event = state === 1 ? 3 : 4;
        }
        previous = state;
    }
    const quiet = length - 1 - lastChange;
    const delay = previous > 1 ? 5 : quiet >= 12 ? 120 : quiet >= 4 ? 60 : 30;
    return previous * 10000 + event * 1000 + delay;
}

function pairs(width) {
    // A one-bit prefix is sufficient to exhibit a difference when one is found.
    // A negative result here covers only these two possible prefix histories.
    const differences = [];
    const limit = 2 ** width;
    for (let suffix = 0; suffix < limit; suffix++) {
        const left = result(suffix, width + 1);
        const right = result(limit + suffix, width + 1);
        if (left !== right) {
            differences.push([suffix.toString(2).padStart(width, "0"), left, right]);
        }
    }
    return differences;
}

function audit(data) {
    const suffix = data.witness.common_suffix;
    if (suffix !== "11110" + "1".repeat(14)) throw new Error("unexpected challenge");
    const words = [0, 1].map(n => parseInt(String(n) + suffix, 2));
    const events = [null, "observed", "defer", "resume", "update"];
    const check = (x, y) => {
        if (JSON.stringify(x) !== JSON.stringify(y)) throw new Error("unexpected row " + x);
    };
    check(data.witness.rows.length, 20);
    data.witness.rows.forEach((row, i) => {
        const prefix = words.map(word => word >>> (19 - i));
        const answers = prefix.map(word => result(word, i + 1));
        const memory = prefix.map(word => word & 1 ? "available" : "low");
        const waiting = answers.map(n => Math.max(0, Math.floor(n / 10000) - 1));
        const change = answers.map(n => events[Math.floor(n / 1000) % 10]);
        check(row, [i + 1, ...memory, ...waiting, ...change, ...answers.map(n => n % 1000)]);
    });
    check(data.census.rows.length, 256);
    data.census.rows.forEach((row, i) => {
        const prefix = i.toString(2).padStart(8, "0");
        const full = result(parseInt(prefix + suffix, 2), 27);
        const narrow = result(words[0], 19);
        const wide = result(words[i & 1], 20);
        check(row, [prefix, full % 1000, narrow % 1000, wide % 1000,
                    Number(narrow !== full), Number(wide !== full)]);
    });
    const found = pairs(19);
    const predicted = [];
    for (let k = 1; k <= 4; k++) {
        predicted.push(["1".repeat(k) + "0".repeat(5 - k) + "1".repeat(14), 10060, 10120]);
    }
    check(found, predicted);
    check(pairs(20), []);
    check(data.certificate.rows.slice(-2), [[19, 2 ** 19, 4, 4], [20, 2 ** 20, 0, 0]]);
    return {witness: 20, census: 256, pairs: 2 ** 19 + 2 ** 20, differences: found};
}

if (typeof module !== "undefined" && require.main === module) {
    const fs = require("fs");
    const path = require("path");
    const record = fs.readFileSync(path.join(__dirname, "evidence.json"), "utf8");
    console.log(JSON.stringify(audit(JSON.parse(record))));
}
