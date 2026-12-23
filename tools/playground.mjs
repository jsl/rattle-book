// Check each block tagged `lesson=PATH,try=STATUS` with the AnTT playground's own checker.
//
// Usage: node tools/playground.mjs DIR
// DIR holds the playground's check.mjs and what it imports: wasi.mjs and antt-*.wasm.
import { readFileSync, readdirSync } from "node:fs";
import { join, resolve } from "node:path";
import { pathToFileURL } from "node:url";

const root = resolve(import.meta.dirname, "..");
const { check } = await import(pathToFileURL(join(resolve(process.argv[2]), "check.mjs")));
let count = 0, failures = 0;
for (const page of readdirSync(join(root, "src")).filter(f => f.endsWith(".md")).sort()) {
  const text = readFileSync(join(root, "src", page), "utf8");
  for (const [, path, want] of text.matchAll(/^```antt,lesson=([^,\n]+),try=(\w+)$/gm)) {
    const { status, errors } = await check({ source: readFileSync(join(root, "lessons", path), "utf8") });
    count++;
    if (status !== want) {
      failures++;
      console.log(`FAIL src/${page}: ${path} is ${status}, not ${want}`, errors.map(e => e.message).join("\n"));
    }
  }
}
console.log(`playground proofs ${count}, failures ${failures}`);
process.exit(failures ? 1 : 0);
