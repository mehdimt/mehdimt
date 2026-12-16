import fs from "node:fs";
import assert from "node:assert/strict";
import {infer} from "./portable.mjs";
const {model,fixtures}=JSON.parse(fs.readFileSync(process.argv[2],"utf8"));
assert.equal(fixtures.length,450);
for(const row of fixtures){const actual=infer(model,row.pixels);assert.equal(actual.digit,row.digit);actual.scores.forEach((v,i)=>assert.ok(Math.abs(v-row.scores[i])<1e-8,"Decision score parity"))}
assert.throws(()=>infer(model,Array(63).fill(0)));
assert.throws(()=>infer(model,Array(64).fill(17)));
console.log("JavaScript/Python parity passed for "+fixtures.length+" held-out queries");
