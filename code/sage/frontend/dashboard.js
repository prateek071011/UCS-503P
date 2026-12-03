import {allocation, bars, byId, el, fmt, legend, palette, pct, plot, read, table} from "/charts-ui.js";

const strategies = ["3B", "7B", "14B", "SAGE", "Random mix", "Oracle"];
const sourceNames = {apps:"APPS",codecontests:"CodeContests",humaneval_plus:"HumanEval+",mbpp:"MBPP"};
const mean = (xs) => xs.reduce((a,b) => a+b,0)/xs.length;
const k = (n) => n===0 ? "0" : fmt(n/1000, n/1000 % 1 === 0 ? 0 : 1)+"k";
const percent2 = (v) => pct(v,2);

function architecture(result, research) {
  const lambda = result.selected.policy[1];
  const stages = [
    ["User prompt","At runtime the router reads the coding prompt. Benchmark source, checker outcomes and archived token counts are unavailable to the live decision.","p = raw prompt text"],
    ["TF-IDF feature extraction","Use training-fitted word unigrams and bigrams. Sublinear term frequency, smoothed inverse document frequency and L₂ normalization define the deployed vector.","x = L₂-normalize((1 + ln tf) × (ln((1 + N)/(1 + df)) + 1))"],
    ["Logistic regression","A separate binary classifier estimates whether each model’s generated answer would pass the benchmark checker.","Pₘ(pass | x) = σ(wₘ · x + bₘ), where σ(z) = 1/(1 + e⁻ᶻ)"],
    ["Ridge regression","A separate L₂-regularized regression predicts each model’s total input and output tokens. Estimates are clipped to at least one token.","T̂ₘ = max(1, βₘ · x + aₘ)"],
    ["Resource-aware scoring","Weight predicted tokens by the model’s parameter count in billions. The deployed policy subtracts normalized workload from predicted success.","Sₘ = Pₘ − " + fmt(lambda,3) + " × (Bₘ × T̂ₘ)/C̄"],
    ["Optimal predicted model","Choose the candidate with the largest policy score. The training workload scale C̄ is " + fmt(research.scale,2) + ". The policy score depends on estimates and the validation-selected penalty.","m* = argmaxₘ Sₘ,  m ∈ {3B, 7B, 14B}"],
  ];
  const buttons = [...document.querySelectorAll("[data-stage]")];
  function activate(index) {
    buttons.forEach((b,i) => b.setAttribute("aria-pressed", String(i===index)));
    const [title, copy, formula] = stages[index];
    byId("stage-title").textContent = title;
    byId("stage-copy").textContent = copy;
    byId("stage-formula").textContent = formula;
  }
  buttons.forEach((button,i) => button.addEventListener("click", () => activate(i)));
  activate(4);
}

function headline(result) {
  const sage = result.test.SAGE, large = result.test[result.models[2]];
  const random = result.test["Compute-matched random (expected)"];
  // Relative retention follows the two displayed two-decimal pass rates.
  const retained = Math.round(sage.accuracy*10000)/Math.round(large.accuracy*10000);
  const metrics = {
    compute: percent2(result.compute_savings), retention:percent2(retained),
    latency:fmt(result.router_ms_median,2)+" ms",count:fmt(result.counts.test),
  };
  Object.entries(metrics).forEach(([key,val]) => {
    const item = document.querySelector('[data-metric="'+key+'"]');
    item.textContent = val;
    if (key==="retention") item.title = "Displayed SAGE pass@1 divided by displayed 14B pass@1";
  });
  const n=result.counts.test;
  byId("finding-primary").textContent = "SAGE solved " + fmt(Math.round(sage.accuracy*n)) + " of " + fmt(n) +
    " problems (" + percent2(sage.accuracy) + " verified pass@1). Always using 14B solved " +
    fmt(Math.round(large.accuracy*n)) + " (" + percent2(large.accuracy) + ").";
  const findings = [
    [metrics.compute,"lower computational workload versus 14B"],
    [percent2(result.token_savings),"fewer total tokens versus 14B"],
    ["+"+fmt((sage.accuracy-random.accuracy)*100,2)+" pp","over compute-matched random routing"],
    [metrics.latency,"median router overhead · "+fmt(result.router_ms_p95,2)+" ms p95"],
  ];
  const list = byId("finding-list");
  findings.forEach(([value,label]) => {
    const cell=el("div");
    cell.append(el("strong",value),el("span",label));
    list.append(cell);
  });
}

