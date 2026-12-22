# UN1CA unica/patches/__floating_feature, platform/exynos2100/sff.sh, target/p3s/sff.sh  (ADAPTED)
# Hardware features from the S21 Ultra, software features from the donor; new Android 17 features are decided in floating_features_keep.txt.
from_stock /system/etc/floating_feature.xml "$W/ff-stock.xml"
python3 -I "$HERE/floating_features.py" "$P/rom/unica/patches/__floating_feature/customize.sh" "$SYS/etc/floating_feature.xml" "$W/ff-stock.xml" \
    "$W/ff.xml" "$HERE/floating_features_keep.txt" "$P/rom/platform/exynos2100/sff.sh" "$P/rom/target/p3s/sff.sh" > "$W/ff.log" || { tail -3 "$W/ff.log"; exit 1; }
tail -1 "$W/ff.log"; rm "$SYS/etc/floating_feature.xml"; cp "$W/ff.xml" "$SYS/etc/floating_feature.xml"; chmod 644 "$SYS/etc/floating_feature.xml"
