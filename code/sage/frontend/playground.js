import {byId, el, fmt, pct, read, table} from "/charts-ui.js";

function statusText(delta) {
  if (Math.abs(delta)<1e-10) return "the same";
  return pct(Math.abs(delta),2)+(delta > 0 ? " lower" : " higher");
}
function resultCard(result, prompt) {
  const node=el("article",null,"route-result");
  if(prompt) node.append(el("p",prompt,"note"));
  node.append(el("h3",result.selected),el("p",result.rationale));
  if(result.low_confidence) node.append(el("p","Low predicted success. The selected model’s estimated pass probability is below 50%.","warning"));
  if(result.policy_score_margin != null) node.append(el("p","Policy-score lead over the runner-up: "+fmt(result.policy_score_margin,3)+"."));
  if(result.highest_predicted_success_model!==result.selected) {
    node.append(el("p",result.highest_predicted_success_model+" had the highest predicted success before the penalty."));
  }
  const scroll=el("div",null,"scroll");
  scroll.append(table(["Model","Predicted success","Estimated tokens","Estimated workload"],
    result.models.map(row=>[
      row.model+(row.model===result.selected?" (selected)":""),pct(row.probability,2),fmt(row.tokens),fmt(row.compute),
    ])));
  node.append(scroll,el("p","Compared with 14B: "+statusText(result.compute_savings)+" estimated workload · "+
    statusText(result.token_savings)+" estimated tokens. Actual router latency: "+fmt(result.router_ms,2)+" ms.","note"));
  return node;
}
function bind(id, output, run) {
  byId(id).addEventListener("submit",async(e)=>{
    e.preventDefault();
    const button=e.currentTarget.querySelector("[type=submit]");
    button.disabled=true;
    byId(output).replaceChildren(el("p","Routing…","note"));
    try { byId(output).replaceChildren(...await run()); }
    catch(error) { byId(output).replaceChildren(el("p",error.message,"warning")); }
    finally { button.disabled=false; }
  });
}
bind("routing-form","routing-output",async()=>[
  resultCard(await read("/api/route",{prompt:byId("prompt").value})),
]);
bind("paraphrase-form","paraphrase-output",async()=>{
  const prompts=byId("variants").value.split(/\r?\n/).map(x=>x.trim()).filter(Boolean);
  const result=await read("/api/paraphrases",{prompts});
  return [
    el("p",result.unanimous?"All variants selected the same model.":"Model selection varied across prompts.","note"),
    ...result.routes.map((row,i)=>resultCard(row,prompts[i])),
  ];
});
read("/api/results").then((report)=>{
  const button=byId("load-example");
  button.disabled=false;
  button.addEventListener("click",()=>{byId("variants").value=report.paraphrases[0].prompts.join("\n");});
}).catch((error)=>{byId("paraphrase-output").append(el("p",error.message,"warning"));});

read("/api/research").then((data)=>{
  const picker=byId("replay-task");
  picker.replaceChildren(...data.replay.map((row,i)=>{
    const option=el("option",row.id+" · "+row.source);
    option.value=i;
    return option;
  }));
  function show() {
    const row=data.replay[Number(picker.value)];
    const parameters=data.parameters;
    const selected=row.selected;
    const actual=parameters.map((size,i)=>size*row.tokens[i]);
    const reduction=actual[2]===0?null:1-actual[selected]/actual[2];
    const summary=el("p","SAGE selected "+parameters[selected]+"B · "+
      (row.passed[selected]?"verified pass":"verified fail")+" · "+
      (reduction===null?"relative workload unavailable":statusText(reduction)+" recorded workload vs 14B"));
    const scroll=el("div",null,"scroll");
    scroll.append(table(["Model","Predicted pass","Estimated tokens","Verified verdict","Recorded tokens",
      "Recorded workload","Recorded time"],parameters.map((size,i)=>[
      size+"B"+(i===selected?" (selected)":""),pct(row.probability[i],2),fmt(row.estimate[i]),
      row.passed[i]?"Pass":"Fail",fmt(row.tokens[i]),fmt(actual[i]),fmt(row.seconds[i],2)+" s",
    ])));
    const prompt=el("details");
    prompt.append(el("summary","Read archived prompt"),el("pre",row.prompt));
    byId("replay-output").replaceChildren(summary,scroll,prompt,
      el("p","Workload units are billions of parameters × total tokens. Recorded generation times came from different machines.","note"));
  }
  picker.addEventListener("change",show);
  picker.disabled=false;
  show();
  document.body.dataset.ready="true";
}).catch((error)=>byId("replay-output").append(el("p",error.message,"warning")));

