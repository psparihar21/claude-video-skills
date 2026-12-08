import numpy as np
from PIL import Image
G = {k: np.memmap(f'gray_{k}.raw', np.uint8, 'r').reshape(-1, 180, 320) for k in range(5)}
Z = np.load('scores.npz')
L = [(3, 4), (3, 15870), (3, 15868), (4, 10), (4, 12), (2, 10480), (2, 10470), (4, 13), (1, 3760), (3, 15872), (3, 15874), (4, 8)]
im = Image.new('L', (4 * 320, 3 * 180))
for i, (k, j) in enumerate(L):
    im.paste(Image.fromarray(np.asarray(G[k][j])), ((i % 4) * 320, (i // 4) * 180)); print(i, k, j / 2, 'pmenu', round(float(Z[f'pmenu_{k}'][j]), 2), 'plist', round(float(Z[f'pause_list_{k}'][j]), 2))
im.save('sheets/gcheck.png')
