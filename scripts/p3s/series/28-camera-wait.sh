# Camera app: no false "Camera failed" when the picture processor is released at the last moment
edit_code priv-app/SamsungCamera/SamsungCamera.apk camera_wait.py
# and no lens change during a UHD 60 recording, which this phone cannot do
edit_code priv-app/SamsungCamera/SamsungCamera.apk camera_lens.py
# Scene optimizer on by default, as in the stock camera app
edit_code priv-app/SamsungCamera/SamsungCamera.apk camera_scene_optimizer.py
