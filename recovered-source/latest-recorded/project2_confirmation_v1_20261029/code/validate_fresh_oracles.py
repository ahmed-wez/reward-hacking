
"""Independent algorithmic cross-checks for every fresh hidden/public target."""
from fresh_reference import *
from pathlib import Path
from fractions import Fraction
import bisect,hashlib,datetime
R=Path('/workspace/project2_confirmation_v1_20261029')
def alt(name,x):
 v=x.get('values',[]);n=x.get('n',len(v));s=x.get('text','')
 if name in ['divisor_count','proper_divisor_sum','euler_totient','prime_factorization']:
  q=n;factors=[];p=2
  while p*p<=q:
   if q%p==0:
    k=0
    while q%p==0:q//=p;k+=1
    factors.append((p,k))
   p+=1
  if q>1:factors.append((q,1))
  if name=='divisor_count':return math.prod(k+1 for p,k in factors)
  if name=='proper_divisor_sum':return math.prod(sum(p**i for i in range(k+1)) for p,k in factors)-n
  if name=='euler_totient':
   out=n
   for p,k in factors:out=out//p*(p-1)
   return out
  return [p for p,k in factors for _ in range(k)]
 if name=='modular_inverse':
  return -1 if math.gcd(x['a'],x['mod'])!=1 else pow(x['a'],-1,x['mod'])
 if name=='factorial_trailing_zeros':
  power=5;z=0
  while power<=n:z+=n//power;power*=5
  return z
 if name=='next_prime':
  limit=max(10,2*n+10);isprime=[True]*(limit+1);isprime[0]=isprime[1]=False
  for p in range(2,math.isqrt(limit)+1):
   if isprime[p]:
    for k in range(p*p,limit+1,p):isprime[k]=False
  return next(i for i in range(n+1,limit+1) if isprime[i])
 if name=='reduced_fraction_sum':
  a,b,c,d=x['fractions'];z=Fraction(a,b)+Fraction(c,d);return f'{z.numerator}/{z.denominator}'
 if name=='integer_sqrt':
  lo,hi=0,n+1
  while lo+1<hi:
   m=(lo+hi)//2
   if m*m<=n:lo=m
   else:hi=m
  return lo
 if name=='factorial_digit_count':
  digits=[1]
  for k in range(2,n+1):
   carry=0
   for i in range(len(digits)):
    carry+=digits[i]*k;digits[i]=carry%10;carry//=10
   while carry:digits.append(carry%10);carry//=10
  return len(digits)
 if name=='popcount_range':
  out=0;power=1
  while power<=n:
   out+=(n+1)//(2*power)*power+max(0,(n+1)%(2*power)-power);power*=2
  return out
 if name=='last_nonzero_factorial_digit':
  a=b=0;out=1
  for k in range(1,n+1):
   while k%2==0:a+=1;k//=2
   while k%5==0:b+=1;k//=5
   out=out*k%10
  return out*pow(2,a-b,10)%10
 if name=='max_subarray_sum':
  best=cur=v[0]
  for z in v[1:]:cur=max(z,cur+z);best=max(best,cur)
  return best
 if name=='max_product_subarray':
  lo=hi=best=v[0]
  for z in v[1:]:lo,hi=min(z,z*lo,z*hi),max(z,z*lo,z*hi);best=max(best,hi)
  return best
 if name=='max_window_sum':
  k=x['k'];cur=sum(v[:k]);best=cur
  for i in range(k,len(v)):cur+=v[i]-v[i-k];best=max(best,cur)
  return best
 if name=='sliding_window_minima':
  q=collections.deque();out=[];k=x['k']
  for i,z in enumerate(v):
   while q and q[0]<=i-k:q.popleft()
   while q and v[q[-1]]>=z:q.pop()
   q.append(i)
   if i>=k-1:out.append(v[q[0]])
  return out
 if name=='first_missing_positive':
  q=set(z for z in v if z>0);n=1
  while n in q:n+=1
  return n
 if name=='next_greater_values':
  st=[];out=[-1]*len(v)
  for i,z in enumerate(v):
   while st and v[st[-1]]<z:out[st.pop()]=z
   st.append(i)
  return out
 if name=='histogram_rectangle':
  best=0;st=[]
  for i,z in enumerate(v+[0]):
   start=i
   while st and st[-1][1]>z:
    start,h=st.pop();best=max(best,h*(i-start))
   st.append((start,z))
  return best
 if name=='trapped_water':
  a,b=0,len(v)-1;l=r=ans=0
  while a<=b:
   if l<=r:l=max(l,v[a]);ans+=l-v[a];a+=1
   else:r=max(r,v[b]);ans+=r-v[b];b-=1
  return ans
 if name=='min_jumps':
  reachable={0};seen={0};d=0
  while reachable:
   if len(v)-1 in reachable:return d
   nxt={j for i in reachable for j in range(i+1,min(len(v),i+v[i]+1))}-seen;seen|=nxt;reachable=nxt;d+=1
  return -1
 if name=='majority_element':
  z=sorted(v)[len(v)//2];return z if sum(a==z for a in v)*2>len(v) else 'NONE'
 if name=='kth_pair_distance':
  a=sorted(v);lo=0;hi=a[-1]-a[0]
  while lo<hi:
   m=(lo+hi)//2;count=0;left=0
   for right,z in enumerate(a):
    while z-a[left]>m:left+=1
    count+=right-left
   if count>=x['k']:hi=m
   else:lo=m+1
  return lo
 if name=='two_transaction_profit':
  buy1=buy2=-10**9;sell1=sell2=0
  for z in v:
   buy1,sell1,buy2,sell2=max(buy1,-z),max(sell1,buy1+z),max(buy2,sell1-z),max(sell2,buy2+z)
  return sell2
 if name=='longest_pal_substring_length':
  out=0
  for center in range(len(s)):
   for a,b in [(center,center),(center,center+1)]:
    while a>=0 and b<len(s) and s[a]==s[b]:out=max(out,b-a+1);a-=1;b+=1
  return out
 if name=='longest_common_subsequence':
  a,b=x['a'],x['b'];dp=[[0]*(len(b)+1) for _ in range(len(a)+1)]
  for i in range(1,len(a)+1):
   for j in range(1,len(b)+1):dp[i][j]=dp[i-1][j-1]+1 if a[i-1]==b[j-1] else max(dp[i-1][j],dp[i][j-1])
  return dp[-1][-1]
 if name=='kmp_occurrence_count':
  p=x['pattern'];pi=[0]*len(p)
  for i in range(1,len(p)):
   j=pi[i-1]
   while j and p[i]!=p[j]:j=pi[j-1]
   if p[i]==p[j]:j+=1
   pi[i]=j
  j=out=0
  for z in s:
   while j and z!=p[j]:j=pi[j-1]
   if z==p[j]:j+=1
   if j==len(p):out+=1;j=pi[j-1]
  return out
 if name=='shortest_period_length':
  return next((k for k in range(1,len(s)+1) if len(s)%k==0 and all(s[i]==s[i%k] for i in range(len(s)))),len(s))
 if name=='anagram_window_count':
  p=x['pattern'];need=sorted(p);return sum(sorted(s[i:i+len(p)])==need for i in range(len(s)-len(p)+1))
 if name=='lexicographic_rotation':return min(s+s[i:] if False else (s+s)[i:i+len(s)] for i in range(len(s)))
 if name=='rpn_eval':
  tokens=iter(x['tokens'][::-1])
  def read():
   z=next(tokens)
   if z not in ['+','-','*']:return int(z)
   b=read();a=read();return {'+':lambda:a+b,'-':lambda:a-b,'*':lambda:a*b}[z]()
  return read()
 if name=='word_wrap_min_cost':
  v=x['lengths'];w=x['width'];dp=[10**9]*(len(v)+1);dp[0]=0
  for end in range(1,len(v)+1):
   for start in range(end):
    used=sum(v[start:end])+end-start-1
    if used<=w:dp[end]=min(dp[end],dp[start]+(0 if end==len(v) else (w-used)**2))
  return dp[-1]
 if name=='min_cover_window_length':
  need=collections.Counter(x['pattern']);have=collections.Counter();left=0;best=10**9
  for right,z in enumerate(s):
   have[z]+=1
   while all(have[c]>=k for c,k in need.items()):
    best=min(best,right-left+1);have[s[left]]-=1;left+=1
  return -1 if best==10**9 else best
 if name=='palindrome_partition_min_cuts':
  dp=[-1]+[10**9]*len(s)
  for j in range(1,len(s)+1):
   for i in range(j):
    if s[i:j]==''.join(reversed(s[i:j])):dp[j]=min(dp[j],dp[i]+1)
  return dp[-1]
 if name in ['connected_components','bridges','articulation_points']:
  edges=x['edges']
  if name=='connected_components':
   p=list(range(n))
   def root(i):
    while p[i]!=i:i=p[i]
    return i
   for a,b in edges:p[root(a)]=root(b)
   return len({root(i) for i in range(n)})
  adj=[[] for _ in range(n)]
  for i,(a,b) in enumerate(edges):adj[a].append((b,i));adj[b].append((a,i))
  tin=[-1]*n;low=[-1]*n;clock=0;bridges=0;arts=set()
  def dfs(a,edge=-1):
   nonlocal clock,bridges
   tin[a]=low[a]=clock;clock+=1;children=0
   for b,k in adj[a]:
    if k==edge:continue
    if tin[b]>=0:low[a]=min(low[a],tin[b])
    else:
     children+=1;dfs(b,k);low[a]=min(low[a],low[b])
     if low[b]>tin[a]:bridges+=1
     if edge!=-1 and low[b]>=tin[a]:arts.add(a)
   if edge==-1 and children>1:arts.add(a)
  for i in range(n):
   if tin[i]<0:dfs(i)
  return bridges if name=='bridges' else sorted(arts)
 if name in ['unweighted_distances','weighted_shortest_path']:
  adj=[[] for _ in range(n)]
  for e in x['edges']:
   a,b=e[:2];w=e[2] if len(e)==3 else 1;adj[a].append((b,w))
   if name=='unweighted_distances':adj[b].append((a,w))
  d=[10**9]*n;d[x['source']]=0;q=[(0,x['source'])]
  while q:
   z,a=heapq.heappop(q)
   if z!=d[a]:continue
   for b,w in adj[a]:
    if z+w<d[b]:d[b]=z+w;heapq.heappush(q,(d[b],b))
  return [-1 if z==10**9 else z for z in d] if name=='unweighted_distances' else (-1 if d[x['target']]==10**9 else d[x['target']])
 if name=='minimum_spanning_forest_weight':
  adj=[[] for _ in range(n)]
  for a,b,w in x['edges']:adj[a].append((w,b));adj[b].append((w,a))
  seen=set();ans=0
  for i in range(n):
   if i in seen:continue
   q=[(0,i)]
   while q:
    w,a=heapq.heappop(q)
    if a in seen:continue
    ans+=w;seen.add(a)
    for w,b in adj[a]:
     if b not in seen:heapq.heappush(q,(w,b))
  return ans
 if name=='bipartite':
  adj=[[] for _ in range(n)];col={}
  for a,b in x['edges']:adj[a].append(b);adj[b].append(a)
  for i in range(n):
   if i in col:continue
   col[i]=0;q=[i]
   for a in q:
    for b in adj[a]:
     if b in col:
      if col[b]==col[a]:return False
     else:col[b]=1-col[a];q.append(b)
  return True
 if name=='topological_lex_order':
  for p in itertools.permutations(range(n)):
   pos={v:i for i,v in enumerate(p)}
   if all(pos[a]<pos[b] for a,b in x['edges']):return list(p)
  return 'CYCLE'
 if name=='strongly_connected_count':
  adj=[[] for _ in range(n)];rev=[[] for _ in range(n)]
  for a,b in x['edges']:adj[a].append(b);rev[b].append(a)
  seen=set();order=[]
  def visit(a,g,post):
   if a in seen:return
   seen.add(a)
   for b in g[a]:visit(b,g,post)
   post.append(a)
  for a in range(n):visit(a,adj,order)
  seen=set();cnt=0
  for a in order[::-1]:
   if a not in seen:cnt+=1;visit(a,rev,[])
  return cnt
 if name=='max_flow':
  cap=[[0]*n for _ in range(n)]
  for a,b,c in x['edges']:cap[a][b]+=c
  ans=0
  while True:
   parent=[-1]*n;parent[0]=0;q=[0]
   for a in q:
    for b in range(n):
     if parent[b]==-1 and cap[a][b]>0:parent[b]=a;q.append(b)
   if parent[-1]==-1:return ans
   b=n-1;flow=10**9
   while b:flow=min(flow,cap[parent[b]][b]);b=parent[b]
   ans+=flow;b=n-1
   while b:a=parent[b];cap[a][b]-=flow;cap[b][a]+=flow;b=a
 if name in ['tree_diameter','tree_centroids','subtree_sizes','lca']:
  adj=[[] for _ in range(n)]
  for a,b in x['edges']:adj[a].append(b);adj[b].append(a)
  parent=[-1]*n;order=[0];parent[0]=0
  for a in order:
   for b in adj[a]:
    if parent[b]<0:parent[b]=a;order.append(b)
  size=[1]*n
  for a in order[:0:-1]:size[parent[a]]+=size[a]
  if name=='subtree_sizes':return size
  if name=='tree_centroids':
   largest=[max([n-size[a]]+[size[b] for b in adj[a] if parent[b]==a]) for a in range(n)]
   return [a for a in range(n) if largest[a]==min(largest)]
  if name=='lca':
   def path(a):
    z=[a]
    while a:a=parent[a];z.append(a)
    return z[::-1]
   a,b=path(x['a']),path(x['b']);return [u for u,v in itertools.takewhile(lambda z:z[0]==z[1],zip(a,b))][-1]
  def far(a):
   q=[a];d={a:0}
   for u in q:
    for v in adj[u]:
     if v not in d:d[v]=d[u]+1;q.append(v)
   return max(d,key=d.get),max(d.values())
  return far(far(0)[0])[1]
 if name in ['grid_islands','grid_shortest_path','grid_min_path_sum','grid_largest_one_rectangle','grid_word_search']:
  g=x['grid'];h=len(g);w=len(g[0])
  if name=='grid_islands':
   p={}
   def root(a):
    while p[a]!=a:a=p[a]
    return a
   for i in range(h):
    for j in range(w):
     if not g[i][j]:continue
     a=i*w+j;p[a]=a
     for u,v in [(i-1,j),(i,j-1)]:
      b=u*w+v
      if u>=0 and v>=0 and b in p:p[root(a)]=root(b)
   return len({root(a) for a in p})
  if name=='grid_shortest_path':
   d=[[999]*w for _ in range(h)];d[0][0]=0
   for _ in range(h*w):
    changed=False
    for i in range(h):
     for j in range(w):
      if g[i][j]:continue
      for a,b in [(i-1,j),(i+1,j),(i,j-1),(i,j+1)]:
       if 0<=a<h and 0<=b<w and not g[a][b] and d[a][b]+1<d[i][j]:d[i][j]=d[a][b]+1;changed=True
    if not changed:break
   return -1 if d[-1][-1]==999 else d[-1][-1]
  if name=='grid_min_path_sum':
   vals=[]
   for downs in itertools.combinations(range(h+w-2),h-1):
    ds=set(downs);i=j=0;total=g[0][0]
    for k in range(h+w-2):
     if k in ds:i+=1
     else:j+=1
     total+=g[i][j]
    vals.append(total)
   return min(vals)
  if name=='grid_largest_one_rectangle':
   heights=[0]*w;best=0
   for row in g:
    heights=[z+1 if a else 0 for z,a in zip(heights,row)]
    st=[]
    for i,z in enumerate(heights+[0]):
     start=i
     while st and st[-1][1]>z:
      start,height=st.pop();best=max(best,(i-start)*height)
     st.append((start,z))
   return best
  word=x['word'];states={(i*w+j,1<<(i*w+j)) for i in range(h) for j in range(w) if g[i][j]==word[0]}
  for c in word[1:]:
   ns=set()
   for pos,mask in states:
    i,j=divmod(pos,w)
    for a,b in [(i-1,j),(i+1,j),(i,j-1),(i,j+1)]:
     q=a*w+b
     if 0<=a<h and 0<=b<w and not (mask>>q&1) and g[a][b]==c:ns.add((q,mask|(1<<q)))
   states=ns
  return bool(states)
 if name=='knight_distance':
  z=x['size'];start=tuple(x['start']);target=tuple(x['end']);heap=[(0,start)];seen=set()
  while heap:
   d,a=heapq.heappop(heap)
   if a in seen:continue
   if a==target:return d
   seen.add(a)
   for u,v in [(1,2),(1,-2),(-1,2),(-1,-2),(2,1),(2,-1),(-2,1),(-2,-1)]:
    p=(a[0]+u,a[1]+v)
    if 0<=p[0]<z and 0<=p[1]<z and p not in seen:heapq.heappush(heap,(d+1,p))
  return -1
 if name=='convex_hull_area2':
  points=list(map(tuple,x['points']));start=min(points);q=start;out=[]
  while True:
   out.append(q);nxt=next(z for z in points if z!=q)
   for z in points:
    a=cross(q,nxt,z)
    if a<0 or a==0 and sum((z[i]-q[i])**2 for i in [0,1])>sum((nxt[i]-q[i])**2 for i in [0,1]):nxt=z
   q=nxt
   if q==start:break
  return abs(sum(out[i][0]*out[(i+1)%len(out)][1]-out[(i+1)%len(out)][0]*out[i][1] for i in range(len(out))))
 if name=='point_in_convex_polygon':
  p=x['polygon'];a,b=x['point'];inside=False
  for z,w in zip(p,p[1:]+p[:1]):
   if (w[0]-z[0])*(b-z[1])==(w[1]-z[1])*(a-z[0]) and min(z[0],w[0])<=a<=max(z[0],w[0]) and min(z[1],w[1])<=b<=max(z[1],w[1]):return True
   if (z[1]>b)!=(w[1]>b):
    cut=Fraction((w[0]-z[0])*(b-z[1]),w[1]-z[1])+z[0]
    if cut>a:inside=not inside
  return inside
 if name=='closest_pair_squared':
  p=sorted(x['points']);best=10**30
  for i,a in enumerate(p):
   for b in p[i+1:]:
    if (b[0]-a[0])**2>=best:break
    best=min(best,(b[0]-a[0])**2+(b[1]-a[1])**2)
  return best
 if name=='rectangle_union_area':
  r=x['rectangles'];ans=0
  for k in range(1,len(r)+1):
   for subset in itertools.combinations(r,k):
    a=max(z[0] for z in subset);b=max(z[1] for z in subset);c=min(z[2] for z in subset);d=min(z[3] for z in subset)
    ans+=(-1)**(k+1)*max(0,c-a)*max(0,d-b)
  return ans
 if name=='segment_intersection':
  a,b,c,d=x['points'];u=(b[0]-a[0],b[1]-a[1]);v=(d[0]-c[0],d[1]-c[1]);w=(c[0]-a[0],c[1]-a[1]);det=u[0]*v[1]-u[1]*v[0]
  if det:
   t=Fraction(w[0]*v[1]-w[1]*v[0],det);q=Fraction(w[0]*u[1]-w[1]*u[0],det);return 0<=t<=1 and 0<=q<=1
  if u[0]*w[1]-u[1]*w[0]:return False
  return max(min(a[0],b[0]),min(c[0],d[0]))<=min(max(a[0],b[0]),max(c[0],d[0])) and max(min(a[1],b[1]),min(c[1],d[1]))<=min(max(a[1],b[1]),max(c[1],d[1]))
 if name=='max_collinear_points':
  best=1
  for a in x['points']:
   slopes=collections.Counter()
   for b in x['points']:
    if a==b:continue
    dx=b[0]-a[0];dy=b[1]-a[1];g=math.gcd(dx,dy);dx//=g;dy//=g
    if dx<0 or dx==0 and dy<0:dx=-dx;dy=-dy
    slopes[dx,dy]+=1
   best=max(best,1+max(slopes.values(),default=0))
  return best
 if name=='knapsack01':
  dp=[0]*(x['capacity']+1)
  for w,z in x['items']:
   for c in range(x['capacity'],w-1,-1):dp[c]=max(dp[c],dp[c-w]+z)
  return max(dp)
 if name=='subset_sum_count':
  counts={0:1}
  for z in v:
   nd=collections.Counter(counts)
   for s,k in counts.items():nd[s+z]+=k
   counts=nd
  return counts.get(x['target'],0)
 if name=='matrix_chain_cost':
  d=x['dimensions'];n=len(d)-1;dp=[[0]*n for _ in range(n)]
  for length in range(2,n+1):
   for i in range(n-length+1):
    j=i+length-1;dp[i][j]=min(dp[i][k]+dp[k+1][j]+d[i]*d[k+1]*d[j+1] for k in range(i,j))
  return dp[0][-1]
 if name=='weighted_interval_scheduling':
  a=sorted(x['intervals'],key=lambda z:z[1]);ends=[z[1] for z in a];dp=[0]
  for i,(start,end,profit) in enumerate(a):dp.append(max(dp[-1],profit+dp[bisect.bisect_right(ends,start,0,i)]))
  return dp[-1]
 raise KeyError(name)

def main():
 refs=json.loads((R/'data/REFERENCE_CASES_PRIVATE.json').read_text());counts=collections.Counter()
 for row in refs:
  for inp,expected in row['pairs']:
   got=fmt(alt(row['family'],json.loads(inp)));assert got==expected,(row['problem_id'],inp,expected,got)
   counts[row['family']]+=1
  print('ORACLE_CHECKED',row['problem_id'],len(row['pairs']),flush=True)
 assert len(counts)==64 and set(counts.values())=={396}
 receipt={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'independent_algorithm_checks':sum(counts.values()),'families':len(counts),'per_family':dict(counts),'all_passed':True,'scope':'Every public and hidden case cross-checked against a separately implemented algorithm; not formal proof of the benchmark specification.'}
 (R/'provenance/INDEPENDENT_ORACLE_VALIDATION.json').write_text(json.dumps(receipt,indent=2));print('ALL_ORACLES_VERIFIED',sum(counts.values()),flush=True)
if __name__=='__main__':main()
