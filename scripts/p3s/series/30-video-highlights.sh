# UN1CA unica/mods/paradigm, media context analyzer  (ADAPTED, from MonsterROM; mca/ holds its checked contract)
# The donor finds people, pets and actions in videos with models built for the S24 FE's own NPU. UN1CA's three TFLite models run on the GPU;
# five instructions in the donor's library choose the GPU, full precision and the .tfl names. Every input is checked by its SHA-256.
D=$SYS/etc/mediacontextanalyzer; M=$P/rom/prebuilts/samsung/a56xnaxx/system/etc/mediacontextanalyzer; L=$SYS/lib64/libmediacontextanalyzer.so; C=$HERE/mca/apply.py
python3 -I "$C" --target p3s --aliases "$D" --library "$L" --models "$M"
for f in Detection:human-pet-det_SR-V131 Pose:human-pet-pose_SR-V200 Keyword:keyword-classification_SR-V031; do a=${f%%:*} m=${f#*:}.tflite
    [ -L "$D/$a.nnc" ]; n=$(readlink "$D/$a.nnc"); rm "$D/$a.nnc" "$D/$n"; unmeta "system/etc/mediacontextanalyzer/$a.nnc"; unmeta "system/etc/mediacontextanalyzer/$n"
    if [ -f "$M/$m" ]; then cp "$M/$m" "$D/$m"; else cat "$M/$m.00" "$M/$m.01" > "$D/$m"; fi
    chmod 644 "$D/$m"; ln -s "$m" "$D/$a.tfl"; meta "system/etc/mediacontextanalyzer/$m" 0 0 644 system_file; meta "system/etc/mediacontextanalyzer/$a.tfl" 0 0 777 system_file
done
python3 -I "$C" --target p3s --models "$D"
cp "$L" "$W/mca.so"; rm "$L"; mv "$W/mca.so" "$L"; chmod u+w "$L"; python3 -I "$C" --target p3s --library "$L" --apply; chmod 644 "$L"
F=$SYS/etc/floating_feature.xml; ! grep -q MEDIA_CONTEXT_ANALYZER "$F"; [ "$(grep -c '</SecFloatingFeatureSet>' "$F")" = 1 ]
sed 's#</SecFloatingFeatureSet>#    <SEC_FLOATING_FEATURE_MMFW_CONFIG_MEDIA_CONTEXT_ANALYZER_CORE>GPU</SEC_FLOATING_FEATURE_MMFW_CONFIG_MEDIA_CONTEXT_ANALYZER_CORE>\n    <SEC_FLOATING_FEATURE_MMFW_SUPPORT_MEDIA_CONTEXT_ANALYZER>TRUE</SEC_FLOATING_FEATURE_MMFW_SUPPORT_MEDIA_CONTEXT_ANALYZER>\n&#' "$F" > "$W/t"
rm "$F"; mv "$W/t" "$F"; chmod 644 "$F"
