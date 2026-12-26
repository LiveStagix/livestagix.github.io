const { test, expect } = require("@playwright/test");
const fs = require("node:fs/promises");
const path = require("node:path");
const AxeBuilder = require("@axe-core/playwright").default;

const pages = [
  { path: "/", name: "Home" },
  { path: "/user-guide/", name: "User Guide" },
  { path: "/about/", name: "About" },
  { path: "/privacy-policy/", name: "Privacy Policy" },
  { path: "/security/", name: "Security" },
];

const releaseDigest = "a".repeat(64);
const releaseAsset = (name) => ({
  name,
  size: 12345678,
  digest: "sha256:" + releaseDigest,
  browser_download_url: "https://example.invalid/" + name,
});

async function installDeterministicReleaseResponses(page) {
  await page.route("**/release.json", (route) =>
    route.fulfill({
      status: 200,
      contentType: "application/json",
      body: JSON.stringify({
        tag_name: "v1.85",
        published_at: "2026-12-01T00:00:00Z",
        html_url: "https://github.com/LiveStagix/LiveWP-Releases/releases/tag/v1.85",
        assets: {
          "arm64-v8a": releaseAsset("LiveStagix_arm64-v8a.apk"),
          universal: releaseAsset("LiveStagix.apk"),
        },
        asset: releaseAsset("LiveStagix.apk"),
      }),
    }),
  );

  await page.route("https://api.github.com/repos/LiveStagix/LiveWP-Releases/releases/latest", (route) =>
    route.fulfill({
      status: 200,
      contentType: "application/json",
      body: JSON.stringify({
        tag_name: "v1.85",
        published_at: "2026-12-01T00:00:00Z",
        html_url: "https://github.com/LiveStagix/LiveWP-Releases/releases/tag/v1.85",
        assets: [
          releaseAsset("LiveStagix.apk"),
          releaseAsset("LiveStagix_arm64-v8a.apk"),
        ],
      }),
    }),
  );

  await page.route("https://raw.githubusercontent.com/LiveStagix/LiveWP-Releases/Stable/security/scan-status.json", (route) =>
    route.fulfill({
      status: 200,
      contentType: "application/json",
      body: JSON.stringify({
        schemaVersion: 2,
        packages: {},
      }),
    }),
  );
}

function collectBrowserDiagnostics(page) {
  const firstPartyFailures = [];
  const externalFailures = [];
  const origin = "http://127.0.0.1:4173";

  page.on("pageerror", (error) => firstPartyFailures.push("Page exception: " + error.message));
  page.on("console", (message) => {
    if (message.type() === "error") {
      const location = message.location();
      const entry = "Console error: " + message.text();
      if (!location.url || location.url.startsWith(origin)) {
        firstPartyFailures.push(entry);
      } else {
        externalFailures.push(entry + " (" + location.url + ")");
      }
    }
  });
  page.on("requestfailed", (request) => {
    const entry = request.url() + " (" + request.failure()?.errorText + ")";
    if (request.url().startsWith(origin)) {
      firstPartyFailures.push("First-party request failed: " + entry);
    } else {
      externalFailures.push("External request failed: " + entry);
    }
  });

  return { firstPartyFailures, externalFailures };
}

test.describe("Page smoke checks", () => {
  for (const item of pages) {
    test(item.name + " renders its primary content and shared navigation", async ({ page }, testInfo) => {
      const diagnostics = collectBrowserDiagnostics(page);
      await installDeterministicReleaseResponses(page);
      const response = await page.goto(item.path, { waitUntil: "networkidle" });

      expect(response, item.name + " response").not.toBeNull();
      expect(response.status(), item.name + " HTTP status").toBe(200);
      await expect(page.locator("main h1").first()).toBeVisible();
      await expect(page.locator("main h1").first()).not.toBeEmpty();
      await expect(page.locator("#primary-nav")).toBeAttached();
      await expect(page.locator(".footer")).toBeAttached();
      await expect(page.locator("link[rel='stylesheet'][href*='styles.css']")).toHaveCount(1);
      expect(diagnostics.firstPartyFailures, item.name + " first-party browser diagnostics").toEqual([]);
      if (diagnostics.externalFailures.length) {
        await testInfo.attach("external-browser-diagnostics", {
          body: diagnostics.externalFailures.join("\\n"),
          contentType: "text/plain",
        });
      }
    });
  }
});

