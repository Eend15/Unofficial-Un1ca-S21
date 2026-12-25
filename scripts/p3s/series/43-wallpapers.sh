# The owner's wallpapers (wallpaper-res of a newer S model): five moving "infinity" ones, played by the donor's SpriteWallpaper, and five pictures.
# The file is 590 MB and stays outside the repository. It was repacked, so Samsung's signature no longer fits; it gets ours. Contents unchanged.
N=$P/inputs/wallpaper/wallpaper-res.apk; C=priv-app/wallpaper-res/wallpaper-res.apk
echo "b84de0f33ff29e0191fb4db0083794b8945901d7a8e3dd98d8086b6973f01b13  $N" | sha256sum -c --quiet
"$BT/zipalign" -f -p 4 "$N" "$W/wall.apk"; rm "$SYS/$C"
"$BT/apksigner" sign --key "$KEY.pk8" --cert "$KEY.x509.pem" --v1-signing-enabled false --v2-signing-enabled false --v3-signing-enabled true --v4-signing-enabled false \
    --min-sdk-version 35 --alignment-preserved true --out "$SYS/$C" "$W/wall.apk"
rm "$W/wall.apk"; chmod 644 "$SYS/$C"
