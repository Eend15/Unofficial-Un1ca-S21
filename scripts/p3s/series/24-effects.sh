# UN1CA unica/mods/settings, last two options: live blur and launcher animation type  (ADAPTED: inside existing framework methods)
edit_code framework/framework.jar options_framework.py
# the same as this phone's own firmware: blur on, animation type 0 = HighEnd
[ "$(tail -c1 "$SYS/build.prop" | wc -l)" = 1 ]; printf '%s\n' persist.sys.unica.nativeblur=true persist.sys.unica.launcher_anim_type=0 >> "$SYS/build.prop"
