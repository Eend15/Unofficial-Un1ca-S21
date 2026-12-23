DEX = ['classes.dex']
def edit(s): s.replace('com/android/providers/settings/DatabaseHelper', 'const-string v0, "2"\ngoto :goto_0\n:cond_0\nconst-string v0, "0"\n:goto_0\ninvoke-static {v0}, Ljava/lang/Integer;->parseInt(Ljava/lang/String;)I\nmove-result v0\nconst/4 v1, 0x1\nif-ge v0, v1, :cond_1',
    'const-string v0, "3"\ngoto :goto_0\n:cond_0\nconst-string v0, "0"\n:goto_0\ninvoke-static {v0}, Ljava/lang/Integer;->parseInt(Ljava/lang/String;)I\nmove-result v0\nconst/4 v1, 0x1\nif-ge v0, v1, :cond_1')
