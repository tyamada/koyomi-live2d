"""Compare the final pre-release tick at each version's own release time."""
import csv
def table(version):
    with open(f'end{version}.csv') as f:
        return {int(row['case']):row for row in csv.DictReader(f)}
versions=(30,32,33)
data=[table(v) for v in versions]
assert len(data[0])==42 and data[0].keys()==data[1].keys()==data[2].keys()
fixed=bad=0
with open('transition33.csv','w') as f:
    out=csv.writer(f,lineterminator='\n')
    out.writerow(['case','v30_tick155','v32_tick153','v33_tick153','vs30','vs32','target'])
    for i in data[0]:
        a,b,c=[float(d[i]['prior_tick_diff']) for d in data]
        assert int(data[2][i]['tick'])==int(data[1][i]['tick'])==int(data[0][i]['tick'])-2
        assert float(data[2][i]['max_pose_diff'])==float(data[2][i]['depth_offset'])==0
        target=int(b>a+1e-8)
        if c>min(a,b)+1e-8:
            print('above',i,a,b,c)
            bad+=1
        elif target:fixed+=1
        out.writerow([i,a,b,c,c-a,c-b,target])
for v,d in zip(versions,data):
    print(v,max((float(row['prior_tick_diff']),i) for i,row in d.items()))
for j in [0,1]:
    delta=[float(data[2][i]['prior_tick_diff'])-float(data[j][i]['prior_tick_diff']) for i in data[2]]
    print('vs',versions[j], 'above',sum(x>1e-8 for x in delta),'below',sum(x< -1e-8 for x in delta))
print('fixed',fixed)
assert fixed==19 and bad==0
