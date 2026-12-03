export const byId = (id) => document.getElementById(id);
export const fmt = (value, digits = 0) => new Intl.NumberFormat("en-US", {
  minimumFractionDigits: digits, maximumFractionDigits: digits,
}).format(value);
export const pct = (value, digits = 1) => fmt(value * 100, digits) + "%";
export const palette = ["#83aafb", "#ad98ed", "#70a4ce", "#66e5c6", "#e9b67a", "#8da5b7"];

export function el(tag, text, className) {
  const node = document.createElement(tag);
  if (text != null) node.textContent = text;
  if (className) node.className = className;
  return node;
}

export function table(headers, rows) {
  const node = el("table");
  const head = node.createTHead().insertRow();
  headers.forEach((value) => {
    const th = el("th", value);
    th.scope = "col";
    head.append(th);
  });
  const body = node.createTBody();
  rows.forEach((values) => {
    const tr = body.insertRow();
    if (values[0] === "SAGE" || values[0] === "Deployed TF-IDF") tr.className = "selected";
    values.forEach((value) => { tr.insertCell().textContent = value; });
  });
  return node;
}

export async function read(path, payload) {
  const options = payload === undefined ? {} : {
    method:"POST", headers:{"Content-Type":"application/json"}, body:JSON.stringify(payload),
  };
  const response = await fetch(path, options);
  if (!response.ok) {
    const data = await response.json().catch(() => ({}));
    throw Error(data.error || "Could not load " + path);
  }
  return response.json();
}

function svgEl(tag, attributes = {}, text) {
  const node = document.createElementNS("http://www.w3.org/2000/svg", tag);
  Object.entries(attributes).forEach(([key, val]) => node.setAttribute(key, val));
  if (text != null) node.textContent = text;
  return node;
}

function svgRoot(width, height, label) {
  return svgEl("svg", {class:"chart-svg", viewBox:"0 0 " + width + " " + height,
    role:"group", "aria-label":label});
}

let tooltip;
function hideTip() { if (tooltip) tooltip.hidden = true; }
function showTip(text, x, y) {
  tooltip ||= byId("chart-tooltip");
  tooltip.textContent = text;
  tooltip.hidden = false;
  tooltip.style.left = Math.max(8, Math.min(x + 11, window.innerWidth - tooltip.offsetWidth - 8)) + "px";
  tooltip.style.top = Math.max(8, Math.min(y + 12, window.innerHeight - tooltip.offsetHeight - 8)) + "px";
}
window.addEventListener("scroll", () => {
  const active = document.activeElement;
  if (active?.dataset.tooltip) {
    const box = active.getBoundingClientRect();
    if (box.bottom >= 0 && box.top <= innerHeight) {
      showTip(active.dataset.tooltip, box.left + box.width / 2, box.top + box.height / 2);
      return;
    }
  }
  hideTip();
}, {passive:true});

function interact(node, text, focus = true) {
  node.classList.add("chart-item");
  node.setAttribute("tabindex", focus ? "0" : "-1");
  node.setAttribute("aria-label", text.replaceAll("\n", ", "));
  node.addEventListener("pointerenter", (e) => showTip(text, e.clientX, e.clientY));
  node.addEventListener("pointermove", (e) => showTip(text, e.clientX, e.clientY));
  node.addEventListener("pointerleave", hideTip);
  node.addEventListener("click", () => node.focus());
  node.addEventListener("focus", () => {
    node.dataset.tooltip = text;
    const box = node.getBoundingClientRect();
    showTip(text, box.left + box.width / 2, box.top + box.height / 2);
  });
  node.addEventListener("blur", () => {
    delete node.dataset.tooltip;
    hideTip();
  });
  node.addEventListener("keydown", (e) => {
    if (e.key === "Escape") {
      delete node.dataset.tooltip;
      hideTip();
    }
    if (e.key === "ArrowRight" || e.key === "ArrowLeft") {
      const all = [...node.ownerSVGElement.querySelectorAll(".chart-item")];
      const next = all[all.indexOf(node) + (e.key === "ArrowRight" ? 1 : -1)];
      if (next) { e.preventDefault(); next.focus(); }
    }
  });
}

const painters = new Map();
const observer = new ResizeObserver((entries) => {
  entries.forEach(({target, contentRect}) => {
    const config = painters.get(target);
    const width = Math.floor(contentRect.width);
    if (width && config && width !== config.width) {
      config.width = width;
      target.replaceChildren(config.draw(width));
    }
  });
});

function paint(id, draw) {
  const target = byId(id);
  if (!target) return;
  const width = Math.max(235, Math.floor(target.clientWidth));
  target.replaceChildren(draw(width));
  painters.set(target, {width, draw});
  observer.observe(target);
}

export function legend(id, items) {
  const holder = byId(id);
  holder.replaceChildren(...items.map(([name, color]) => {
    const line = el("span", name);
    const dot = el("i");
    dot.style.background = color;
    line.prepend(dot);
    return line;
  }));
}

