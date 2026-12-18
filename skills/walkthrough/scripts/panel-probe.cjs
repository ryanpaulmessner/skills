// CLI browser-test preload: exercise the real player without production test hooks.
const assert = require('node:assert/strict');
const path = require('node:path');
// Load only Playwright here: loading browser.cjs would cache the CLI before main runs.
const pw = require(process.env.WALKTHROUGH_PLAYWRIGHT);
const waitTimeout = (() => {
  if (process.env.WALKTHROUGH_PROBE_TIMEOUT_MS === undefined) return 20000;
  const value = Number(process.env.WALKTHROUGH_PROBE_TIMEOUT_MS);
  if (!Number.isFinite(value) || value <= 0) throw new RangeError('invalid WALKTHROUGH_PROBE_TIMEOUT_MS');
  return value;
})();
const launch = pw.chromium.launch.bind(pw.chromium);
pw.chromium.launch = async options => {
  const browser = await launch({...options,headless:!process.env.WALKTHROUGH_HEADED});
  const createContext = browser.newContext.bind(browser);
  browser.newContext = async options => {
    const context = await createContext(options);
    context.on('page', page => {
      (async () => {
        const panel = page.locator('#__walkthrough_panel');
        const button = name => panel.getByRole('button',{name,exact:true});
        const waitEnabled = id => page.waitForFunction(
          selector => {
            const el = document.querySelector('#__walkthrough_panel')?.shadowRoot?.querySelector(selector);
            return Boolean(el && !el.disabled);
          },
          `#${id}`,
          {timeout:waitTimeout},
        );
        const screenshot = async state => {
          if (process.env.WALKTHROUGH_EVIDENCE) await page.screenshot({path:path.join(process.env.WALKTHROUGH_EVIDENCE,`round1-${process.env.THEME}-${state}.png`)});
        };
        await button('Next').click({timeout:waitTimeout});
        await waitEnabled('next');
        await button('Collapse').click({timeout:waitTimeout});
        await button('Step 1 of 3').waitFor({timeout:waitTimeout});
        assert.ok((await panel.boundingBox()).width < 180);
        await screenshot('collapsed');
        await page.locator('#corner').click({timeout:waitTimeout});
        assert.equal(await page.locator('#corner').textContent(),'Clicked');
        await button('Step 1 of 3').click({timeout:waitTimeout});
        await button('Move left').click({timeout:waitTimeout});
        await button('Move right').waitFor({timeout:waitTimeout});
        assert.equal((await panel.boundingBox()).x,16);
        await screenshot('left');
        await button('Collapse').click({timeout:waitTimeout});
        // Advance while collapsed to verify the saved presentation after a full goto.
        await Promise.all([
          page.waitForEvent('domcontentloaded',{timeout:waitTimeout}),
          page.evaluate(() => { setTimeout(() => window.__walkthroughMove('next'),0); }),
        ]);
        await button('Step 2 of 3').waitFor({timeout:waitTimeout});
        assert.equal((await panel.boundingBox()).x,16);
        // Step 2 is done only when its check passes. Back also re-enables after a failed step, so wait for focus first.
        // Playwright shares one mouse per page, so clicking the tab during step 2 would replace its click and move focus.
        await page.locator('#editor:focus').waitFor({timeout:waitTimeout});
        await button('Step 2 of 3').click({timeout:waitTimeout});
        await waitEnabled('back');
        await button('Back').click({timeout:waitTimeout});
        await panel.getByText('Step 1 of 3',{exact:true}).waitFor({timeout:waitTimeout});
        await button('Move right').waitFor({timeout:waitTimeout});
        assert.equal((await panel.boundingBox()).x,16);
        await button('Next').click({timeout:waitTimeout});
        await waitEnabled('next');
        await button('Move right').click({timeout:waitTimeout});
        await button('Move left').waitFor({timeout:waitTimeout});
        assert.equal((await panel.boundingBox()).x,1084);
        await button('Next').click();
        await page.locator('#editor[data-chord=j]:focus').waitFor();
        await button('Complete').waitFor();
        console.log('PASS collapse, expand, uncovered app control, both edges, goto, Back and Next at 1440x900');
      })().catch(error => {console.error(error);process.exitCode=1;}).finally(() => page.close());
    });
    return context;
  };
  return browser;
};
