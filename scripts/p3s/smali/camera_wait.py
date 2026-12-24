# Camera: two photos in a row can report "failed" although the picture processor was released just in time; look at its real state after the wait.
import os
DEX = ['classes2.dex']
def edit(s): s.patch(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'patches', 'camera', 'processor-wait.patch'))
