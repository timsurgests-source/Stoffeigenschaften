# Mischkarten des Gelaendes als kleine WebP-Bilder ablegen (Stufen von 8 bzw. 16 sparen Platz)
import cv2,numpy as np
for n,st in (('misch0',8),('misch1',8),('misch2',8),('gras',16)):
    a=cv2.imread(f'welt_roh/{n}.png');cv2.imwrite(f'fertig/gelaende/{n}.webp',((a.astype(int)+st//2)//st*st).clip(0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,101])
for n,q in (('fern_n',88),('fern_h',84),('fern_m',86),('fern_w',86)):cv2.imwrite(f'fertig/gelaende/{n}.webp',cv2.imread(f'welt_roh/{n}.png'),[cv2.IMWRITE_WEBP_QUALITY,q])
