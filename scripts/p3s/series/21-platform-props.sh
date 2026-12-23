# UN1CA platform/exynos2100 edge_lighting and stock_props  (DIRECT)
# ro.factory.model is the real model of this phone. The codec property is UN1CA's setting for this older video HAL.
# Left out: alsa.conf and the pen sounds; no program or library in system or vendor refers to them.
B=$SYS/build.prop; chmod u+w "$B"; ! grep -qE '^(ro.factory.model|debug.codec2.stop_hal_before_surface)=' "$B"
grep -q '^ro.audio.spatializer_enabled=true' "$B"
printf '%s\n' ro.factory.model=SM-G998B debug.codec2.stop_hal_before_surface=1 >> "$B"
