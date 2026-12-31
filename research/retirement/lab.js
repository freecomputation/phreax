"use strict";

// Node.js launcher. The VM uses only the three pinned files and the study fixtures.
const fs = require("fs");
const path = require("path");
const crypto = require("crypto");
const vm = require("vm");
const {performance} = require("perf_hooks");
const machine = require("./machine");
const checks = require("./verify");

function digest(bytes) {
    return crypto.createHash("sha256").update(bytes).digest("hex");
}

function worker(code, env) {
    vm.runInNewContext(code, env, {
        filename: "jor1k-worker-min.js", contextCodeGeneration: {strings: false, wasm: false}
    });
    return env.onmessage;
}

function platform() {
    return {digest, worker, time: () => Math.floor(performance.now())};
}

function readInputs(root, manifest) {
    const inputs = {};
    for (const entry of manifest.files) {
        const folder = entry.repository.split("/").pop();
        const location = path.join(root, folder, entry.source);
        const bytes = fs.readFileSync(location);
        if (digest(bytes) !== entry.sha256) throw Error("input mismatch " + entry.source);
        inputs[entry.role] = entry.role === "worker" ? bytes.toString("utf8") : Uint8Array.from(bytes);
    }
    return inputs;
}

function fixtures(read, plan) {
    return {"client.sh": read("client.sh"), "service.sh": read("service.sh"), cases: plan.join("\n") + "\n"};
}

function checkAll(read, hash) {
    const plans = JSON.parse(read("trials.json"));
    const result = {};
    for (const [name, plan] of Object.entries(plans)) {
        const record = JSON.parse(read("evidence/" + name + ".json"));
        result[name] = checks.verify(record, plan, hash);
    }
    const expected = JSON.parse(read("results.json"));
    checks.expect(JSON.stringify(result) === JSON.stringify(expected), "stored result differs");
    return result;
}

function summary(result) {
    const all = Object.values(result).flat();
    const sum = key => all.reduce((t, row) => t + row[key], 0);
    return {boots: Object.keys(result).length, trials: all.length, requests: sum("requests"),
            service_processes: sum("generations"), injected_exits: sum("failed_workers"),
            longest_streak: Math.max(...all.map(r => r.generations - 1 - r.failed_workers))};
}

async function main(args) {
    const read = name => fs.readFileSync(path.join(__dirname, name), "utf8");
    if (args.length === 1 && args[0] === "check") {
        const result = checkAll(read, digest);
        console.log(JSON.stringify(summary(result)));
        return;
    }
    const plans = JSON.parse(read("trials.json"));
    const [action, name, root] = args;
    if (args.length !== 3 || action !== "run" || !Object.hasOwn(plans, name)) {
        throw Error("use check or run <cycle-1..cycle-5|recovery|streak> <asset directory>");
    }
    const manifest = JSON.parse(read("assets.json"));
    const inputs = readInputs(root, manifest);
    const plan = plans[name];
    console.error("Booting disposable OpenRISC Linux for " + name);
    const record = await machine.run(manifest, inputs, fixtures(read, plan), platform());
    const result = checks.verify(record, plan, digest);
    console.error(JSON.stringify(summary({[name]: result})));
    console.log(JSON.stringify(record));
}

if (require.main === module) {
    main(process.argv.slice(2)).catch(err => {
        console.error(String(err));
        process.exitCode = 1;
    });
}

module.exports = {platform, readInputs, fixtures, checkAll, summary};
