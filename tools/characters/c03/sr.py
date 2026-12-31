import onnxruntime as o,numpy as np,cv2
so=o.SessionOptions();so.intra_op_num_threads=2
s=o.InferenceSession('sr.onnx',so);i=s.get_inputs()[0];print(i.shape,i.type)
im=cv2.imread('src.png')
x=im[:,:,::-1].astype('f4').transpose(2,0,1)[None]/255
if '16' in i.type:x=x.astype('f2')
y=s.run(None,{i.name:x})[0][0].astype('f4').transpose(1,2,0)[:,:,::-1]
y=np.clip(y*255,0,255);b=cv2.resize(im,(1500,1500),interpolation=3).astype('f4')
out=.8*y+.2*b
# keep original low-frequency colour
out+=cv2.GaussianBlur(b,(0,0),12)-cv2.GaussianBlur(out,(0,0),12)
cv2.imwrite('hi.png',np.clip(out,0,255).astype('u1'))
