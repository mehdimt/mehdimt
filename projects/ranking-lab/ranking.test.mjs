import test from 'node:test';
import assert from 'node:assert/strict';
import { rank, evaluate, fixture } from './ranking.mjs';

test("ranking and seen exclusion", () => assert.ok((()=>JSON.stringify(rank(fixture,[1,0,0],["A"],2).map(x=>x.id))==='["B","D"]')()));
test("deterministic ties", () => assert.ok((()=>JSON.stringify(rank([{id:"Z",features:[1]},{id:"A",features:[1]}],[1]).map(x=>x.id))==='["A","Z"]')()));
test("zero vectors", () => assert.ok((()=>rank([{id:"A",features:[0]}],[0])[0].score===0)()));
test("precision and recall", () => assert.ok((()=>{const r=evaluate(["B","D"],["B","C"],2);return r.precision===0.5&&r.recall===0.5&&Math.abs(r.ndcg-1/(1+1/Math.log2(3)))<1e-12})()));
test("ideal ranking", () => assert.ok((()=>evaluate(["B","C"],["B","C"],2).ndcg===1)()));
test("empty ground truth", () => assert.ok((()=>JSON.stringify(evaluate(["A"],[],3))==='{"precision":0,"recall":0,"ndcg":0}')()));
test("invalid dimensions", () => assert.ok((()=>{try{rank(fixture,[1]);return false}catch(e){return e instanceof TypeError}})()));
test("duplicate IDs rejected", () => assert.ok((()=>{try{evaluate(["A","A"],["A"],2);return false}catch(e){return e instanceof TypeError}})()));
test("zero limit", () => assert.ok((()=>rank(fixture,[1,0,0],[],0).length===0)()));
