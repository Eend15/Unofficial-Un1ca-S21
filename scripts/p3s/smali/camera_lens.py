# No lens change during a UHD 60 recording. This phone records UHD 60 with each rear lens, but cannot change it while recording: the lens is
# chosen beforehand (camera-feature.xml, as in its own firmware: physical-zoom-supported="true", seamless-zoom-support="false"). When a
# recording starts the app takes the other lens buttons away only if the mode has BOTH values. No newer phone has the first without the
# second, so here the buttons stayed and worked. Now the first value alone decides.
DEX = ['classes2.dex']
def edit(s):
    s.inside('te/g', 'A(Lx8/h1;)V', '''invoke-virtual {v4}, Lte/u;->r()Z
        move-result v4
        if-eqz v4, :cond_b
        invoke-virtual {v7}, Lvc/k;->g()I
        move-result v4''', '''invoke-virtual {v7}, Lvc/k;->g()I
        move-result v4''')