test.describe("Responsive layout", () => {
  for (const item of pages) {
    for (const viewport of [
      { name: "mobile", width: 390, height: 844 },
      { name: "tablet", width: 768, height: 1024 },
      { name: "desktop", width: 1440, height: 900 },
    ]) {
      test(item.name + " has no horizontal page overflow at " + viewport.name, async ({ page }) => {
        await page.setViewportSize({ width: viewport.width, height: viewport.height });
        await installDeterministicReleaseResponses(page);
        await page.goto(item.path, { waitUntil: "networkidle" });

        const dimensions = await page.evaluate(() => ({
          viewport: document.documentElement.clientWidth,
          document: document.documentElement.scrollWidth,
        }));

        expect(
          dimensions.document,
          item.name + " document width " + dimensions.document + " exceeds viewport " + dimensions.viewport,
        ).toBeLessThanOrEqual(dimensions.viewport + 1);
      });
    }
  }
});

test.describe("Shared header layout", () => {
  for (const item of pages) {
    for (const viewport of [
      { name: "compact desktop", width: 1280, height: 900, compact: true },
      { name: "compact wide desktop", width: 1440, height: 900, compact: true },
      { name: "compact near-breakpoint desktop", width: 1559, height: 900, compact: true },
      { name: "full-navigation desktop", width: 1600, height: 900, compact: false },
    ]) {
      test(item.name + " header fits at " + viewport.name, async ({ page }) => {
        await page.setViewportSize({ width: viewport.width, height: viewport.height });
        await installDeterministicReleaseResponses(page);
        await page.goto(item.path, { waitUntil: "networkidle" });

        const brand = page.locator(".topbar > .brand");
        const toggle = page.locator("#menu-toggle");
        const nav = page.locator("#primary-nav");
        const cta = page.locator(".topbar > .nav-cta");

        await expect(brand).toBeVisible();
        await expect(cta).toBeVisible();
        await expect(cta).toHaveCSS("white-space", "nowrap");

        if (viewport.compact) {
          await expect(toggle).toBeVisible();
          await expect(nav).toBeHidden();
        } else {
          await expect(toggle).toBeHidden();
          await expect(nav).toBeVisible();
        }

        const boxes = await Promise.all(
          [brand, ...(viewport.compact ? [toggle] : [nav]), cta].map((element) =>
            element.boundingBox(),
          ),
        );
        for (let first = 0; first < boxes.length; first++) {
          for (let second = first + 1; second < boxes.length; second++) {
            const a = boxes[first];
            const b = boxes[second];
            const overlaps =
              a.x < b.x + b.width - 1 &&
              a.x + a.width > b.x + 1 &&
              a.y < b.y + b.height - 1 &&
              a.y + a.height > b.y + 1;
            expect(overlaps, item.name + " header elements " + first + " and " + second + " overlap").toBe(false);
          }
        }
      });
    }
  }
});

test("User Guide search opens its listbox and navigates to a matching topic", async ({ page }) => {
  await installDeterministicReleaseResponses(page);
  await page.goto("/user-guide/", { waitUntil: "networkidle" });

  const input = page.getByRole("combobox", {
    name: "Search features, settings or questions",
  });
  const results = page.getByRole("listbox", { name: "Matching guide topics" });

  await input.fill("gyro");
  await expect(input).toHaveAttribute("aria-expanded", "true");
  await expect(results).toBeVisible();

  const firstResult = results.getByRole("option").first();
  await expect(firstResult).toBeVisible();
  await firstResult.click();

  await expect(input).toHaveAttribute("aria-expanded", "false");
  await expect(page).toHaveURL(/#.+/);
});

test("mobile navigation opens, closes with Escape, and closes after choosing a link", async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await installDeterministicReleaseResponses(page);
  await page.goto("/", { waitUntil: "networkidle" });

  const toggle = page.locator("#menu-toggle");
  const nav = page.locator("#primary-nav");

  await expect(toggle).toHaveAttribute("aria-expanded", "false");
  await toggle.click();
  await expect(toggle).toHaveAttribute("aria-expanded", "true");
  await expect(nav).toHaveClass(/is-open/);

  await page.keyboard.press("Escape");
  await expect(toggle).toHaveAttribute("aria-expanded", "false");
  await expect(toggle).toBeFocused();

  await toggle.click();
  await nav.getByRole("link", { name: "User Guide" }).click();
  await expect(toggle).toHaveAttribute("aria-expanded", "false");
  await expect(page).toHaveURL(/\/user-guide\/$/);
});

