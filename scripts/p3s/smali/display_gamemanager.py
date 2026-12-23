DEX = 'all'
P = 'const-string v0, "%s"\ninvoke-static {v0}, Ljava/lang/Integer;->parseInt(Ljava/lang/String;)I\nmove-result v0\niput v0, p0, Lcom/samsung/android/game/VrrManager;->mHfrMode:I'
def edit(s): s.replace('com/samsung/android/game/VrrManager', P % 2, P % 3)
