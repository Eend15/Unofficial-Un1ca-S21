# UN1CA unica/mods/paradigm, the other parts  (ADAPTED). The donor already has the audio eraser's libraries and models, newer than UN1CA's.
Q=$P/rom/prebuilts/samsung/pa2qxxx
put_app() { local d=$SYS/priv-app/$1; [ ! -e "$d" ]; mkdir "$d"; cat "$Q/system/priv-app/$1/$1".apk* > "$d/$1.apk"; echo "$2  $d/$1.apk" | sha256sum -c --quiet
    chmod 644 "$d/$1.apk"; meta "system/priv-app/$1" 0 0 755 system_file; meta "system/priv-app/$1/$1.apk" 0 0 644 system_file; }
# 1. Search by meaning in Settings: the real provider instead of the donor's empty stand-in (same package, both signed by Samsung)
rm "$SYS/priv-app/SemanticSearchCore-Stub/SemanticSearchCore-Stub.apk"; rmdir "$SYS/priv-app/SemanticSearchCore-Stub"
unmeta system/priv-app/SemanticSearchCore-Stub; unmeta system/priv-app/SemanticSearchCore-Stub/SemanticSearchCore-Stub.apk
put_app SemanticSearchCore e19ed0578454da0b050191c18932757b7a860623fe575cc8fe4fa1db330b23a6
# 2. Now brief
put_app Moments 0634e45742a25b63a1acc27f173387a60adb8048e068ff4bb32dcadcecc5d4e3
for f in etc/default-permissions/default-permissions-com.samsung.android.app.moments.xml etc/permissions/privapp-permissions-com.samsung.android.app.moments.xml etc/sysconfig/moments.xml; do
    [ ! -e "$SYS/$f" ]; cp "$Q/system/$f" "$SYS/$f"; chmod 644 "$SYS/$f"; meta "system/$f" 0 0 644 system_file; done
# 3. Pet detector of the photo functions (GPU/CPU model). Step 6 puts the files in the vendor image.
for f in config_thresholds.json studio_pd_cnn.info studio_pd_cnn.tflite; do f=etc/petdetector/studio_pd/$f; [ ! -e "$TGT/vendor/$f" ]
    mkdir -p "$W/vendor-edit/from/${f%/*}"; cp "$Q/vendor/$f" "$W/vendor-edit/from/$f"; echo "$f" >> "$W/vendor-edit/add"; done
(cd "$W/vendor-edit/from" && sha256sum -c --quiet "$HERE/series/33-petdetector.sha256")
# 4. Audio eraser: only the feature was missing
F=$SYS/etc/floating_feature.xml; ! grep -q MULTISOURCE_SEPARATOR "$F"; for f in etc/fastScanner.tflite etc/audio_ae_intervals.conf lib64/libmultisourceseparator.so; do [ -f "$SYS/$f" ]; done
sed 's#</SecFloatingFeatureSet>#    <SEC_FLOATING_FEATURE_AUDIO_CONFIG_MULTISOURCE_SEPARATOR>{FastScanning_6, SourceSeparator_4, Version_1.3.0}</SEC_FLOATING_FEATURE_AUDIO_CONFIG_MULTISOURCE_SEPARATOR>\n&#' "$F" > "$W/t"
rm "$F"; mv "$W/t" "$F"; chmod 644 "$F"
# 5. Brand sound in the sound picker
edit_code priv-app/SecSoundPicker/SecSoundPicker.apk brand_sound.py