test("footer groups collapse on mobile and remain open on desktop", async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await installDeterministicReleaseResponses(page);
  await page.goto("/", { waitUntil: "networkidle" });

  const group = page.locator(".footer-nav-group").first();
  await expect(group).not.toHaveAttribute("open", "");

  await group.locator(":scope > summary").click();
  await expect(group).toHaveAttribute("open", "");

  await page.setViewportSize({ width: 1280, height: 900 });
  await expect(group).toHaveAttribute("open", "");
});

test("homepage release selector updates the selected APK and checksum", async ({ page }) => {
  await installDeterministicReleaseResponses(page);
  await page.goto("/", { waitUntil: "networkidle" });

  await expect(page.locator("#release-version")).toContainText("1.85");
  await expect(page.locator("#download-apk")).toHaveAttribute("href", /LiveStagix\.apk/);
  await expect(page.locator("#checksum-details")).toBeVisible();
  await expect(page.locator("#release-checksum")).toHaveText(releaseDigest.toUpperCase());

  const selector = page.locator("#abi-download-select");
  if (await selector.count()) {
    await selector.selectOption("arm64-v8a");
    await expect(page.locator("#download-apk")).toHaveAttribute("href", /LiveStagix_arm64-v8a\.apk/);
  }
});

test("security page loads package metadata and exposes the package selector", async ({ page }) => {
  await installDeterministicReleaseResponses(page);
  await page.goto("/security/", { waitUntil: "networkidle" });

  await expect(page.locator("#package-select")).toBeEnabled();
  await expect(page.locator("#release-version")).toContainText("1.85");
  await expect(page.locator("#release-filename")).toContainText("LiveStagix.apk");
  await expect(page.locator("#release-sha")).toHaveText(releaseDigest);
});


test.describe("Page links and in-page navigation", () => {
  for (const item of pages) {
    test(item.name + " has no broken first-party page links", async ({ page, request, baseURL }) => {
      await installDeterministicReleaseResponses(page);
      await page.goto(item.path, { waitUntil: "networkidle" });

      const hrefs = await page.locator("a[href]").evaluateAll((links) =>
        links.map((link) => link.getAttribute("href")).filter(Boolean),
      );
      const paths = new Set();

      for (const href of hrefs) {
        if (href.startsWith("#") || href.startsWith("mailto:") || href.startsWith("tel:")) continue;
        const url = new URL(href, baseURL);
        if (url.origin !== baseURL && url.hostname !== "livestagix.github.io") continue;
        paths.add(url.pathname + url.search);
      }

      const failures = [];
      for (const path of paths) {
        const response = await request.get(new URL(path, baseURL).href);
        if (!response.ok()) failures.push(path + " returned HTTP " + response.status());
      }

      expect(failures, item.name + " broken first-party links").toEqual([]);
    });
  }
});

test("homepage FAQ disclosures open and close", async ({ page }) => {
  await installDeterministicReleaseResponses(page);
  await page.goto("/", { waitUntil: "networkidle" });

  const faq = page.locator(".faq-item").first();
  await expect(faq).not.toHaveAttribute("open", "");
  await faq.locator(":scope > summary").click();
  await expect(faq).toHaveAttribute("open", "");
});

