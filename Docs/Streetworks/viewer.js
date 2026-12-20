"use strict";
const byId = id => document.getElementById(id);
const strip = byId("strip"), modes = byId("modes"), compare = byId("compare");
const photo = byId("photo"), split = byId("split"), mix = byId("mix");
const imagePath = (scene, suffix="") => "shots/" + scene.id + suffix + ".png";
const pad = value => String(value).padStart(2, "0");
const sections = ["全部","建筑","街道","桥隧与轨道","农庄","公园与机场","玻璃"];
let list = scenes, active, options, mode, divided = false;

function button(label, action) {
  const b = document.createElement("button");
  b.type = "button";
  b.textContent = label;
  b.addEventListener("click", action);
  return b;
}

function renderFrame() {
  const [suffix, label] = options[mode];
  const canCompare = !suffix && active.options.includes("before");
  const glass = active.options === "glass";
  if (!canCompare) divided = false;
  const path = imagePath(active, suffix);
  if (photo.getAttribute("src") !== path) photo.src = path;
  photo.alt = [active.area,active.title,label].join(" · ");
  byId("open").href = path;
  const hd=byId("hd");
  hd.hidden=divided || !!suffix || !fullHD.has(active.id);
  if (hd.hidden) hd.removeAttribute("href");
  else hd.href="full/"+active.id+".png";
  byId("key").textContent = "UE 5.8   /   " + label;
  [...modes.children].forEach((b,i) => b.setAttribute("aria-pressed", i===mode));
  split.hidden = !divided;
  if (divided) byId("base").src = imagePath(active,"Before");
  compare.hidden = !canCompare;
  compare.setAttribute("aria-pressed", divided);
  compare.textContent = divided ? "退出对照" : "拖动对照";
  const note = byId("helper");
  note.textContent = divided ? "拖动分界线，查看同机位开关细节层的差别。" :
    glass ? "选择不同阶段查看单片玻璃的破坏过程。" :
    (suffix && active.options.includes("before")) ? "切回日间可拖动对照。" : "";
  note.hidden = !note.textContent;
}

function choose(scene) {
  active = scene;
  const n = list.indexOf(scene);
  const glass = scene.options === "glass";
  options = glass ? [["Intact","完整"],["Impact","击中"],["Broken","破碎后"]] : [["","日间"]];
  if (scene.options.includes("sunset")) options.push(["Sunset","落日"]);
  if (scene.options.includes("night")) options.push(["Night","夜间"]);
  byId("title").textContent = scene.title;
  byId("caption").textContent = scene.text;
  byId("area").textContent = scene.area;
  byId("count").textContent = pad(n+1)+" / "+pad(list.length);
  mode = 0;
  modes.replaceChildren();
  if (options.length>1) {
    options.forEach(([,label],index) => {
      modes.append(button(label,()=>{ mode=index; renderFrame(); }));
    });
  }
  [...strip.children].forEach((b,i) => {
    b.setAttribute("aria-current",i===n);
    if (i!==n) return;
    const cell=b.getBoundingClientRect(), track=strip.getBoundingClientRect();
    if (cell.x<track.x || cell.right>track.right) {
      strip.scrollLeft += cell.x-track.x-(track.width-cell.width)/2;
    }
  });
  renderFrame();
}

function filter(section,target) {
  list = section === "全部" ? scenes : scenes.filter(s=>s.section===section);
  [...byId("filter").children].forEach(b=>b.setAttribute("aria-pressed",b.textContent===section));
  strip.replaceChildren();
  strip.scrollLeft = 0;
  for (const scene of list) {
    const b=button(scene.title,()=>choose(scene));
    const img=new Image();
    img.alt="";
    img.loading="lazy";
    img.src=imagePath(scene,scene.options==="glass"?"Intact":"");
    b.prepend(img);
    strip.append(b);
  }
  divided=false;
  choose(target || list[0]);
}

function shift(step) {
  choose(list[(list.indexOf(active)+step+list.length)%list.length]);
}
byId("next").onclick=()=>shift(1);
byId("prev").onclick=()=>shift(-1);
compare.onclick=()=>{divided=!divided; renderFrame()};
mix.oninput=()=>{
  byId("frame").style.setProperty("--split",mix.value+"%");
  mix.setAttribute("aria-valuetext","关闭细节层 "+mix.value+"%");
};
document.addEventListener("keydown",e=>{
  if (e.target===mix || e.altKey || e.ctrlKey || e.metaKey) return;
  if (!["ArrowLeft","ArrowRight"].includes(e.key)) return;
  e.preventDefault();
  shift(e.key==="ArrowRight"?1:-1);
});
for (const section of sections) {
  byId("filter").append(button(section,()=>filter(section)));
}
const id=new URLSearchParams(location.search).get("view");
filter("全部",scenes.find(s=>s.id===id));
