// The version of this repo, in one place (Stone I): every app here asks this file.
// Order, stop at the first that answers: 1. declared in DECLARED below, shown v<number>;
// 2. made from git (git describe when there are tags, else r<commit count>+<sha7>, -dirty if uncommitted);
// 3. U, shown vU with its reason. A number is never made up.
// node version.mjs prints it; node version.mjs --stamp page.html writes it into the page's version marker.
import { readFileSync, realpathSync, writeFileSync } from "node:fs";
import { execFileSync } from "node:child_process";
import { fileURLToPath } from "node:url";
import { resolve } from "node:path";

const ROOT = resolve(fileURLToPath(new URL(".", import.meta.url)), ".");
const DECLARED = [["package.json", /"version"\s*:\s*"([^"]+)"/]]; // [file, pattern]: the first file whose pattern matches is the source

const git = (...a) => execFileSync("git", ["-C", ROOT, ...a], { encoding: "utf8", stdio: ["ignore", "pipe", "ignore"], timeout: 15000 }).trim();

// {face, text, source, reason}: face "1" with v1.2.3 or r57+abc1234, or face "U" with vU and why.
export function version() {
  for (const [name, pat] of DECLARED) {
    try {
      const m = readFileSync(resolve(ROOT, name), "utf8").match(pat);
      if (m) return { face: "1", text: "v" + m[1], source: name, reason: "" };
    } catch { /* declared file unreadable; fall back to git */ }
  }
  try {
    const dirty = git("status", "--porcelain") ? "-dirty" : "";
    let text;
    try { text = git("describe", "--tags", "--dirty"); }
    catch { text = `r${git("rev-list", "--count", "HEAD")}+${git("rev-parse", "--short=7", "HEAD")}${dirty}`; }
    return { face: "1", text, source: "git", reason: "" };
  } catch (e) {
    return { face: "U", text: "vU", source: "", reason: `no version declared and git unreadable (${e.code || e.name}); declare a version, or run from a git checkout` };
  }
}

// One line for --version and help: "name v1.4.0 (package.json)" or "name vU (reason)".
export function line(name = "") {
  const v = version();
  return `${name ? name + " " : ""}${v.text} (${v.source || v.reason})`;
}

// Write the version into the page between <!--version--> and <!--/version-->, greyed when U.
export function stamp(path) {
  const v = version();
  const tip = (v.source || v.reason).replaceAll('"', "'");
  const grey = v.face === "U" ? ' style="color:var(--muted,#888)"' : "";
  const span = `<!--version--><span class="ver" title="${tip}"${grey}>${v.text}</span><!--/version-->`;
  const s = readFileSync(path, "utf8");
  const out = s.replace(/<!--version-->[\s\S]*?<!--\/version-->/, () => span);
  if (out !== s) writeFileSync(path, out);
  return span;
}

const sameFile = (a, b) => {
  try { return realpathSync.native(a) === realpathSync.native(b); }
  catch { return a === b; }
};
if (process.argv[1] && sameFile(fileURLToPath(import.meta.url), resolve(process.argv[1]))) {
  console.log(process.argv[2] === "--stamp" ? stamp(process.argv[3]) : line());
}
