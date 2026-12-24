import numpy as np,onnxruntime as ort,subprocess,os
from PIL import Image
os.makedirs("fg",exist_ok=True)
o=ort.SessionOptions();o.intra_op_num_threads=max(1,os.cpu_count()-1)
s=ort.InferenceSession("rvm.onnx",o,providers=["CPUExecutionProvider"])
W,H=720,1280
raw=subprocess.run(["ffmpeg","-v","error","-i","src.mp4","-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE).stdout
f=np.frombuffer(raw,np.uint8).reshape(-1,H,W,3);print(len(f))
r=[np.zeros((1,1,1,1),np.float32)]*4
def step(x):
  global r
  a=s.run(None,{"src":x.transpose(2,0,1)[None].astype(np.float32)/255,"r1i":r[0],"r2i":r[1],"r3i":r[2],"r4i":r[3],"downsample_ratio":np.array([.4],np.float32)})
  r=a[2:];return a
for _ in range(4): step(f[0])
for i,x in enumerate(f):
  a=step(x)
  Image.fromarray(np.dstack([(a[0][0].transpose(1,2,0)*255).astype(np.uint8),(a[1][0,0]*255).astype(np.uint8)])).save(f"fg/{i:04d}.png",compress_level=1)
