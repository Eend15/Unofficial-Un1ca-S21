# UN1CA mod setupwizard: UN1CA's own page (texts and pictures come from setup_wizard_res.py)
import os
DEX = ['classes.dex']
def edit(s): s.patch(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'patches', 'setupwizard', 'disclaimer-page.patch'))
