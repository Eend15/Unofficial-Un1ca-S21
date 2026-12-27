# UN1CA mods: hide developer status, hide installed apps, higher fps in games (DIRECT classes, ADAPTED calls, REIMPLEMENTED system part)
# The page itself comes from 23-options. Keybox and Play Integrity are their own series (44, 45, selected
# together with this one); only Google Photos stays out. See the migration matrix: the full Spoof page = 23 31 44 45.
edit_code framework/framework.jar spoof_framework.py
edit_code framework/services.jar spoof_services.py
