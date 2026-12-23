# UN1CA unica/patches/rro  (ADAPTED: values come from this phone's own product image instead of a copy; decided one by one in build_rro.py)
# Brightness table and light steps of the 1100 nit panel, cutout, corners and status bar in dp and mm so they follow the resolution.
PRODUCT=$W/product PRODUCT_META=$W; cp -al "$DONOR/product" "$PRODUCT"; cp "$DONOR/fs_config-product" "$DONOR/file_context-product" "$W/"
BT=${BUILD_TOOLS:-$HOME/android-sdk/build-tools/36.0.0} KEY=${P3S_KEY:-$P/keys/p3s_platform}; mkdir -p "$W/rro"
"$BT/aapt2" dump resources "$SYS/framework/framework-res.apk" | awk '$1=="resource"{print $3}' > "$W/rro/names"; [ "$(wc -l < "$W/rro/names")" -gt 5000 ]
for n in framework-res SystemUI; do
    d=${n}__r12sxxx__auto_generated_rro_product s=${n}__p3sxxx__auto_generated_rro_product; f=$W/rro/names; [ $n = framework-res ] || f=
    debugfs -R "dump \"/overlay/$s.apk\" \"$W/rro/$s.apk\"" "$STOCK/product.img" 2>/dev/null; [ -s "$W/rro/$s.apk" ]
    apktool d -f -o "$W/rro/donor-$n" "$DONOR/product/overlay/$d.apk" > "$W/rro/log" 2>&1; apktool d -f -o "$W/rro/stock-$n" "$W/rro/$s.apk" >> "$W/rro/log" 2>&1
    python3 -I "$HERE/build_rro.py" "$W/rro/donor-$n" "$W/rro/stock-$n" "$W/rro/$n" $f
    java -jar "$P/tools/bin/apktool.jar" b "$W/rro/$n" -o "$W/rro/$n.u" >> "$W/rro/log" 2>&1; "$BT/zipalign" -f 4 "$W/rro/$n.u" "$W/rro/$n.z"
    rm "$PRODUCT/overlay/$d.apk"
    "$BT/apksigner" sign --key "$KEY.pk8" --cert "$KEY.x509.pem" --v4-signing-enabled false --out "$PRODUCT/overlay/$s.apk" "$W/rro/$n.z"; chmod 644 "$PRODUCT/overlay/$s.apk"
    sed -i "s#${n}__r12sxxx__#${n}__p3sxxx__#" "$W/fs_config-product" "$W/file_context-product"
done
[ "$(cat "$W/fs_config-product" "$W/file_context-product" | grep -cE '(framework-res|SystemUI)__p3sxxx__')" = 4 ]
