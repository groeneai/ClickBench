import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
BG = '#191919'; TXT = '#efefef'; TXT2 = '#9c9c9c'; GRID = '#3a3a3a'
ACCENT = '#e76624'   # orange, dark-mode slot 2
BLUE = ['#0e3d7e', '#0f4a96', '#1757ac', '#1b64be', '#2370cd', '#257de0', '#338ced', '#519ced', '#6aabf1', '#84b9f3', '#9dc8f7', '#b6d5f8', '#cce3fd']
SEQ = LinearSegmentedColormap.from_list('seq', BLUE)
plt.rcParams.update({'figure.facecolor': BG, 'axes.facecolor': BG, 'savefig.facecolor': BG, 'text.color': TXT,
                     'axes.labelcolor': TXT2, 'xtick.color': TXT2, 'ytick.color': TXT2, 'axes.edgecolor': GRID,
                     'font.size': 11, 'font.family': 'DejaVu Sans'})
