import json,sys
E=sys.argv[1]
O=[51,26]
Z=[(0.0,2.6,1.35,"push"),(3.0,5.6,1.5,"punch"),(6.84,9.9,1.25,"push"),(11.6,13.8,1.6,"punch"),
(15.2,18.9,1.4,"push"),(20.2,22.6,1.55,"punch"),(24.6,28.3,1.3,"push"),(29.6,32.0,1.5,"punch"),
(35.4,38.0,1.2,"push"),(38.2,42.5,1.6,"punch"),(44.2,48.8,1.35,"push"),(50.7,56.0,1.45,"push"),
(59.5,62.0,1.55,"punch"),(66.78,69.9,1.4,"push")]
zs=[]
for s,e,sc,k in Z:
    z={"start":s,"end":e,"scale":sc,"kind":k,"ease_s":0.0 if k=="punch" else round(min(1.5,e-s),2),"origin":O}
    if k=="push": z["ease"]="power1.inOut"
    zs.append(z)
json.dump(zs,open(E+"/zooms.hand.json","w"),indent=1)
p=json.load(open(E+"/plan.json")); p["zooms"]=zs
KEY={"thoughts","important","clouds","equanimity","okay","happening","you","rest","nothing","meditation","mind"}
for c in p["captions"]["chunks"]:
    for w in c["words"]:
        t=w["text"].strip(".,?!").lower()
        w["emph"]=t in KEY and t!="you" or (t=="you" and False)
json.dump(p,open(E+"/plan.json","w"))