function dataset(result,research) {
  const m=research.dataset;
  bars("dataset-chart",Object.entries(m.source_counts).map(([name,value]) => ({
    name:sourceNames[name],value,detail:sourceNames[name]+"\n"+fmt(value)+" tasks ("+pct(value/m.total_problems)+")",
  })),{title:"Source composition, "+fmt(m.total_problems)+" problems"});
  bars("split-chart",Object.entries(result.counts).map(([name,value],i) => ({
    name:({train:"Train",validation:"Validation",test:"Holdout"})[name],value,color:palette[i+1],
    detail:name+"\n"+fmt(value)+" tasks ("+pct(value/m.total_problems)+")",
  })),{title:"Grouped train, validation and holdout distribution"});
  byId("split-note").textContent = fmt(result.group_count)+" groups · "+fmt(m.task_type_counts.function)+
    " function tasks · "+fmt(m.task_type_counts.stdin_stdout)+" stdin/stdout tasks";
}

function holdoutCharts(result,research) {
  const rows = [...result.models,"SAGE","Compute-matched random (expected)","Oracle (observed upper bound)"]
    .map((key,i) => ({...result.test[key],name:strategies[i],color:palette[i]}));
  const largest=rows[2];
  for (const [id,key,format,max,unit] of [
    ["accuracy-chart","accuracy",percent2,.60,"verified pass@1"],
    ["workload-chart","compute",fmt,null,"mean workload units"],
    ["tokens-chart","tokens",fmt,null,"mean total tokens"],
  ]) bars(id,rows.map((row) => ({
    ...row,value:row[key],
    detail:row.name+"\n"+format(row[key])+" "+unit+(row.name==="Random mix"?" (expected)":""),
  })),{title:unit,format,max});
  const ordered=rows.slice(0,5).sort((a,b) => a.compute-b.compute || b.accuracy-a.accuracy);
  let best=0;
  const frontier=ordered.filter((row) => {
    if (row.accuracy<=best) return false;
    best=row.accuracy;
    return true;
  });
  const tip=(row) => row.name+"\n"+percent2(row.accuracy)+" verified pass@1\n"+fmt(row.compute)+" mean workload units";
  plot("pareto-chart",{
    title:"Accuracy–workload Pareto frontier",xmin:0,xmax:12000,ymin:.32,ymax:.58,
    xlabel:"Mean workload (billions of parameters × tokens)",xlabelMobile:"Mean workload proxy",ylabel:"Verified pass@1",
    tickX:k,tickY:(v)=>pct(v,0),labels:true,
    series:frontier.map((r)=>({x:r.compute,y:r.accuracy})),
    points:rows.map((r,i)=>({x:r.compute,y:r.accuracy,name:r.name,color:r.color,tip:tip(r),ring:i===3,r:i===3?8:6,dy:[-9,15,-9,-14,15,-10][i]})),
  });
  legend("pareto-key",rows.map((r)=>[r.name,r.color]));
  plot("retention-chart",{
    title:"Accuracy retention versus workload consumption",xmin:0,xmax:1.2,ymin:.7,ymax:1.2,
    xlabel:"Workload relative to 14B",ylabel:"Accuracy relative to 14B",
    tickX:(v)=>pct(v,0),tickY:(v)=>pct(v,0), labels:true,
    points:rows.map((r,i)=>({x:r.compute/largest.compute,y:r.accuracy/largest.accuracy,
      name:r.name,color:r.color,ring:i===3,tip:r.name+"\n"+percent2(r.accuracy/largest.accuracy)+
      " of 14B accuracy\n"+percent2(r.compute/largest.compute)+" of 14B workload"})),
  });
  const counts=result.test.SAGE.selection_counts;
  bars("selection-chart",counts.map((value,i)=>({
    name:strategies[i],value,color:palette[i],detail:strategies[i]+"\n"+value+" problems · "+pct(value/result.counts.test),
  })),{title:"Model selections on the holdout"});
  allocation("flow-chart",counts,palette);
  sourceComparison(research.replay);
  function tokenPlot() {
    const index=Number(byId("token-model").value);
    const points=research.replay.map(r=>({
      x:r.estimate[index],y:r.tokens[index],color:palette[index],r:3.6,opacity:.62,
      tip:r.id+" · "+sourceNames[r.source]+"\n"+fmt(r.estimate[index])+" estimated tokens\n"+fmt(r.tokens[index])+" recorded tokens",
    }));
    const max=Math.ceil(Math.max(...points.flatMap(p=>[p.x,p.y]))/500)*500;
    const mae=mean(points.map(p=>Math.abs(p.x-p.y)));
    byId("token-summary").textContent = fmt(mae)+" tokens mean absolute error · "+points.length+" tasks";
    plot("prediction-chart",{title:"Predicted and recorded tokens by task",xmin:0,xmax:max,ymin:0,ymax:max,
      xlabel:"Predicted total tokens",ylabel:"Recorded total tokens",tickX:k,tickY:k,points,diagonal:true,dense:true});
  }
  byId("token-model").addEventListener("change",tokenPlot);
  tokenPlot();
}

