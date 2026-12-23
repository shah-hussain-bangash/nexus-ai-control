"""Select an explicit Playwright engine for the quotation regression scope."""
import os

def launch_quotation_browser(playwright):
    selected=os.environ.get('NEXUS_TEST_BROWSER','chromium')
    if selected not in ('chromium','firefox','webkit'):
        raise ValueError('NEXUS_TEST_BROWSER must be chromium, firefox or webkit.')
    executable=os.environ.get('NEXUS_TEST_CHROMIUM')
    if executable and selected!='chromium':
        raise ValueError('The Chromium executable override cannot be used for another browser engine.')
    browser=getattr(playwright,selected).launch(executable_path=executable or None)
    if browser.browser_type.name!=selected:
        browser.close()
        raise RuntimeError('The launched browser engine does not match the selected test scope.')
    return browser
