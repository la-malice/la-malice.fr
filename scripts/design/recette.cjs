const { chromium } = require("playwright");
const assert = require("node:assert/strict");
(async () => {
  let b = await chromium.launch();
  try {
    let source = require("node:url").pathToFileURL(
      process.argv[2] + "/index.html",
    ).href;
    let path = require("node:url").pathToFileURL(
      process.argv[3] + "/index.html",
    ).href;
    let errors = [];
    let p = await b.newPage();
    p.on("pageerror", (e) => errors.push(e.message));
    await p.route("https://**/*", (r) =>
      /^https:\/\/(hatcast.app\/v1\/public\/|fonts\.(gstatic|googleapis)\.com\/)/.test(
        r.request().url(),
      )
        ? r.continue()
        : r.abort(),
    );
    const content = () =>
      p.evaluate(() =>
        [
          ...document.querySelectorAll(
            "body :is(a,h1,h2,h3,h4,p,summary,button[data-gallery],img,figcaption)",
          ),
        ].map((e) => [
          e.textContent.trim(),
          e.getAttribute("href"),
          e.getAttribute("src"),
          e.dataset.gallery,
        ]),
      );
    await p.goto(source);
    let baseline = await content();
    for (let width of [1440, 390, 320, 768, 1024, 1920]) {
      await p.setViewportSize({ width, height: 900 });
      await p.emulateMedia({
        reducedMotion: width === 320 ? "reduce" : "no-preference",
      });
      await p.goto(path);
      await p.evaluate(async () => {
        await document.fonts.ready;
        await Promise.all(
          [...document.images].map((i) => {
            i.loading = "eager";
            return i.decode().catch(() => console.log("missing"));
          }),
        );
      });
      assert(
        JSON.stringify(await content()) === JSON.stringify(baseline),
        "Contenu différent",
      );
      let info = await p.evaluate(() => [
        document.body.scrollWidth,
        document.documentElement.scrollWidth,
        document.querySelector("h1").offsetHeight,
        document.querySelector(".hero-photo").getBoundingClientRect().top,
        document.querySelector(".hero").offsetHeight,
        getComputedStyle(document.querySelector(".foam i")).animationPlayState,
      ]);
      console.log(
        width,
        info,
        await p.evaluate(() =>
          [...document.images]
            .filter((i) => !i.naturalWidth)
            .map((i) => i.className),
        ),
        await p.evaluate(() =>
          document.fonts.check('800 32px "Bricolage Grotesque"'),
        ),
      );
      assert.equal(info[1], width);
      assert.equal(
        await p.evaluate(() =>
          [...document.images].every((i) => i.naturalWidth > 0),
        ),
        true,
      );
      assert.equal(info[5], width === 320 ? "paused" : "running");
      if (process.argv[4])
        await p.screenshot({
          path: process.argv[4] + "/" + width + ".png",
          fullPage: true,
        });
      if (width === 1440 || width === 390) {
        await p.addStyleTag({
          content: "html {scroll-behavior:auto !important}",
        });
        await p.click(".motion");
        assert.equal(
          await p
            .locator(".foam i")
            .first()
            .evaluate((i) => getComputedStyle(i).animationPlayState),
          "paused",
        );
        await p.click(".motion");
        if (width === 390) {
          await p.click(".mobile-menu summary");
          await p.click('.mobile-menu a[href="#dates"]');
          assert.equal(
            await p.locator(".mobile-menu").getAttribute("open"),
            null,
          );
        } else await p.click(".hero-actions .button");
        assert(p.url().endsWith("#dates"));
        for (let summary of await p.locator(".event-details summary").all()) {
          await summary.click();
          assert(await summary.evaluate((s) => s.parentElement.open));
          await summary.click();
        }
        assert.equal(await p.locator(".avis-selection figure").count(), 3);
        let galleries = await p.locator("[data-gallery]").all();
        assert.equal(galleries.length, 6);
        for (let g of galleries) {
          await g.click({ timeout: 3000 });
          let title = await g.getAttribute("data-title");
          assert(await p.locator("dialog").isVisible());
          assert.equal(
            await p.locator("#avis-retrouvailles").isVisible(),
            title === "Retrouvailles",
          );
          if (await p.locator('[data-step="1"]').isVisible()) {
            await p.click('[data-step="1"]');
            await p.click('[data-step="-1"]');
          }
          await p.keyboard.press("Escape");
          await p.waitForSelector("dialog", { state: "hidden", timeout: 1500 });
        }
        assert(
          await p.evaluate(() =>
            Array.from(document.querySelectorAll('a[href^="#"]')).every((a) =>
              document.getElementById(a.hash.slice(1)),
            ),
          ),
        );
        console.log(width, "navigation, avis et galeries OK");
      }
    }
    assert.deepEqual(errors, []);
    console.log("OK", baseline.length, "éléments");
  } finally {
    await b.close();
  }
})();
