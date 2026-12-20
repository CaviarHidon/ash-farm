"use strict";

const byId = id => document.getElementById(id);
const {farm, shops} = TRADE_TOUR;
const scenes = [
  ["NorthStreet", "农庄北街", "NORTH STREET", "布鲁克林", "沿北街向东可到 Q 线国王公路站", "白天"],
  ["FarmQuarter", "农庄鸟瞰", "FARM QUARTER", "布鲁克林", "从农庄南侧望向北街与高架", "44 个街格"],
  ["NorthCorner", "街角宿舍", "LODGING", "布鲁克林", "宿舍和杂货铺共用街角", "巡览第 17 站"],
  ["NorthCanopy", "杂货铺前", "PROVISIONS", "布鲁克林", "雨棚下面是配给箱和破损的橱窗", "巡览第 12 站"],
  ["Refill", "净水站", "REFILL", "布鲁克林", "店外设有双罐补水装置", "巡览第 20 站"],
  ["NorthSunset", "北街落日", "SUNSET", "布鲁克林", "从宿舍门前向西看", "黄昏"],
  ["NorthNight", "夜归农庄", "NIGHTFALL", "布鲁克林", "右侧围墙内是农庄", "夜间"],
  ["CityRuin", "沿街废墟", "RUBBLE", "布鲁克林", "断墙与裸露钢筋留在原址", "全城 620 处"],
  ["CityQueensRoofs", "皇后区坡屋", "QUEENS", "皇后区", "沿高架看坡屋和坍塌地块", "新增 135 处废墟"],
  ["CitySunrise", "纽约天际线", "MANHATTAN", "曼哈顿", "从布鲁克林一侧远望曼哈顿桥群和高楼", "清晨"],
].map(([shot, name, sign, district, note, tag], i) => ({
  shot, name, sign, district, note, tag, code: "S" + i,
}));
const cover = scenes[0];
const pages = [...scenes, ...shops];
const search = byId("search");
const list = byId("list");
const photo = byId("photo");
const modal = document.querySelector("dialog");
const large = modal.querySelector("img");
const buttons = new Map();
let current, filtered = pages, coverMissing = false;

function number(page) {
  return page.code || String(page.id + 1).padStart(2, "0");
}

function recenter() {
  const item = buttons.get(current);
  if (!item || item.hidden) return;
  const box = item.getBoundingClientRect();
  const pane = list.getBoundingClientRect();
  if (box.top < pane.top || box.bottom > pane.bottom) {
    list.scrollTop += box.top - pane.top - (pane.height - box.height) / 2;
  }
}

function filter() {
  const query = search.value.trim().toLowerCase().replace(/第\s*(\d+)\s*站/g, "第$1站");
  filtered = pages.filter(page => {
    const words = [number(page), page.name, page.sign, page.district, page.lot,
      page.code ? "街景" : "第" + (page.id + 11) + "站"];
    const matches = /^\d+$/.test(query) ? !page.code && Number(query) === page.id + 1
      : words.join(" ").toLowerCase().includes(query);
    const match = !(page === cover && coverMissing) && matches;
    buttons.get(page).hidden = !match;
    return match;
  });
  const count = filtered.filter(page => !page.code).length;
  byId("total").value = query ? filtered.length + " 项" : (filtered.length - count) + " 景 · " + count + " 套";
  byId("empty").hidden = filtered.length !== 0;
  list.scrollTop = 0;
  recenter();
}

function address(page) {
  if (page.code) {
    byId("area").textContent = page.district;
    byId("door").textContent = page.note;
    byId("range").textContent = page.tag;
    return;
  }
  const [x, y] = page.door;
  const heading = Math.atan2(x - farm[0], y - farm[1]) * 4 / Math.PI;
  const compass = ["北", "东北", "东", "东南", "南", "西南", "西", "西北"];
  const direction = compass[(Math.round(heading) + 8) % 8];
  byId("area").textContent = page.district + " · 街格 (" + page.lot.join(", ") + ")";
  byId("door").textContent = "门位 (" + x.toFixed(1) + ", " + y.toFixed(1) + ") 米";
  byId("range").textContent = "农庄" + direction + "方 " + page.distance_m.toFixed(1) + " 米";
}

