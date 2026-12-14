"""Rebuild a packed Cholesky factor (<kind>.L.bin) from its model JSON. Usage: python rebuild_image_only_L.py models/image_only.json"""
import json, sys, numpy as np
from sklearn.gaussian_process.kernels import Matern, ConstantKernel as C, WhiteKernel
d = json.load(open(sys.argv[1])); X = np.array(d['X'], float); k = d['kernel']
K = (C(k['amplitude']) * Matern(length_scale=k['length_scale'], nu=k['nu']) + WhiteKernel(d['noise']))(X)
K[np.diag_indices_from(K)] += 1e-10  # sklearn GaussianProcessRegressor default alpha
L = np.linalg.cholesky(K)
L[np.tril_indices(len(L))].astype('<f8').tofile(sys.argv[1].replace('.json', '.L.bin'))
