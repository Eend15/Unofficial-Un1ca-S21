# UN1CA "dvfs": touch and CPU speed policy of the Exynos 2100. The donor's apps still contain Samsung's file for it.
DEX = ['classes.dex']
F = 'com/android/server/ssrm/Feature'
def edit(s):
    s.replace(F, 'const-string v5, "dvfs_policy_default"', 'const-string v5, "dvfs_policy_exynos2100_xx"')
    s.replace(F, 'const-string v4, "siop_r12s_s5e9945"', 'const-string v4, "siop_p3s_exynos2100"')