function openLarge() {
  large.alt = photo.alt;
  large.src = photo.src;
  byId("original").href = photo.src;
  byId("original").textContent = current.name + " · 原图 ↗";
  if (!modal.open) modal.showModal();
}

function select(page) {
  if (!page || page === current) return;
  if (page === cover && coverMissing) page = shops[0];
  const focused = list.contains(document.activeElement);
  buttons.get(current)?.removeAttribute("aria-current");
  current = page;
  if (!filtered.includes(page)) {
    search.value = "";
    filter();
  }
  buttons.get(page).setAttribute("aria-current", "page");
  if (focused) buttons.get(page).focus({preventScroll: true});
  recenter();
  byId("number").textContent = number(page);
  byId("name").textContent = page.name;
  byId("sign").textContent = page.sign + (page.code ? "" : " · 巡览第" + (page.id + 11) + "站");
  address(page);
  document.title = page.name + " · 灰线街屋图册";
  byId("missing").hidden = true;
  byId("enlarge").disabled = true;
  photo.hidden = true;
  photo.alt = page.name + (page.code ? "街景" : "室内") + "实机图";
  photo.src = (page.code && page !== cover ? "../Look/" : "shots/") + page.shot + ".png";
  if (modal.open) openLarge();
  history.replaceState(null, "", "#" + page.shot);
}

function turn(delta) {
  const sequence = filtered.length ? filtered : pages;
  const at = sequence.indexOf(current);
  if (at < 0) select(delta > 0 ? sequence[0] : sequence.at(-1));
  else select(sequence[(at + delta + sequence.length) % sequence.length]);
}

function fromURL() {
  const shot = location.hash.slice(1) || new URLSearchParams(location.search).get("view");
  select(pages.find(page => page.shot === shot) || cover);
}

for (const page of pages) {
  const item = document.createElement("a");
  item.className = "entry";
  item.href = "#" + page.shot;
  item.title = page.sign;
  const badge = document.createElement("span");
  badge.textContent = number(page);
  item.append(badge, page.name);
  item.addEventListener("click", event => {
    if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    select(page);
    if (matchMedia("(max-width:850px)").matches) {
      document.querySelector("article").scrollIntoView({block: "nearest"});
    }
  });
  list.append(item);
  buttons.set(page, item);
}

photo.addEventListener("load", () => {
  photo.hidden = false;
  recenter();
  byId("enlarge").disabled = false;
});
photo.addEventListener("error", () => {
  if (current === cover) {
    coverMissing = true;
    filter();
    select(scenes[1]);
    return;
  }
  modal.close();
  byId("missing").textContent = "未找到 " + current.shot + ".png";
  byId("missing").hidden = false;
});
search.addEventListener("input", filter);
search.addEventListener("keydown", event => {
  if (event.isComposing || event.key !== "Enter" || !filtered.length) return;
  event.preventDefault();
  select(filtered[0]);
  search.blur();
});
byId("enlarge").onclick = openLarge;
byId("close").onclick = () => modal.close();
byId("prev").onclick = byId("zoomPrev").onclick = () => turn(-1);
byId("next").onclick = byId("zoomNext").onclick = () => turn(1);
window.addEventListener("keydown", event => {
  if (event.isComposing || event.altKey || event.metaKey || event.ctrlKey || event.target === search) return;
  switch (event.key) {
    case "ArrowLeft": turn(-1); break;
    case "ArrowRight": turn(1); break;
    case "Home": select(cover); break;
    case "End": select(shops.at(-1)); break;
    default: return;
  }
  event.preventDefault();
});
window.addEventListener("hashchange", fromURL);
window.addEventListener("resize", recenter);
filter();
fromURL();
