# UN1CA unica/patches/product_feature/resolution  (REIMPLEMENTED: Android 17 has Samsung's newer multi resolution code, so no old surfaceflinger,
# bootanimation or gamemanager patch is needed; the floating feature is set by series 01)
for r in FW_SUPPORT_MULTI_RESOLUTION FW_MULTI_RESOLUTION_POLICY FW_DENSITY_MAPPING; do enable_rune framework/framework.jar $r; done
edit_code priv-app/SecSettings/SecSettings.apk resolution_settings.py
# The framework scales density from the 1440 pixel mode: 600, 450 and 300 dpi, as on stock.
printf '%s\n' '' '# p3s: density of the 1440 pixel mode; the vendor value is the one for 1080' qemu.sf.lcd_density=600 >> "$SYS/build.prop"
