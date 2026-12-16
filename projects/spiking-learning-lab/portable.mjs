export function infer(model,pixels){
  if(!Array.isArray(pixels)||pixels.length!==64||pixels.some(v=>!Number.isFinite(v)||v<0||v>16))throw Error("Expected 64 pixels in [0,16]");
  if(model.format!==1||model.width!==128||model.steps!==24)throw Error("Unsupported model");
  const x=pixels.map(v=>v/16),w=model.width,rates=Array(w).fill(0);
  for(let j=0;j<w;j++){let drive=0;for(let i=0;i<64;i++)drive+=x[i]*model.W[i][j];drive=Math.max(0,drive+model.bias[j]+.3);let v=0,count=0;for(let t=0;t<model.steps;t++){v=.85*v+drive;if(v>=1){count++;v-=1}}rates[j]=count/model.steps}
  const enhancement=Array.from({length:w},(_,j)=>Math.tanh(rates.reduce((s,v,i)=>s+v*model.E[i][j],0)));
  const f=[...x,...rates,...enhancement],scores=model.coef.map((row,j)=>row.reduce((s,v,i)=>s+v*f[i],model.intercept[j]));
  const order=scores.map((score,j)=>({digit:model.classes[j],score})).sort((a,b)=>b.score-a.score);
  return {digit:order[0].digit,scores,top:order.slice(0,3)};
}
