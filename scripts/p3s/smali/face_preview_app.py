"""BiometricSetting: show the camera picture while a face is registered.
The donor's face HAL (AIDL v4) draws the preview on the app's surface itself. This vendor's HAL (HIDL 3.0) sends every frame as NV21 instead;
the framework still delivers it to onImageProcessed(data, width, height, rotation, format, bundle), but the donor's app has no code for it: the
circle stays black. The app also says "Position your face in the frame" whatever is wrong; it has the texts that tell which way to move."""
DEX = ['classes.dex']
P = 'com/samsung/android/biometrics/app/setting/face/'
A = 'L' + P + 'FaceEnrollActivity;'
V = 'L' + P + 'FaceCameraPreview;'

FRAME = '''
.method public static turn(IIIII)Landroid/graphics/Matrix;
.locals 6
new-instance v0, Landroid/graphics/Matrix;
invoke-direct {v0}, Landroid/graphics/Matrix;-><init>()V
int-to-float v1, p0
int-to-float v2, p1
const/high16 v3, 0x40000000
div-float v4, v1, v3
neg-float v4, v4
div-float v5, v2, v3
neg-float v5, v5
invoke-virtual {v0, v4, v5}, Landroid/graphics/Matrix;->setTranslate(FF)V
int-to-float v4, p2
invoke-virtual {v0, v4}, Landroid/graphics/Matrix;->postRotate(F)Z
rem-int/lit16 v4, p2, 0xb4
if-eqz v4, :level
move v4, v1
move v1, v2
move v2, v4
:level
int-to-float v4, p3
div-float v1, v4, v1
neg-float v1, v1
int-to-float v5, p4
div-float v2, v5, v2
invoke-virtual {v0, v1, v2}, Landroid/graphics/Matrix;->postScale(FF)Z
div-float/2addr v4, v3
div-float/2addr v5, v3
invoke-virtual {v0, v4, v5}, Landroid/graphics/Matrix;->postTranslate(FF)Z
return-object v0
.end method

.method public static picture([BII)Landroid/graphics/Bitmap;
.locals 8
new-instance v0, Landroid/graphics/YuvImage;
move-object v1, p0
const/16 v2, 0x11
move v3, p1
move v4, p2
const/4 v5, 0x0
invoke-direct/range {v0 .. v5}, Landroid/graphics/YuvImage;-><init>([BIII[I)V
new-instance v1, Landroid/graphics/Rect;
const/4 v2, 0x0
invoke-direct {v1, v2, v2, p1, p2}, Landroid/graphics/Rect;-><init>(IIII)V
new-instance v3, Ljava/io/ByteArrayOutputStream;
invoke-direct {v3}, Ljava/io/ByteArrayOutputStream;-><init>()V
const/16 v4, 0x5a
invoke-virtual {v0, v1, v4, v3}, Landroid/graphics/YuvImage;->compressToJpeg(Landroid/graphics/Rect;ILjava/io/OutputStream;)Z
invoke-virtual {v3}, Ljava/io/ByteArrayOutputStream;->toByteArray()[B
move-result-object v0
array-length v1, v0
invoke-static {v0, v2, v1}, Landroid/graphics/BitmapFactory;->decodeByteArray([BII)Landroid/graphics/Bitmap;
move-result-object v0
return-object v0
.end method

.method public final frame(IIILandroid/os/Bundle;)V
.locals 8
if-eqz p4, :end
const-string v0, "memoryfile_descriptor"
invoke-virtual {p4, v0}, Landroid/os/Bundle;->getParcelable(Ljava/lang/String;)Landroid/os/Parcelable;
move-result-object v0
check-cast v0, Landroid/os/ParcelFileDescriptor;
if-eqz v0, :end
:try_start
invoke-static {v0}, Landroid/os/SharedMemory;->fromFileDescriptor(Landroid/os/ParcelFileDescriptor;)Landroid/os/SharedMemory;
move-result-object v0
:try_start_map
invoke-virtual {v0}, Landroid/os/SharedMemory;->mapReadOnly()Ljava/nio/ByteBuffer;
move-result-object v1
mul-int v2, p1, p2
mul-int/lit8 v2, v2, 0x3
div-int/lit8 v2, v2, 0x2
new-array v3, v2, [B
invoke-virtual {v1, v3}, Ljava/nio/ByteBuffer;->get([B)Ljava/nio/ByteBuffer;
invoke-static {v1}, Landroid/os/SharedMemory;->unmap(Ljava/nio/ByteBuffer;)V
:try_end_map
.catchall {:try_start_map .. :try_end_map} :unread
invoke-virtual {v0}, Landroid/os/SharedMemory;->close()V
invoke-virtual {p0}, Landroid/view/TextureView;->isAvailable()Z
move-result v0
if-eqz v0, :end
invoke-static {v3, p1, p2}, VIEW->picture([BII)Landroid/graphics/Bitmap;
move-result-object v3
invoke-virtual {p0}, Landroid/view/TextureView;->lockCanvas()Landroid/graphics/Canvas;
move-result-object v0
if-eqz v0, :end
invoke-virtual {v0}, Landroid/graphics/Canvas;->getWidth()I
move-result v1
invoke-virtual {v0}, Landroid/graphics/Canvas;->getHeight()I
move-result v2
invoke-static {p1, p2, p3, v1, v2}, VIEW->turn(IIIII)Landroid/graphics/Matrix;
move-result-object v1
new-instance v2, Landroid/graphics/Paint;
const/4 v4, 0x2
invoke-direct {v2, v4}, Landroid/graphics/Paint;-><init>(I)V
invoke-virtual {v0, v3, v1, v2}, Landroid/graphics/Canvas;->drawBitmap(Landroid/graphics/Bitmap;Landroid/graphics/Matrix;Landroid/graphics/Paint;)V
invoke-virtual {p0, v0}, Landroid/view/TextureView;->unlockCanvasAndPost(Landroid/graphics/Canvas;)V
:end
return-void
:unread
move-exception v1
invoke-virtual {v0}, Landroid/os/SharedMemory;->close()V
throw v1
:try_end
.catch Ljava/lang/Exception; {:try_start .. :try_end} :failed
:failed
move-exception v0
const-string v1, "BSS_FaceEnrollActivity"
const-string v2, "preview frame"
invoke-static {v1, v2, v0}, Landroid/util/Log;->w(Ljava/lang/String;Ljava/lang/String;Ljava/lang/Throwable;)I
return-void
.end method
'''.replace('VIEW', V)

