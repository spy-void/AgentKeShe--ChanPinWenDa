const $ = (id) => document.getElementById(id),
  esc = (s) =>
    String(s)
      .replaceAll("&", "&amp;")
      .replaceAll("<", "&lt;")
      .replaceAll(">", "&gt;");
let historyLimit = 3;
let chats = JSON.parse(localStorage.atlas || "[]"),
  cur = 0,
  busy = false;
const empty = () => ({ book: "", items: [] });
if (!chats.length) chats.push(empty());
function save() {
  try {
    localStorage.atlas = JSON.stringify(chats);
  } catch {
    $("stats").textContent = "浏览器存储已满，请清理历史";
  }
}
function choose(i) {
  if (busy) return;
  cur = i;
  $("side").classList.remove("open");
  draw();
  $("q").focus();
}
function fresh() {
  if (busy) return;
  chats.unshift(empty());
  choose(0);
}
$("fresh").onclick = fresh;
$("menu").onclick = () => $("side").classList.toggle("open");
$("remove").onclick = () => {
  if (!busy && confirm("删除当前会话？")) {
    chats.splice(cur, 1);
    if (!chats.length) chats.push(empty());
    save();
    choose(0);
  }
};
$("product").onchange = () => {
  chats[cur].book = $("product").value;
  save();
};
const samples = [
  ["家居清洁", "石头 G10S Pro 的滤网怎么清洗？"],
  ["影音设备", "DJI Mic 2 如何开启单独录音？"],
  ["网络设置", "TP-Link 路由器如何设置访客网络？"],
  ["厨房电器", "美的电饭煲如何预约煮饭？"],
];
function draw() {
  let c = chats[cur];
  $("product").value = c.book;
  $("sessions").innerHTML = chats
    .map(
      (x, i) =>
        '<button class="' +
        (i === cur ? "active" : "") +
        '" onclick="choose(' +
        i +
        ')">' +
        esc(x.items[0]?.q || "新会话") +
        "</button>",
    )
    .join("");
  $("list").innerHTML = c.items.length
    ? ""
    : '<section><div class="brand">ATLAS　/　产品知识库</div><h1>想查哪一项操作？</h1><p>说出型号和问题，查看手册原文、插图与操作步骤。</p><div class="cards">' +
      samples
        .map(
          ([a, b], i) =>
            '<button onclick="sample(' +
            i +
            ')"><b>' +
            a +
            " ↗</b>" +
            b +
            "</button>",
        )
        .join("") +
      "</div></section>";
  c.items.forEach((x, i) => {
    let html = esc(x.answer || "")
      .replace(/\*\*([^*]+)\*\*/g, "<b>$1</b>")
      .replace(/\[([1-9][0-9]*)\]/g, (m, n) =>
        x.refs?.[n - 1]
          ? '<button class="tag" onclick="ref(' +
            i +
            "," +
            (n - 1) +
            ')">' +
            m +
            "</button>"
          : m,
      );
    $("list").insertAdjacentHTML(
      "beforeend",
      '<div class="ask">' +
        esc(x.q) +
        '</div><div class="brand">◩　Atlas</div>' +
        (x.answer
          ? '<div class="reply">' +
            html +
            '</div><div id="refs' +
            i +
            '"></div><details><summary>检索过程</summary>' +
            x.trace.map(esc).join("<br>") +
            "</details>"
          : '<p class="wait">正在检索手册并核对上下文…</p>'),
    );
    if (x.refs?.length) ref(i, 0);
  });
  $("feed").scrollTop = $("feed").scrollHeight;
}
function ref(i, j) {
  let a = chats[cur].items[i].refs,
    r = a[j];
  $("refs" + i).innerHTML =
    '<div class="paper"><img loading="lazy" src="/page/' +
    r.id +
    '" onclick="enlarge(this)" alt="放大手册第' +
    r.page +
    '页"><div><b>' +
    esc(r.book.replaceAll("_", " ")) +
    "</b><br>" +
    a
      .map(
        (x, k) =>
          '<button class="tag ' +
          (k === j ? "on" : "") +
          '" onclick="ref(' +
          i +
          "," +
          k +
          ')">[' +
          (k + 1) +
          "] p." +
          x.page +
          "</button>",
      )
      .join("") +
    '<div class="excerpt">' +
    esc(r.text) +
    "</div><small>PDF 第 " +
    r.page +
    " 页 · 点击原图放大" +
    (r.scan ? " · 经 OCR 处理" : "") +
    "</small></div></div>";
}
function enlarge(img) {
  let z = $("zoom");
  z.lastElementChild.src = img.src;
  z.lastElementChild.style.width = "100%";
  z.showModal();
}
function sample(i) {
  $("q").value = samples[i][1];
  $("product").value = "";
  $("product").onchange();
  $("form").requestSubmit();
}
$("q").onkeydown = (e) => {
  if (e.key === "Enter" && !e.shiftKey && !e.isComposing) {
    e.preventDefault();
    $("form").requestSubmit();
  }
};
$("form").onsubmit = async (e) => {
  e.preventDefault();
  let q = $("q").value.trim();
  if (busy || !q) return;
  let c = chats[cur],
    history = c.items
      .filter((x) => x.answer && !x.error)
      .slice(-historyLimit)
      .map(({ q, answer, book }) => ({ q, answer, book }));
  busy = $("send").disabled = $("product").disabled = true;
  $("q").value = "";
  let x = { q };
  c.items.push(x);
  draw();
  try {
    let r = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ q, book: c.book, history }),
    });
    let data = await r.json();
    if (!r.ok) throw Error(data.error);
    Object.assign(x, data);
  } catch (err) {
    Object.assign(x, {
      answer: "请求失败，" + err.message,
      trace: [],
      error: true,
    });
    $("q").value = q;
  } finally {
    busy = $("send").disabled = $("product").disabled = false;
    save();
    draw();
  }
};
async function statusCheck() {
  try {
    let s = await (await fetch("/api/status")).json();
    historyLimit = s.history_limit;
    if ($("product").length === 1) {
      s.books.forEach((b) =>
        $("product").add(new Option(b.replaceAll("_", " "), b)),
      );
      draw();
    }
    $("stats").textContent =
      s.books.length + " 份手册 · " + s.chunks + " 个片段";
    $("state").textContent = s.ready ? "● Qwen3-4B 在线" : "模型加载中";
    if (!s.ready) setTimeout(statusCheck, 3000);
  } catch {
    $("state").textContent = "服务离线";
  }
}
draw();
statusCheck();
