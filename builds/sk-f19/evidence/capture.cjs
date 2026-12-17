const pw = require('/Users/ryanmessner/.npm/_npx/e41f203b7505f1fb/node_modules/playwright');
const launch = pw.chromium.launch.bind(pw.chromium);
pw.chromium.launch = async options => {
  const browser = await launch(options);
  const createContext = browser.newContext.bind(browser);
  browser.newContext = async options => {
    const context = await createContext(options);
    context.on('page', page => {
      (async () => {
        const panel = page.locator('#__walkthrough_panel');
        await panel.getByText('Try this feature',{exact:true}).waitFor();
        await page.screenshot({path:`${__dirname}/${process.env.THEME}-intro.png`});
        await panel.getByRole('button',{name:'Next',exact:true}).click();
        await panel.getByRole('button',{name:'Next',exact:true}).waitFor({state:'visible'});
        await page.waitForFunction(() => !document.querySelector('#__walkthrough_panel').shadowRoot.querySelector('#next').disabled);
        await page.screenshot({path:`${__dirname}/${process.env.THEME}-changed.png`});
        await panel.getByRole('button',{name:'Next',exact:true}).click();
        await page.locator('#saved').filter({hasText:'Saved Ryan Messner'}).waitFor({state:'visible'});
        await page.waitForFunction(() => !document.querySelector('#__walkthrough_panel').shadowRoot.querySelector('#next').disabled);
        await panel.getByRole('button',{name:'Next',exact:true}).click();
        await page.locator('#error').waitFor({state:'visible'});
        await panel.getByRole('button',{name:'Complete',exact:true}).waitFor();
        await panel.getByRole('button',{name:'Back',exact:true}).click();
        await panel.getByText('Step 2 of 3',{exact:true}).waitFor();
        console.log(`${process.env.THEME}: intro, changed, all Next actions, and Back passed at 1440x900`);
        await page.close();
      })().catch(async error => { console.error(error); process.exitCode=1; await page.close(); });
    });
    return context;
  };
  return browser;
};