function sourceComparison(replay) {
  const grid=el("div",null,"source-grid");
  Object.entries(sourceNames).forEach(([key,label])=>{
    const rows=replay.filter(r=>r.source===key);
    const cell=el("div",null,"source-panel");
    const id="source-"+key;
    const chart=el("div");
    chart.id=id;
    cell.append(el("h3",label+" · "+rows.length+" tasks"),chart);
    grid.append(cell);
  });
  byId("source-chart").append(grid);
  Object.keys(sourceNames).forEach((key)=>{
    const rows=replay.filter(r=>r.source===key);
    bars("source-"+key,strategies.slice(0,4).map((name,i)=>{
      const pass=rows.filter(r=>r.passed[i===3?r.selected:i]).length;
      return {name,value:pass/rows.length,color:palette[i],detail:name+"\n"+pass+" of "+rows.length+" verified passes"};
    }),{title:sourceNames[key]+" verified pass@1",format:(v)=>pct(v,1),max:1});
  });
}

function policyExplorer(validation) {
  const trials=validation.trials.filter(r=>r.architecture==="TF-IDF"&&r.policy[0]==="penalty")
    .sort((a,b)=>a.policy[1]-b.policy[1]);
const input=byId("lambda-slider"), value=byId("lambda-value"), status=byId("lambda-summary");
  input.max=trials.length-1;
  input.value=trials.findIndex(r=>r.policy[1]===validation.selected.policy[1]);
  const maximum=Math.ceil(Math.max(...trials.map(r=>r.compute))/2000)*2000;
  function draw() {
    const idx=Number(input.value);
    const row=trials[idx];
    value.value=fmt(row.policy[1],3);
    input.setAttribute("aria-valuetext",value.value);
    const isDeployed=row.policy[1]===validation.selected.policy[1];
    status.replaceChildren(
      el("strong",percent2(row.accuracy)+" validation pass@1"),
      el("span",fmt(row.compute)+" workload units"),
      el("span",row.selection_counts.map((n,j)=>strategies[j]+" "+n).join(" · ")),
      el("span",isDeployed?"Deployed policy":row.accuracy>=validation.target?"Meets validation accuracy floor":"Below validation accuracy floor"),
    );
    const points=trials.map((r,i)=>({x:r.compute,y:r.accuracy,
      color:i===idx?palette[3]:palette[0],r:i===idx?8:5,ring:i===idx,
      tip:"λ "+fmt(r.policy[1],3)+"\n"+percent2(r.accuracy)+" pass@1\n"+fmt(r.compute)+" mean workload",
    }));
    plot("lambda-chart",{title:"Saved validation penalty sweep",xmin:0,xmax:maximum,ymin:.27,ymax:.47,
      xlabel:"Mean validation workload",ylabel:"Validation pass@1",tickX:k,tickY:(v)=>pct(v,0),
      points,series:points,lineColor:"#4e718c",height:280});
  }
  input.addEventListener("input",draw);
  draw();
}

