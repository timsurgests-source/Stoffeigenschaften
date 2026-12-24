# Mischkarten des Gelaendes als kleine WebP-Bilder ablegen (Stufen von 8 bzw. 16 sparen Platz)
import cv2,numpy as np
for n in ('misch0','misch1','misch2','gras'):
    a=cv2.imread(f'welt_roh/{n}.png');st=8 if n!='gras' else 16
    cv2.imwrite(f'fertig/gelaende/{n}.webp',((a.astype(int)+st//2)//st*st).clip(0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,101])
