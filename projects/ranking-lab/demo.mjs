import { rank, evaluate, fixture } from './ranking.mjs';
const results = rank(fixture, [1,0,0], ['A'], 2);
console.log(JSON.stringify({results, metrics:evaluate(results.map(x=>x.id), ['B','C'],2)},null,2));
