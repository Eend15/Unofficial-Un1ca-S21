# UN1CA unica/patches/product_feature/fingerprint  (REIMPLEMENTED in the other direction: the donor reader is optical, this one ultrasonic)
edit_code framework/framework.jar fingerprint_framework.py
edit_code framework/services.jar fingerprint_services.py
edit_code system_ext/priv-app/SystemUI/SystemUI.apk fingerprint_systemui.py
edit_code priv-app/BiometricSetting/BiometricSetting.apk fingerprint_biometricsetting.py
