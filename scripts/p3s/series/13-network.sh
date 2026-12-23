# UN1CA unica/patches/product_feature, Wi-Fi and SIM part  (ADAPTED: values read from this phone's stock HZC2)
# Wi-Fi speed limits, no 6 GHz hotspot (the S21 Ultra has 6 GHz as a client only), tray for two SIM cards.
# Not needed: 6 GHz client support and back-off values, the donor already equals stock. RIL_FEATURES waits for a test with a SIM card.
edit_code framework/framework.jar network_framework.py
edit_code framework/semwifi-service.jar network_semwifi.py