export function bars(id, rows, {title, format = fmt, max, rail = true} = {}) {
  paint(id, (w) => {
    const h = rows.length * 34 + 12;
    const g = svgRoot(w, h, title || "Bar comparison");
    const left = w < 360 ? 108 : 132;
    const room = w - left - 64;
    const limit = max || Math.max(...rows.map((r) => r.value));
    rows.forEach(({name, value, color, detail}, i) => {
      const y = 5 + i * 34;
      const mark = svgEl("g");
      mark.append(svgEl("rect", {x:0,y,width:w,height:29,fill:"transparent"}));
      if (rail) mark.append(svgEl("rect", {x:left,y:y+6,width:room,height:15,rx:3,fill:"#203448"}));
      mark.append(svgEl("rect", {class:"bar-mark",x:left,y:y+6,width:Math.max(0,room*value/limit),height:15,rx:3,fill:color || palette[i % palette.length]}));
      mark.append(svgEl("text", {x:0,y:y+18},name), svgEl("text", {x:w-1,y:y+18,"text-anchor":"end"},format(value)));
      interact(mark, detail || name + "\n" + format(value));
      g.append(mark);
    });
    return g;
  });
}

function line(x1,y1,x2,y2,attrs={}) {
  return svgEl("line",{x1,y1,x2,y2,...attrs});
}

export function plot(id, cfg) {
  paint(id, (width) => {
    const height = width < 500 ? 285 : (cfg.height || 340);
    const margin = {left: width < 500 ? 49 : 62, right:18, top:17,bottom:54};
    const right = width - margin.right, bottom = height - margin.bottom;
    const x = (v) => margin.left + (v-cfg.xmin)*(right-margin.left)/(cfg.xmax-cfg.xmin);
    const y = (v) => bottom - (v-cfg.ymin)*(bottom-margin.top)/(cfg.ymax-cfg.ymin);
    const g = svgRoot(width,height,cfg.title);
    const tickX = cfg.tickX || fmt, tickY = cfg.tickY || fmt;
    const ticks = width < 430 ? 4 : 5;
    for (let i=0;i<=ticks;i++) {
      const xv = cfg.xmin + (cfg.xmax-cfg.xmin)*i/ticks;
      const yv = cfg.ymin + (cfg.ymax-cfg.ymin)*i/ticks;
      g.append(line(x(xv),margin.top,x(xv),bottom,{class:"gridline"}),
        line(margin.left,y(yv),right,y(yv),{class:"gridline"}),
        svgEl("text",{x:x(xv),y:bottom+19,"text-anchor":"middle"},tickX(xv)),
        svgEl("text",{x:margin.left-7,y:y(yv)+4,"text-anchor":"end"},tickY(yv)));
    }
    g.append(svgEl("text",{x:(margin.left+right)/2,y:height-8,"text-anchor":"middle",class:"axis-title"},width<450 && cfg.xlabelMobile ? cfg.xlabelMobile : cfg.xlabel),
      svgEl("text",{x:0,y:0,"text-anchor":"middle",transform:"translate(12 " + ((margin.top+bottom)/2) + ") rotate(-90)",class:"axis-title"},cfg.ylabel));
    if (cfg.diagonal) g.append(line(x(cfg.xmin),y(cfg.ymin),x(cfg.xmax),y(cfg.ymax),{stroke:"#7891a7","stroke-dasharray":"5 5"}));
    if (cfg.series?.length > 1) g.append(svgEl("polyline",{
      points:cfg.series.map((v) => x(v.x)+","+y(v.y)).join(" "),
      fill:"none",stroke:cfg.lineColor || "#57c3ad","stroke-width":1.8,
    }));
    cfg.points.forEach((r,i) => {
      const bubble = svgEl("circle",{cx:x(r.x),cy:y(r.y),r:r.r || 6,fill:r.color || palette[3],
        opacity:r.opacity ?? 1,stroke:r.ring ? "#f0fff9" : "none","stroke-width":2});
      g.append(bubble);
      interact(bubble,r.tip || r.name,!cfg.dense || i===0);
      if (r.name && cfg.labels && width >= 550) {
        const anchor = x(r.x) > width-96 ? "end" : "start";
        g.append(svgEl("text",{x:x(r.x)+(anchor==="end"?-10:10),y:y(r.y)+(r.dy || -9),
          "text-anchor":anchor},r.name));
      }
    });
    return g;
  });
}

export function allocation(id, counts, modelColors) {
  paint(id, (w) => {
    const total = counts.reduce((a,b) => a+b,0), h=220;
    const g = svgRoot(w,h,"Holdout allocation from SAGE to 3B, 7B and 14B");
    const left=42,right=w-112, span=145;
    let from=38, to=26;
    g.append(svgEl("text",{x:0,y:17},"Holdout"),svgEl("text",{x:right+13,y:17},"Selected model"),
      svgEl("rect",{x:left-9,y:from,width:9,height:span,rx:2,fill:"#a1e9da"}));
    counts.forEach((count,i) => {
      const width=span*count/total;
      const l=from,r=to;
      const bend=(right-left)*.48;
      const path="M"+left+","+l+" C"+(left+bend)+","+l+" "+(right-bend)+","+r+" "+right+","+r+
        " V"+(r+width)+" C"+(right-bend)+","+(r+width)+" "+(left+bend)+","+(l+width)+" "+left+","+(l+width)+"Z";
      const ribbon=svgEl("path",{d:path,fill:modelColors[i],opacity:.6});
      interact(ribbon,[3,7,14][i]+"B · "+fmt(count)+" problems · "+pct(count/total));
      g.append(ribbon,svgEl("rect",{x:right,y:r,width:8,height:width,rx:2,fill:modelColors[i]}),
        svgEl("text",{x:right+13,y:r+width/2+5},[3,7,14][i]+"B · "+fmt(count)));
      from+=width;
      to+=width+12;
    });
    g.append(svgEl("text",{x:left-9,y:205},fmt(total)+" tasks"));
    return g;
  });
}