CALLBACK = '''
.method public final onImageProcessed([BIIIILandroid/os/Bundle;)V
.locals 1
iget-object v0, p0, ME->this$0:ACT
iget-object v0, v0, ACT->mTextureView:Landroid/view/TextureView;
instance-of p1, v0, VIEW
if-eqz p1, :end
check-cast v0, VIEW
invoke-virtual {v0, p2, p3, p4, p6}, VIEW->frame(IIILandroid/os/Bundle;)V
:end
return-void
.end method

.method public static guide(I)I
.locals 1
packed-switch p0, :low
packed-switch p0, :high
const v0, 0x7f10007c
return v0
:up
const v0, 0x7f100089
return v0
:right
const v0, 0x7f10008a
return v0
:up_right
const v0, 0x7f10008b
return v0
:up_left
const v0, 0x7f10008c
return v0
:left
const v0, 0x7f10008d
return v0
:down
const v0, 0x7f10008e
return v0
:down_right
const v0, 0x7f10008f
return v0
:down_left
const v0, 0x7f100090
return v0
:low
.packed-switch 0x6
:down
:up
:left
:right
.end packed-switch
:high
.packed-switch 0x3ee
:down_right
:down
:down_left
:right
:frame_ok
:left
:up_right
:up
:up_left
.end packed-switch
.end method
'''.replace('ME', 'L' + P + 'FaceEnrollActivity$6;').replace('ACT', A).replace('VIEW', V)
# 1010 (0x3f2) is in the middle of the frame: no direction
CALLBACK = CALLBACK.replace('packed-switch p0, :high\nconst v0', 'packed-switch p0, :high\n:frame_ok\nconst v0')

def edit(s):
    s.append(P + 'FaceCameraPreview', FRAME)
    s.append(P + 'FaceEnrollActivity$6', CALLBACK)
    old = '''iget-object p2, p0, ME->this$0:ACT
invoke-virtual {p2, p6}, Landroid/app/Activity;->getString(I)Ljava/lang/String;'''.replace('ME', 'L' + P + 'FaceEnrollActivity$6;').replace('ACT', A)
    s.replace(P + 'FaceEnrollActivity$6', old, old.replace('\n', '\ninvoke-static {p1}, L' + P + 'FaceEnrollActivity$6;->guide(I)I\nmove-result p6\n'))
