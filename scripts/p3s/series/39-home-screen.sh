# Home screen the way the owner uses it: that layout is the default for a new user, and the Finder button is on.
C=priv-app/TouchWizHome_2017/TouchWizHome_2017.apk; mkdir -p "$W/home"
APKTOOL=$P/tools/bin/apktool.jar BUILD_TOOLS=$BT python3 -I "$HERE/home_layout_res.py" "$SYS/$C" "$W/home/new.apk" "$HERE/apps/home/default_workspace.xml" "$SYS/framework/framework-res.apk" "$W/home"
rm "$SYS/$C"; mv "$W/home/new.apk" "$SYS/$C"; chmod 644 "$SYS/$C"
edit_code $C launcher_finder.py
