# UN1CA target/p3s/camera, platform/exynos2100 camera and blobs  (ADAPTED: file set worked out and tested on the phone with the Android 17 camera app)
# The camera app and its AI libraries are built for the S24 FE's sensors and NPU. The hardware side comes from this phone's own firmware.
stock_dir() { debugfs -R "ls -p $1" "$STOCK/system.img" 2>/dev/null | awk -F/ '$6!="" && $6!="." && $6!=".."{print $6}' | sort; }
swap() { [ -f "$SYS/$1" ] || { echo "not in donor: $1"; exit 1; }; rm "$SYS/$1"; from_stock "/system/$1" "$SYS/$1"; chmod 644 "$SYS/$1"; }
add() { [ ! -e "$SYS/$1" ] || { echo "already there: $1"; exit 1; }; from_stock "/system/$1" "$SYS/$1"; chmod 644 "$SYS/$1"; meta "system/$1" 0 0 644 system_lib_file; }
# 1. Image codec node: the app only knows v2 (v1 crashes it).
[ "$(grep -c 'image_codec.samsung.v1' "$SYS/etc/floating_feature.xml")" = 1 ]; sed -i 's/image_codec\.samsung\.v1/image_codec.samsung.v2/' "$SYS/etc/floating_feature.xml"
# 2. Camera options: S21 Ultra hardware values, the new app's software options.
CF=$P/rom/target/p3s/camera/camera-feature.xml; from_stock /system/cameradata/camera-feature.xml "$W/cf-stock.xml"
python3 -I "$HERE/merge_camera_features.py" "$SYS/cameradata/camera-feature.xml" "$W/cf-stock.xml" "$CF" "$W/cf.xml"
python3 -I -c 'import sys,xml.dom.minidom as m; m.parse(sys.argv[1])' "$W/cf.xml"; rm "$SYS/cameradata/camera-feature.xml"; cp "$W/cf.xml" "$SYS/cameradata/camera-feature.xml"; chmod 644 "$SYS/cameradata/camera-feature.xml"
# 3. Night, zoom, HDR, food, sticker and scene libraries with the models for this NPU.
for l in libhigh_res.arcsoft libsame_source_hdr.arcsoft libsuperresolution.arcsoft libsuperresolution_raw.arcsoft libsuperresolution_wrapper_v2.camera.samsung \
    libsuperresolutionraw_wrapper_v2.camera.samsung libuwsuperresolution.arcsoft libuwsuperresolution_wrapper_v1.camera.samsung libSceneDetector_v1.camera.samsung \
    libeden_wrapper_system libsecuresnap_aidl.snap.samsung; do add lib64/$l.so; done
for l in libMultiFrameProcessing30.camera.samsung libMultiFrameProcessing30.snapwrapper.camera.samsung libMultiFrameProcessing30Tuning.camera.samsung \
    libSwIsp_core.camera.samsung libSwIsp_wrapper_v1.camera.samsung libLocalTM_pcc.camera.samsung libhumantracking.arcsoft libhumantracking_util.camera.samsung \
    libimage_enhancement.arcsoft liblow_light_hdr.arcsoft libfacialrestoration.arcsoft libFacialStickerEngine.arcsoft libFood.camera.samsung libFoodDetector.camera.samsung \
    libsnap_aidl.snap.samsung libdualcam_portraitlighting_gallery_360_lite; do swap lib64/$l.so; done
# 4. Portrait models for the Exynos 2100 NPU.
D=cameradata/portrait_data; (cd "$W/system" && find system/$D -mindepth 1 | sort) > "$W/portrait-old"; drop_paths < "$W/portrait-old"
(cd "$W/system" && xargs -d '\n' rm < "$W/portrait-old"); n=0
for f in $(stock_dir /system/$D); do from_stock "/system/$D/$f" "$SYS/$D/$f"; chmod 644 "$SYS/$D/$f"; meta "system/$D/$f" 0 0 644 system_file; n=$((n+1)); done; [ $n = 4 ]
# 5. Rear portrait: this phone has its own blur library in /vendor/lib64. The donor's copy in /system hides it and aborts (stack corruption),
# because it expects dual_portrait_product.json of the newer vendor. The model edits UN1CA makes in the vendor files are not needed:
# the library reads ro.boot.em.model first and loads "Palette_P3" here.
for l in libDualCamBokehCapture.camera.samsung libdualcam_refocus_image libhigh_dynamic_range_bokeh; do
    [ -f "$SYS/lib64/$l.so" ] || { echo "not in donor: $l" >&2; exit 1; }
    mkdir -p "$W/moved-out"; mv -n "$SYS/lib64/$l.so" "$W/moved-out/"; echo "system/lib64/$l.so"; done > "$W/bokeh-old"
drop_paths < "$W/bokeh-old"
echo "  camera: 11 libraries added, 16 replaced, $n portrait files, 3 donor blur libraries removed"
