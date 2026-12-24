# Weather wallpaper and My FanCam (not in UN1CA; asked for by the owner). Both are in the donor's own apps, only switched off.
# My FanCam follows a person. Its own two models (Locator, Reid) are built for the S24 FE's NPU, but have the same shape as the ones the
# highlight finder uses: the GPU/CPU models of series 30 take their place.
D=$SYS/etc/mediacontextanalyzer; L=$SYS/lib64/libmediacontextanalyzer.so
for f in Locator:Detection Reid:Pose; do a=${f%%:*} m=$(readlink "$D/${f#*:}.tfl"); [ -f "$D/$m" ]; [ -L "$D/$a.nnc" ]
    n=$(readlink "$D/$a.nnc"); rm "$D/$a.nnc" "$D/$n"; unmeta "system/etc/mediacontextanalyzer/$a.nnc"; unmeta "system/etc/mediacontextanalyzer/$n"
    ln -s "$m" "$D/$a.tfl"; meta "system/etc/mediacontextanalyzer/$a.tfl" 0 0 777 system_file
done
cp "$L" "$W/mca.so"; rm "$L"; mv "$W/mca.so" "$L"; chmod u+w "$L"; python3 -I "$HERE/mca/fancam.py" "$L"; chmod 644 "$L"
F=$SYS/etc/floating_feature.xml; ! grep -qE "GENWEATHER|TARGET_TRACKING" "$F"; [ "$(grep -c '_WALLPAPER_STYLE>VIDEO,MOTION<' "$F")" = 1 ]
sed -e 's#_WALLPAPER_STYLE>VIDEO,MOTION<#_WALLPAPER_STYLE>VIDEO,MOTION,GENWEATHER<#' -e 's#</SecFloatingFeatureSet>#    <SEC_FLOATING_FEATURE_MMFW_SUPPORT_TARGET_TRACKING>TRUE</SEC_FLOATING_FEATURE_MMFW_SUPPORT_TARGET_TRACKING>\n&#' "$F" > "$W/t"
rm "$F"; mv "$W/t" "$F"; chmod 644 "$F"
edit_code priv-app/DressRoom/DressRoom.apk weather_wallpaper.py
