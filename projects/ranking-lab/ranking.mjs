// AI-assisted educational example; no external data or dependencies.
export function rank(items, query, seen=[], limit=5) {
  if (!Number.isInteger(limit)||limit<0) throw new RangeError("limit must be a nonnegative integer");
  const norm = a => Math.hypot(...a);
  if (!Array.isArray(query)||!query.length||!query.every(Number.isFinite)) throw new TypeError("invalid query");
  const qn=norm(query); const excluded=new Set(seen); const ids=new Set();
  return items.map(({id,features})=>{
    if(typeof id!=="string"||!id||ids.has(id)) throw new TypeError("invalid or duplicate item ID");
    ids.add(id);
    if(!Array.isArray(features)||features.length!==query.length||!features.every(Number.isFinite)) throw new TypeError("invalid features");
    const n=norm(features);
    const score=n&&qn?features.reduce((sum,v,i)=>sum+(v/n)*(query[i]/qn),0):0;
    return {id,score:Math.max(-1,Math.min(1,score))};
  }).filter(x=>!excluded.has(x.id)).sort((a,b)=>b.score-a.score||(a.id<b.id?-1:a.id>b.id?1:0)).slice(0,limit);
}

export function evaluate(ranked, relevant, k) {
  if(!Number.isInteger(k)||k<=0) throw new RangeError("k must be a positive integer");
  if(new Set(ranked).size!==ranked.length) throw new TypeError("duplicate ranked IDs");
  const truth=new Set(relevant);
  const hits=ranked.slice(0,k).map(id=>Number(truth.has(id)));
  const found=hits.reduce((a,b)=>a+b,0);
  const dcg=hits.reduce((sum,hit,i)=>sum+hit/Math.log2(i+2),0);
  const ideal=Array.from({length:Math.min(k,truth.size)},(_,i)=>1/Math.log2(i+2)).reduce((a,b)=>a+b,0);
  return {precision:found/k,recall:truth.size?found/truth.size:0,ndcg:ideal?dcg/ideal:0};
}

export const fixture=[
  {
    "id": "A",
    "features": [
      1,
      0,
      0
    ]
  },
  {
    "id": "B",
    "features": [
      0.9,
      0.2,
      0
    ]
  },
  {
    "id": "C",
    "features": [
      0,
      1,
      0
    ]
  },
  {
    "id": "D",
    "features": [
      0.8,
      0.3,
      0
    ]
  },
  {
    "id": "E",
    "features": [
      0,
      0,
      0
    ]
  }
];
