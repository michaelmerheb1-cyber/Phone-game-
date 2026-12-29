"""repack.py name...   new moves only, no baking"""
import sys, importlib, make
for n in sys.argv[1:]: make.pack(n, importlib.import_module(n + "_moves").clips(__import__("pickle").load(open(f"{make.CACHE}/{n}_mesh.pkl", "rb"))["bones"])); print(n, "moves packed")
