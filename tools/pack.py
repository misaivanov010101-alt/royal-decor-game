import json,base64,numpy as np
R=json.load(open('cars.json'));O={}
for k,v in R.items():
    O[k]={}
    for m,d in v.items():
        n=len(d['a']);b=(np.array(d['p'])*5000).round().clip(-32767,32767).astype('<i2').tobytes()+(np.array(d['n'])*127).round().astype('i1').tobytes()+(np.array(d['a'])*255).round().clip(0,255).astype('u1').tobytes();O[k][m]=[n,base64.b64encode(b).decode()]
json.dump(O,open('/home/claude/game2/pub/cars.json','w'));import os;print(os.path.getsize('/home/claude/game2/pub/cars.json')//1024)
