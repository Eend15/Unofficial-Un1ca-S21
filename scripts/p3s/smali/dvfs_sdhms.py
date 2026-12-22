DEX = ['classes.dex']
def edit(s):
    s.replace('c4/c', 'const-string v1, "dvfs_policy_default"', 'const-string v1, "dvfs_policy_exynos2100_xx"')
    s.replace('k4/e', 'const-string p1, "dvfs_policy_default"', 'const-string p1, "dvfs_policy_exynos2100_xx"')
