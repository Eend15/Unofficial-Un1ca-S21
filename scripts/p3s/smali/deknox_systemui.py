# UN1CA mods/deknox: BLDP and mPOS answers in SystemUI's copy of the Knox SDK
DEX = ['classes5.dex']
def edit(s):
    for m in ('isBldpEventSupported()Z', 'isMposSupported()Z'): s.stub('com/samsung/android/knox/integrity/EnhancedAttestationPolicy', m, 0)
