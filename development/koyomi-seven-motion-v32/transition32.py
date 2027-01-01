"""Compare the final pre-release tick at each version's own release time."""
import csv
def table(path):
    with open(path) as f:
        return {int(row['case']):row for row in csv.DictReader(f)}
versions = (30,31,32)
data = [table(f'end{v}.csv') for v in versions]
assert len(data[0])==42 and data[0].keys()==data[1].keys()==data[2].keys()
with open('transition32.csv','w') as f:
    out=csv.writer(f,lineterminator='\n')
    out.writerow(['case','v30_tick155','v31_tick153','v32_tick153','vs30','vs31'])
    for i in data[0]:
        a,b,c=[float(d[i]['prior_tick_diff']) for d in data]
        assert int(data[2][i]['tick'])==int(data[1][i]['tick'])==int(data[0][i]['tick'])-2
        assert float(data[2][i]['max_pose_diff'])==float(data[2][i]['depth_offset'])==0
        assert c<=b+1e-8
        out.writerow([i,a,b,c,c-a,c-b])
for v,d in zip(versions,data):
    print(v,max((float(row['prior_tick_diff']),i) for i,row in d.items()))
for j in [0,1]:
    delta=[float(data[2][i]['prior_tick_diff'])-float(data[j][i]['prior_tick_diff']) for i in data[2]]
    print('vs',versions[j], 'above',sum(x>1e-8 for x in delta),'below',sum(x< -1e-8 for x in delta))
assert max(float(r['prior_tick_diff']) for r in data[2].values())<=max(float(r['prior_tick_diff']) for r in data[0].values())
