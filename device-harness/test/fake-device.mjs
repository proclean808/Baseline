// Deterministic simulated phone for tests: runit-like services, controllable outages, reboots,
// and an optional rogue restarter (a second launch path) that causes duplicate processes.
import { MARK } from "../lib/probes.mjs";

export class FakeClock {
  constructor() { this.t = Date.parse("2026-11-15T22:00:00Z"); }
  now() { return this.t; }
  async sleep(ms) { this.t += ms; }
}

export class FakeDevice {
  constructor({ model = "SM-S938U1", clock, rogueRestarter = false, rish = true, phantomKillerOn = false } = {}) {
    this.model = model;
    this.clock = clock;
    this.bootId = "boot-1";
    this.nextPid = 1000;
    this.down = new Set(); // transport ids currently unreachable
    this.outages = []; // [{ transport, from, to }]
    this.rogue = rogueRestarter;
    this.rish = rish;
    this.phantomKillerOn = phantomKillerOn;
    this.services = { sshd: this.spawn("sshd -D -e"), "kora-desktop-commander-keeper": this.spawn("node desktop-commander remote") };
    this.extra = []; // processes started outside runit
    this.log = [];
  }

  spawn(cmd) { return { pid: this.nextPid++, state: "run", since: this.clock.now(), cmd, diedAt: null }; }

  reboot(at) { this.rebootAt = at; }

  tick() {
    const now = this.clock.now();
    if (this.rebootAt && now >= this.rebootAt) {
      this.rebootAt = null;
      this.bootId = `boot-${Number(this.bootId.split("-")[1]) + 1}`;
      for (const k of Object.keys(this.services)) this.services[k] = this.spawn(this.services[k].cmd);
      this.extra = [];
    }
    for (const [name, s] of Object.entries(this.services)) {
      if (s.state === "down" && s.diedAt !== null && now - s.diedAt >= 2000) {
        this.services[name] = this.spawn(s.cmd); // the runit supervisor restart
        if (this.rogue) this.extra.push({ ...this.spawn(s.cmd), owner: "rogue" }); // competing launcher
      }
    }
  }

  reachable(tid) {
    const now = this.clock.now();
    if (this.rebootAt && now >= this.rebootAt - 60_000 && now < this.rebootAt) return false;
    return !this.outages.some((o) => o.transport === tid && now >= o.from && now < o.to);
  }

  count(pattern) {
    const re = new RegExp(pattern.replace(/\[(.)\]/g, "$1"));
    return [...Object.values(this.services).filter((s) => s.state === "run"), ...this.extra].filter((p) => re.test(p.cmd)).length;
  }

  svLine(name) {
    const s = this.services[name];
    if (!s) return `fail: ${name}: unable to change to service directory: file does not exist`;
    if (s.state !== "run") return `down: /data/data/com.termux/files/usr/var/service/${name}: 1s, normally up`;
    return `run: /data/data/com.termux/files/usr/var/service/${name}: (pid ${s.pid}) ${Math.round((this.clock.now() - s.since) / 1000)}s`;
  }

  probeBody(id, script) {
    const nonce = (script.match(/FE_NONCE=(\w+)/) ?? [])[1];
    switch (id) {
      case "identity": return `model=${this.model}\nrelease=16\nsdk=36\nboot_id=${this.bootId}\nserial_sha256=abcd1234abcd1234\nuptime_s=100\ntermux=yes`;
      case "shell": return `nonce=${nonce}\n10234\nok`;
      case "shared_files": return "shared=yes\nentries=12";
      case "packages": return "packages=1058";
      case "privilege": return this.rish ? "rish=yes\nuid=2000" : "rish=no";
      case "screen_observe": return this.rish ? "sig=89504e470d0a1a0a" : "sig=none";
      case "input": return this.rish ? "input_rc=0" : "input_rc=none";
      case "phantom_killer": return this.rish ? `monitor_phantom=${this.phantomKillerOn ? "null" : "false"}\nmax_phantom=${this.phantomKillerOn ? "null" : "2147483647"}\ntermux_doze_whitelisted=1\ntermux_standby_bucket=5\nrecent_sig9_hint=0` : "rish=no";
      case "supervision": return `runsvdir_count=1\nsshd_listener_count=${this.count("[s]shd -D")}\ndc_remote_count=${this.count("[d]esktop-commander.*remote")}\n` + Object.keys(this.services).map((n) => `sv ${this.svLine(n)}`).join("\n");
      default: return "";
    }
  }

  async exec(tid, script) {
    this.tick();
    this.log.push({ tid, script: script.slice(0, 80) });
    if (!this.reachable(tid)) return { exit_code: 255, stdout: "", stderr: "ssh: connect to host: Connection timed out", ms: 10000 };
    const framed = script.match(new RegExp(`${MARK}BEGIN (\\w+)`));
    if (framed) {
      const id = framed[1];
      return { exit_code: 0, stdout: `${MARK}BEGIN ${id}\n${this.probeBody(id, script)}\n${MARK}END ${id} rc=0\n`, stderr: "", ms: 50 };
    }
    let m;
    if ((m = script.match(/^sv restart "\$PREFIX\/var\/service\/([\w.-]+)"/))) {
      const s = this.services[m[1]];
      this.services[m[1]] = this.spawn(s.cmd);
      return { exit_code: 0, stdout: `ok: ${this.svLine(m[1])}\n`, stderr: "", ms: 30 };
    }
    if ((m = script.match(/^sv up "\$PREFIX\/var\/service\/([\w.-]+)"/))) {
      this.services[m[1]] = this.spawn(this.services[m[1]].cmd);
      return { exit_code: 0, stdout: `${this.svLine(m[1])}\n`, stderr: "", ms: 30 };
    }
    if ((m = script.match(/^sv status "\$PREFIX\/var\/service\/([\w.-]+)"/))) return { exit_code: 0, stdout: this.svLine(m[1]) + "\n", stderr: "", ms: 20 };
    if ((m = script.match(/^kill -9 (\d+)/))) {
      const entry = Object.entries(this.services).find(([, s]) => s.pid === Number(m[1]));
      if (!entry) return { exit_code: 0, stdout: "rc=1\n", stderr: "", ms: 5 };
      entry[1].state = "down";
      entry[1].diedAt = this.clock.now();
      return { exit_code: 0, stdout: "rc=0\n", stderr: "", ms: 5 };
    }
    if ((m = script.match(/^pgrep -f '([^']+)'/))) return { exit_code: 0, stdout: `${this.count(m[1])}\n`, stderr: "", ms: 5 };
    if (script.includes("inv_version=1")) return { exit_code: 0, stdout: this.inventory ?? "inv_version=1\ninv_end=1\n", stderr: "", ms: 100 };
    return { exit_code: 127, stdout: "", stderr: `fake: unhandled script ${script.slice(0, 60)}`, ms: 1 };
  }
}
