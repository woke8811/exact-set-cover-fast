import os,sys
sys.setrecursionlimit(10000)
def solve_one(U,masks):
    full=(1<<U)-1
    masks=[m for m in set(masks) if m]
    if full==0:return 0
    union=0
    for m in masks:union|=m
    if union!=full:return -1
    # remove dominated masks (bit_count is the fast popcount on Python 3.10+)
    masks.sort(key=lambda m:-m.bit_count())
    keep=[]
    for m in masks:
        if any(m|k==k for k in keep):continue
        keep.append(m)
    masks=keep
    # greedy upper bound
    uncovered=full;ub=0
    while uncovered:
        best=max(masks,key=lambda m:(m&uncovered).bit_count())
        uncovered&=~best;ub+=1
    best=[ub]
    maxcov=max(m.bit_count() for m in masks)
    # element -> masks covering it
    by_elem=[[] for _ in range(U)]
    for i,m in enumerate(masks):
        mm=m
        while mm:
            b=mm&-mm;by_elem[b.bit_length()-1].append(i);mm-=b
    seen={}
    def dfs(uncovered,chosen):
        if chosen>=best[0]:return
        # memo: revisiting the same uncovered set no cheaper cannot improve
        if seen.get(uncovered,1<<30)<=chosen:return
        seen[uncovered]=chosen
        if uncovered==0:
            best[0]=chosen;return
        # lower bound by max coverage
        need=uncovered.bit_count()
        if chosen+(need+maxcov-1)//maxcov>=best[0]:return
        # branch on uncovered element with fewest covering masks
        mm=uncovered;elem=-1;opts=None
        while mm:
            b=mm&-mm;e=b.bit_length()-1;mm-=b
            o=[i for i in by_elem[e] if masks[i]&uncovered]
            if opts is None or len(o)<len(opts):
                elem,opts=e,o
                if len(o)<=1:break
        opts.sort(key=lambda i:(-(masks[i]&uncovered).bit_count(),i))
        for i in opts:
            dfs(uncovered&~masks[i],chosen+1)
    dfs(full,0)
    return best[0]
def main():
    data=None;out_path=None
    if os.path.isdir("/input"):
        files=sorted(os.listdir("/input"))
        if files:
            with open(os.path.join("/input",files[0]),"rb") as f:data=f.read()
            os.makedirs("/output",exist_ok=True)
            out_path=os.path.join("/output",os.path.splitext(files[0])[0]+".out")
    if data is None:data=sys.stdin.buffer.read()
    nums=list(map(int,data.split()))
    if not nums:return
    it=iter(nums);t=next(it);ans=[]
    for _ in range(t):
        try:U=next(it);M=next(it)
        except StopIteration:break
        masks=[]
        for _ in range(M):
            k=next(it);mask=0
            for _ in range(k):
                e=next(it)
                if 0<=e<U:mask|=1<<e
            masks.append(mask)
        ans.append(str(solve_one(U,masks)))
    out="\n".join(ans)+("\n" if ans else "")
    if out_path:
        with open(out_path,"w") as f:f.write(out)
    else:sys.stdout.write(out)
if __name__=="__main__":main()
