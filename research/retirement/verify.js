"use strict";

// This checker consumes the serial transcript, not the service's internal counters.
function expect(ok, label) {
    if (!ok) throw Error(label);
}

function number(word, label) {
    expect(/^(0|[1-9]\d*)$/.test(word) && Number.isSafeInteger(+word), label);
    return +word;
}

function reader(record) {
    const {lines, times, network_frames, steps, timers} = record;
    expect(Array.isArray(lines) && Array.isArray(times) && lines.length === times.length, "trace size");
    expect(network_frames === 0 && Number.isInteger(steps) && steps > 0 &&
           Number.isInteger(timers) && timers >= 0, "invalid VM metadata");
    const events = [];
    for (let i = 0; i < lines.length; i++) {
        expect(Number.isSafeInteger(times[i]) && times[i] >= (i ? times[i - 1] : 0), "observer clock");
        // These kernel notices are retained in the raw log. Nothing else is skipped.
        if (lines[i] === "random: fast init done" || lines[i] === "random: crng init done") continue;
        events.push({line: lines[i], time: times[i]});
    }
    let cursor = 0;
    function take(label, size) {
        expect(cursor < events.length, "missing " + label);
        const {line, time} = events[cursor++];
        const fields = line.split(" ");
        expect(fields.length === size && fields[0] === label, "unexpected line " + cursor + " for " + label);
        return {line, fields, time};
    }
    function literal(s) {
        const e = take(s.split(" ")[0], s.split(" ").length);
        expect(e.line === s, "wrong " + s.split(" ")[0] + " at " + cursor);
        return e;
    }
    function finish() {
        literal("TR2 END 0");
        expect(cursor === events.length, "extra output");
    }
    literal("TR2 BEGIN");
    literal("5.8.0+");
    literal("openrisc");
    return {take, literal, finish};
}

function statistics(gaps) {
    const ordered = gaps.slice().sort((a, b) => a - b);
    const rank = percent => ordered[Math.ceil(ordered.length * percent / 100) - 1];
    return {n: gaps.length, median_ms: rank(50), p95_ms: rank(95), p99_ms: rank(99), max_ms: rank(100)};
}

function value(n) {
    return [n, n * n, n * (n + 1) * (2 * n + 1) / 6].join(" ");
}

function trial(io, line, client, seen, digest) {
    const [name, length, interval, fault, trigger] = line.split(" ");
    io.literal(["BEGIN", name, client.pid, length, interval, fault, trigger].join(" "));
    const count = number(length, "length");
    const period = number(interval, "interval");
    const at = number(trigger, "trigger");
    expect(count > 1 && count <= 1001, "range");
    expect((fault === "none" && at === 0) ||
        (["before", "after"].includes(fault) && period === 24 && at > 24 && at <= 32), "fault");
    let generation = 0;
    let server;
    let implementation;
    let log = "";
    let bytes = 0;
    let clock = -1;
    const times = [];
    const samples = [];

    function time(token) {
        expect(/^\d+\.\d\d$/.test(token) && +token >= clock, "guest clock");
        clock = +token;
    }
    function start(version, position) {
        const row = io.take("READY", 7);
        server = number(row.fields[1], "service pid");
        expect(server > 1 && server !== client.pid && !seen.has(server), "reused service pid");
        seen.add(server);
        implementation = version;
        generation++;
        expect(row.line === ["READY", server, version, generation, value(position)].join(" "), "resume state");
    }
    function exit(status) {
        io.literal(["REAP", generation, server, status].join(" "));
    }
    function sample(n) {
        const row = io.take("MEASURE", 10).fields;
        time(row[2]);
        const [rss, fds, pos, born, user, system, children] =
            row.slice(3).map(v => number(v, "sample value"));
        if (client.born === null) client.born = born;
        expect(+row[1] === n && pos === bytes && born > 0 && born === client.born, "open file or lineage");
        expect(rss > 0 && fds > 0 && user >= client.user && system >= client.system &&
               children >= client.children, "process accounting");
        Object.assign(client, {user, system, children});
        samples.push({n, rss, fds, ticks: user + system + children});
    }
    function commit(n) {
        log += [value(n), generation, server, implementation].join(" ") + "\n";
    }

    start("A", 0);
    sample(0);
    for (let n = 1; n <= count; n++) {
        if (period && n > 1 && (n - 1) % period === 0) {
            exit(0);
            start(implementation === "A" && name !== "same" ? "B" : "A", n - 1);
        }
        const already = n === at && fault === "after";
        if (n === at) {
            if (already) commit(n);
            exit(73);
            start("A", already ? n : n - 1);
        }
        if (!already) commit(n);
        const reply = io.take("ACK", 9);
        const expected = ["ACK", already ? "SEEN" : "NEW", value(n), server, generation, client.pid];
        expect(reply.fields.slice(0, 8).join(" ") === expected.join(" "), "reply at " + n);
        time(reply.fields[8]);
        times.push(reply.time);
        bytes += String(n).length + 1;
        if (n % 100 === 0 || n === 24 || n === 25) sample(n);
    }
    sample(count);
    exit(0);
    const end = io.take("DONE", 4).fields;
    expect(end[1] === name && end[2] === String(client.pid), "client exit");
    time(end[3]);
    io.literal(digest(log) + "  effects");

    const gaps = times.slice(1).map((t, i) => t - times[i]);
    const rss = samples.map(s => s.rss);
    const fds = samples.map(s => s.fds);
    return {name, requests: count, generations: generation, failed_workers: at ? 1 : 0,
            effect_bytes: log.length, input_offset: bytes, gaps: statistics(gaps),
            span_ms: times.at(-1) - times[0], gap_24_to_25_ms: gaps[23] ?? null,
            recovery_gap_ms: at ? gaps[at - 2] : null, cpu_ticks: samples.at(-1).ticks - samples[0].ticks,
            resident_pages: [Math.min(...rss), Math.max(...rss)], descriptors: [Math.min(...fds), Math.max(...fds)]};
}

function verify(record, plan, digest) {
    const io = reader(record);
    const info = io.take("CLIENT", 3).fields;
    const client = {pid: number(info[1], "client pid"), born: null, user: 0, system: 0, children: 0};
    expect(info[2] === "1000" && client.pid > 1 && plan.length > 0, "guest account");
    const seen = new Set();
    const results = plan.map(line => trial(io, line, client, seen, digest));
    io.literal("FINISH " + client.pid);
    io.finish();
    return results;
}

module.exports = {reader, verify, statistics, expect, number};
