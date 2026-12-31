import numpy as np,json
from scipy.spatial.transform import Rotation as R
p=np.load('p.npy');d=json.load(open('pose.json'));r=R.from_rotvec(p[:3]).inv();Fo=5200.
pos=np.array(d['off'])-r.apply(p[3:6])*d['s'];json.dump(dict(pos=pos.tolist(),q=r.as_quat().tolist(),fov=float(np.degrees(2*np.arctan(562.5/Fo)))),open('campose.json','w'))