test("User Guide table-of-contents links point to existing sections", async ({ page }) => {
  await installDeterministicReleaseResponses(page);
  await page.goto("/user-guide/", { waitUntil: "networkidle" });

  const links = await page.locator(".guide-toc a[href^='#']").evaluateAll((items) =>
    items.map((item) => item.getAttribute("href").slice(1)),
  );
  expect(links.length).toBeGreaterThan(0);

  for (const id of links) {
    await expect(page.locator("#" + id)).toHaveCount(1);
  }
});


test("capture visual baseline review screenshots", async ({ page }, testInfo) => {
  test.setTimeout(120_000);

  test.skip(
    process.env.CAPTURE_VISUAL_BASELINES !== "true",
    "Enable capture_visual_baselines on manual dispatch or push a Development commit containing [capture-visual-baselines].",
  );

  const viewports = [
    { name: "mobile", width: 390, height: 844 },
    { name: "desktop", width: 1440, height: 900 },
  ];
  let screenshotsCaptured = 0;

  for (const item of pages) {
    for (const viewport of viewports) {
      await page.setViewportSize({ width: viewport.width, height: viewport.height });
      await installDeterministicReleaseResponses(page);
      await page.goto(item.path, { waitUntil: "networkidle" });
      await page.locator("main h1").first().waitFor({ state: "visible" });
      await page.evaluate(() => document.fonts.ready);

      // Scroll through the document so IntersectionObserver-backed reveal effects
      // and viewport-triggered content are activated before the full-page capture.
      await page.evaluate(async () => {
        const step = Math.max(1, Math.floor(window.innerHeight * 0.75));
        let previousHeight = 0;
        let stableHeightPasses = 0;

        while (stableHeightPasses < 2) {
          const height = document.documentElement.scrollHeight;
          if (height === previousHeight) {
            stableHeightPasses += 1;
          } else {
            previousHeight = height;
            stableHeightPasses = 0;
          }

          for (let position = 0; position < height; position += step) {
            window.scrollTo(0, position);
            await new Promise((resolve) => window.setTimeout(resolve, 100));
          }

          window.scrollTo(0, height);
          await new Promise((resolve) => window.setTimeout(resolve, 150));
        }

        await Promise.all(
          Array.from(document.images, (image) =>
            image.complete ? Promise.resolve() : image.decode().catch(() => undefined),
          ),
        );
        window.scrollTo(0, 0);
      });

      await page.waitForTimeout(750);
      const unrevealedElements = await page.locator(".reveal").evaluateAll((elements) =>
        elements
          .filter((element) => Number.parseFloat(getComputedStyle(element).opacity) < 0.99)
          .map((element) => element.className),
      );
      expect(unrevealedElements, item.name + " elements remain hidden before screenshot").toEqual([]);

      const slug = item.name.toLowerCase().replace(/[^a-z0-9]+/g, "-");
      const screenshotPath = testInfo.outputPath("visual-review", slug + "-" + viewport.name + ".png");
      await fs.mkdir(path.dirname(screenshotPath), { recursive: true });
      await page.screenshot({
        path: screenshotPath,
        fullPage: true,
        animations: "disabled",
      });
      screenshotsCaptured += 1;
    }
  }

  expect(screenshotsCaptured, "all page and viewport screenshots must be captured").toBe(
    pages.length * viewports.length,
  );
});

test("every published page has no WCAG 2.1 A/AA axe violations", async ({ page }) => {
  const violationsByPage = [];

  for (const item of pages) {
    await installDeterministicReleaseResponses(page);
    await page.goto(item.path, { waitUntil: "networkidle" });

    const results = await new AxeBuilder({ page })
      .withTags(["wcag2a", "wcag2aa", "wcag21a", "wcag21aa"])
      .analyze();

    for (const violation of results.violations) {
      violationsByPage.push({
        page: item.name,
        id: violation.id,
        impact: violation.impact,
        description: violation.description,
        nodes: violation.nodes.map((node) => node.target),
      });
    }
  }

  expect(violationsByPage, "Accessibility violations across all published pages").toEqual([]);
});
