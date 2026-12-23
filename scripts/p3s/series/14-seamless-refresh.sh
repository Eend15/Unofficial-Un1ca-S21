# No flicker when the adaptive refresh rate goes between 120 and 60 Hz: the vendor's display driver library asks for the 60 Hz mode that
# shares the 120 Hz panel clock (60HS) instead of the one with its own clock (60NS). See patch_hwc_vrr.py. Step 6 puts it in the vendor image.
mkdir -p "$W/vendor-edit"; python3 -I "$HERE/patch_hwc_vrr.py" "$TGT/vendor/lib64/libexynosdisplay.so" "$W/vendor-edit/libexynosdisplay.so"
