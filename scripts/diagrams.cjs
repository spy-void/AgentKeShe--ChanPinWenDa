// 将 Markdown 的 Mermaid 源码编译为离线可看的自包含图册。
const fs = require("node:fs"),
  { chromium } = require("playwright-core");
(async () => {
  const source = fs.readFileSync("docs/架构与流程.md", "utf8");
  const diagrams = [
    ...source.matchAll(/^## (.+)\r?\n\s*```mermaid\r?\n([\s\S]*?)```/gm),
  ];
  if (!diagrams.length) throw Error("未找到图");
  const browser = await chromium.launch({ channel: "chrome" });
  try {
    const page = await browser.newPage();
    await page.addScriptTag({
      path:
        process.env.MERMAID_JS || "node_modules/mermaid/dist/mermaid.min.js",
    });
    await page.evaluate(() =>
      mermaid.initialize({
        startOnLoad: false,
        theme: "base",
        fontFamily: "Microsoft YaHei, sans-serif",
        flowchart: { htmlLabels: false },
        themeVariables: {
          primaryColor: "#e5f6ee",
          primaryBorderColor: "#258376",
          primaryTextColor: "#123c39",
          lineColor: "#4c7770",
          secondaryColor: "#fff3da",
          tertiaryColor: "#eef2fa",
        },
      }),
    );
    let html =
      '<!doctype html><html lang="zh-CN"><meta charset="utf-8"><title>Atlas · 架构图册</title><style>body{font:16px/1.7 Microsoft YaHei,sans-serif;background:#f4f7f6;color:#183b35;margin:4% auto;width:94%;max-width:1440px}a{color:#126455;margin-right:18px}section{background:white;padding:20px;margin:28px 0;border-radius:15px;overflow:auto;break-before:page}svg{display:block;margin:auto;cursor:zoom-in}svg.zoom{max-width:none!important;width:165%!important;cursor:zoom-out}nav{position:sticky;top:0;background:#f4f7f6;padding:12px 0;z-index:1}</style><h1>Atlas · 架构图册</h1><p>点击图形可放大或还原。图中参数对应默认配置。</p><nav>' +
      diagrams
        .map(([, t], i) => '<a href="#d' + i + '">' + t + "</a>")
        .join("") +
      "</nav>";
    for (const [i, [, t, s]] of diagrams.entries()) {
      const svg = await page.evaluate(
        async ([i, s]) => (await mermaid.render("atlas" + i, s)).svg,
        [i, s],
      );
      html +=
        '<section id="d' + i + '"><h2>' + t + "</h2>" + svg + "</section>";
      console.log(t, svg.length);
    }
    fs.writeFileSync(
      "docs/架构图册.html",
      html +
        '<script>document.querySelectorAll("svg").forEach(s=>s.onclick=()=>s.classList.toggle("zoom"))</script></html>',
    );
  } finally {
    await browser.close();
  }
})();
