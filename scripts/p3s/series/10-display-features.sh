# UN1CA unica/patches/product_feature, display part  (ADAPTED: same values, new places in the Android 17 code)
# Colour engine functions, refresh rate type, supported rates and the brightness limits below which 60/120 Hz switching would flicker.
# Every value was read from this phone's own firmware (HZC2). Not needed any more: secinputdev-service (constant is unused).
edit_code framework/framework.jar display_framework.py
edit_code framework/services.jar display_services.py
edit_code framework/gamemanager.jar display_gamemanager.py
edit_code priv-app/SecSettings/SecSettings.apk display_settings.py
edit_code priv-app/SettingsProvider/SettingsProvider.apk display_settingsprovider.py
edit_code system_ext/priv-app/SystemUI/SystemUI.apk display_systemui.py
