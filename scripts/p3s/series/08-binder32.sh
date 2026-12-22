# Not from UN1CA (its donors still have 32-bit libraries). Android 17 renumbered the service manager's commands; the 32-bit libbinder
# from this phone's Android 15 firmware needs the new numbers, or the video encoder blocks the camera after every recording.
python3 -I "$HERE/patch_binder32.py" "$SYS/lib/libbinder.so" "$SYS/lib64/libbinder.so" "$W/libbinder32.so"
cat "$W/libbinder32.so" > "$SYS/lib/libbinder.so"
