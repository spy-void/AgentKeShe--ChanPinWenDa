const { chromium } = require("playwright-core");
(async () => {
  const b = await chromium.launch({ channel: "chrome", headless: true });
  try {
    const p = await b.newPage({ viewport: { width: 1366, height: 870 } });
    p.on("pageerror", (e) => console.log(e.message));
    await p.goto(
      "http://127.0.0.1:" + require("../config/settings.json").api_port + "/",
    );
    await p.waitForSelector("#product option:nth-child(17)", {
      state: "attached",
    });
    await p.screenshot({ path: "docs/assets/home.png" });
    await p.locator("#q").fill("宇树G1灵巧手有多少自由度？");
    await p.locator("#send").click();
    await p.waitForSelector(".paper img", { timeout: 90000 });
    await p.locator(".paper img").evaluate((i) => i.decode());
    await p.waitForTimeout(500);
    await p.screenshot({ path: "docs/assets/chat.png" });
    await p.locator(".paper img").click();
    await p.waitForSelector("dialog[open]");
    await p.keyboard.press("Escape");
    await p.reload();
    await p.waitForSelector(".paper");
    console.log(await p.locator(".reply").innerText());
    await p.click("#fresh");
    await p.waitForSelector(".cards");
    console.log("ok");
  } finally {
    await b.close();
  }
})();
