import sys
from m import *
k=sys.argv[1]
if k=='h1':render('q_h1.mp4',hook1,'bH1',0,H1N)
if k=='h2':render('q_h2.mp4',hook2,'bH2',0,H2N)
if k[0]=='b':a,b=map(int,sys.argv[2:4]);render(f'q_b{a}.mp4',body,'bB',a,b)