function experiments(validation,statement) {
  const base=["TF-IDF","MiniLM","Hybrid"].map(name=>validation.trials
    .filter(r=>r.architecture===name&&r.accuracy>=validation.target-1e-12)
    .sort((a,b)=>a.compute-b.compute)[0]);
  const rows=base.map((r,i)=>[i===0?"Deployed TF-IDF":r.architecture,
    "Original",percent2(r.accuracy),fmt(r.compute),"—"]);
  for(const [name,item] of Object.entries(statement.candidates)) {
    rows.push([name,"Statement",percent2(item.selected.accuracy),fmt(item.selected.compute),
      item.validation_calibration.map(x=>fmt(x.brier,3)).join(" / ")]);
  }
  byId("experiment-table").append(table(["Features","Experiment","Validation pass@1","Workload","Brier 3B / 7B / 14B"],rows));
  byId("experiment-summary").textContent = "The original TF-IDF, MiniLM and hybrid policies each reached "+
    percent2(base[0].accuracy)+" validation pass@1. TF-IDF used the lowest workload ("+fmt(base[0].compute)+
    ", versus "+fmt(base[1].compute)+" and "+fmt(base[2].compute)+"). The statement follow-up improved tested format invariance, while the deployed router retained higher benchmark accuracy and stronger paraphrase agreement.";
}

function reliability(audit,statement) {
  const deployed=statement.final_probes.deployed;
  const hybrid=statement.final_probes["Statement hybrid"];
  const values=[
    ["I/O · SAGE",deployed.format_agreement,palette[3]],["I/O · Hybrid",hybrid.format_agreement,palette[1]],
    ["Wording · SAGE",deployed.paraphrase_agreement,palette[3]],["Wording · Hybrid",hybrid.paraphrase_agreement,palette[1]],
    ["Cosmetic · SAGE",deployed.cosmetic_agreement,palette[3]],["Cosmetic · Hybrid",hybrid.cosmetic_agreement,palette[1]],
  ];
  bars("robust-chart",values.map(([name,value,color])=>({name,value,color})),
    {title:"I/O format, paraphrase and cosmetic route agreement",format:(v)=>pct(v,1),max:1});
  function draw() {
    const index=Number(byId("calibration-model").value);
    const record=audit.groups.all.calibration[index];
    byId("calibration-summary").textContent="Brier "+fmt(record.brier,3)+" · five-bin ECE "+fmt(record.ece_5*100,1)+" pp";
    const points=record.bins.map(b=>({x:b.mean_prediction,y:b.observed,r:4+Math.min(5,Math.sqrt(b.n)/2),
      color:palette[index],tip: b.n+" problems\n"+percent2(b.mean_prediction)+" mean predicted\n"+
      percent2(b.observed)+" observed pass rate"}));
    plot("calibration-chart",{title:"Holdout reliability for "+strategies[index],xmin:0,xmax:1,ymin:0,ymax:1,
      xlabel:"Mean predicted success",ylabel:"Observed pass rate",tickX:(v)=>pct(v,0),tickY:(v)=>pct(v,0),
      points,series:points,diagonal:true});
  }
  byId("calibration-model").addEventListener("change",draw);
  draw();
}

async function start() {
  const [result,validation,research,audit,statement]=await Promise.all(
    ["/api/results","/api/validation","/api/research","/api/audit","/api/statement"].map(p=>read(p)));
  headline(result);
  architecture(result,research);
  dataset(result,research);
  holdoutCharts(result,research);
  policyExplorer(validation);
  experiments(validation,statement);
  reliability(audit,statement);
  document.body.dataset.ready="true";
}
start().catch((error)=>{
  const notice=byId("data-error");
  notice.textContent=error.message;
  notice.hidden=false;
});

