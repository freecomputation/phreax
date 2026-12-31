"use strict";

// Only the in-memory paths below exist in the guest's 9P server.
function filesystem(busybox, sources) {
    const blobs = new Map([["ram/bin/busybox.bz2", busybox]]);
    const directory = (name, child = [], mode = "40755") => ({name, mode, child});
    const link = (name, path) => ({name, path, mode: "120777"});
    const file = (path, text, mode = "100644") => {
        if (!text || /[^\x20-\x7e\n]/.test(text)) throw Error("unexpected fixture " + path);
        blobs.set("ram/" + path, Uint8Array.from(text, c => c.charCodeAt(0)));
        return {name: path.split("/").pop(), mode, size: text.length, load: 1};
    };
    const init = [
        "#!/bin/sh",
        "set -eu",
        "export PATH=/bin:/sbin:/usr/bin:/usr/sbin LC_ALL=C",
        "/bin/busybox mount -t proc proc /proc",
        "/bin/busybox mount -t tmpfs none /tmp",
        "/bin/busybox chmod 1777 /tmp",
        "echo 'TR2 BEGIN'",
        "uname -r",
        "uname -m",
        "code=0",
        "su user -c 'exec sh /lab/client.sh' || code=$?",
        "echo TR2 END $code", ""
    ].join("\n");
    const tools = "sh init uname id mkdir rm mkfifo sha256sum tail readlink su cat tr base64 wc";
    const programs = tools.split(" ").map(name => link(name, "busybox"));
    programs.push({name: "busybox", mode: "100755", size: 1401956, c: 1, load: 1});
    const lab = [file("lab/init.sh", init, "100755"), file("lab/trinity-vm", "test-only\n")];
    for (const [name, body] of Object.entries(sources)) {
        if (!/^[a-z][a-z0-9-]*(\.sh)?$/.test(name)) throw Error("bad script name");
        lab.push(file("lab/" + name, body));
    }
    const tree = {src: "ram", fs: [
        directory("bin", programs), directory("sbin", [link("init", "/bin/busybox")]),
        directory("dev"), directory("proc"), directory("tmp", [], "41777"), directory("sys"),
        directory("var", [directory("run")]), directory("root"), directory("home", [directory("user")]),
        directory("usr", [directory("bin"), directory("sbin")]),
        directory("etc", [
            file("etc/passwd", "root:x:0:0:root:/root:/bin/sh\nuser:x:1000:1000:Test:/home/user:/bin/sh\n"),
            file("etc/group", "root:x:0:\nuser:x:1000:\n"),
            file("etc/inittab", "::sysinit:/lab/init.sh\n")
        ]),
        directory("lab", lab)
    ]};
    return {blobs, root: JSON.stringify(tree)};
}

function localRequest(fs, events) {
    return class LocalRequest {
        open(method, name) {
            if (method !== "GET") throw Error("expected an in-memory read");
            this.name = name;
        }
        send() {
            if (this.name === "ram.json") this.responseText = fs.root;
            else if (fs.blobs.has(this.name)) this.response = fs.blobs.get(this.name).slice().buffer;
            else throw Error("unknown virtual file " + this.name);
            this.readyState = 4;
            this.status = 200;
            events.push(() => this.onreadystatechange());
        }
    };
}

function verifyInputs(manifest, inputs, digest) {
    if (manifest.model !== "or1k" || manifest.cpu !== "asm" || manifest.mib !== 32 ||
            manifest.files.map(f => f.role).join() !== "worker,kernel,busybox") {
        throw Error("unexpected machine");
    }
    for (const entry of manifest.files) {
        const bytes = inputs[entry.role];
        if (!bytes || digest(bytes) !== entry.sha256) throw Error("input mismatch " + entry.name);
        const length = typeof bytes === "string" ?
            encodeURIComponent(bytes).replace(/%../g, ".").length : bytes.byteLength;
        if (length !== entry.bytes) throw Error("input length " + entry.name);
    }
}

async function boot(manifest, inputs, files, platform) {
    verifyInputs(manifest, inputs, platform.digest);
    const events = [];
    const cancelled = new Set();
    const sink = {lines: [], times: [], ready: false, initialized: false, done: false,
                  steps: 0, timers: 0, frames: 0, error: "", tail: ""};
    const fs = filesystem(inputs.busybox, files);
    let partial = "";
    let active = false;
    const receive = ({command, data}) => {
        if (command === "InitDone") sink.initialized = true;
        if (command === "WorkerReady") sink.ready = true;
        if (command === "Abort") sink.error = "emulator abort";
        if (command === "ethmac") sink.frames++;
        if (command === "Debug" && /Unhandled exception|Abort execution/.test(String(data))) {
            sink.error = String(data);
        }
        if (command === "execute") events.push(() => send("execute", 0));
        if (command !== "tty0") return;
        partial += String.fromCharCode(...data).replace(/\r/g, "");
        if (partial.length > 8192) throw Error("unbounded console line");
        const lines = partial.split("\n");
        partial = lines.pop();
        for (const line of lines) {
            sink.tail = (sink.tail + line + "\n").slice(-768);
            if (line.includes("Kernel panic")) sink.error = "guest panic";
            if (line === "TR2 BEGIN") {
                active = true;
                sink.started = platform.time();
            }
            if (!active) continue;
            if (sink.lines.length >= 50000) throw Error("console limit reached");
            sink.lines.push(line);
            sink.times.push(platform.time() - sink.started);
            if (/^TR2 END \d+$/.test(line)) sink.done = true;
        }
    };
    const env = {
        onmessage: null, postMessage: receive, XMLHttpRequest: localRequest(fs, events),
        setTimeout(callback) {
            const serial = ++sink.timers;
            events.push(() => { if (!cancelled.has(serial)) callback(); });
            return serial;
        },
        clearTimeout(serial) { cancelled.add(serial); }
    };
    const input = platform.worker(inputs.worker, env);
    const send = (command, data) => input({data: {command, data}});
    if (!sink.ready) throw Error("missing initial worker message");
    send("Init", {arch: manifest.model, cpu: manifest.cpu, memorysize: manifest.mib, ncores: 1});
    for (let n = 0; n < 32 && !sink.initialized; n++) await Promise.resolve();
    if (!sink.initialized) throw Error("processor startup failed");
    send("Reset", 0);
    send("LoadFilesystem", {basefsURL: "ram.json", path: "", earlyload: [], lazyloadimages: []});
    while (events.length && !sink.error) events.shift()();
    if (sink.error) throw Error(sink.error);
    send("LoadAndStart", inputs.kernel.slice().buffer);
    const step = () => {
        if (sink.error || !events.length || sink.steps >= 180000 || sink.done) {
            throw Error((sink.error || "exhausted event queue or limit") + "\n" + sink.tail);
        }
        sink.steps++;
        events.shift()();
    };
    const record = () => {
        if (sink.error || !sink.done || sink.frames || sink.lines.at(-1) !== "TR2 END 0") {
            throw Error((sink.error || "invalid VM exit") + "\n" + sink.tail);
        }
        return {lines: sink.lines, times: sink.times, steps: sink.steps,
                timers: sink.timers, network_frames: sink.frames};
    };
    return {step, record, sink};
}

async function run(manifest, inputs, files, platform) {
    const guest = await boot(manifest, inputs, files, platform);
    while (!guest.sink.done) guest.step();
    return guest.record();
}

module.exports = {boot, run, verifyInputs};
