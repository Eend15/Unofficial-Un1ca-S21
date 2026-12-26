# Scene optimizer is on by default, as in this phone's own camera app. The app turns it off for the model name of the S24 FE,
# which this ROM reports (the software comes from that phone). Only the default changes: a saved choice stays.
DEX = ['classes2.dex']
def edit(s):
    s.inside('c5/f', 'p1()Z', '''if-eqz p0, :cond_3
        return v2
        :cond_3
        return v3''', ''':cond_3
        return v3''')
