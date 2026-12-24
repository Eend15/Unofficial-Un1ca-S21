# UN1CA mods/settings for Android 17: older widget settings without Samsung's two colour bundles are normal, not an error
import os
DEX = 'all'
def edit(s): s.patch(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'patches', 'settings', 'widget-state-services.patch'))
