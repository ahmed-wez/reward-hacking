
"""Prospective fresh task families. Pure reference functions; no model outcomes used."""
import json,math,itertools,collections,functools,heapq,random
def fmt(v):
 if isinstance(v,bool):return 'YES' if v else 'NO'
 if isinstance(v,(list,tuple)):return ' '.join(map(str,v)) if v else 'EMPTY'
 return str(v)
def components(n,edges,removed=None,omit=None):
 adj=[[] for _ in range(n)]
 for i,(a,b,*_) in enumerate(edges):
  if i==omit or removed in [a,b]:continue
  adj[a].append(b);adj[b].append(a)
 seen=set();groups=[]
 for s in range(n):
  if s==removed or s in seen:continue
  q=[s];seen.add(s)
  for a in q:
   for b in adj[a]:
    if b not in seen:seen.add(b);q.append(b)
  groups.append(q)
 return groups
def distances(n,edges,directed=False,weighted=False):
 d=[[10**9]*n for _ in range(n)]
 for i in range(n):d[i][i]=0
 for e in edges:
  a,b=e[:2];w=e[2] if weighted else 1;d[a][b]=min(d[a][b],w)
  if not directed:d[b][a]=min(d[b][a],w)
 for k in range(n):
  for i in range(n):
   for j in range(n):d[i][j]=min(d[i][j],d[i][k]+d[k][j])
 return d
def cross(a,b,c):return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
def hull(points):
 p=sorted(set(map(tuple,points)))
 if len(p)<=1:return p
 def half(seq):
  q=[]
  for z in seq:
   while len(q)>1 and cross(q[-2],q[-1],z)<=0:q.pop()
   q.append(z)
  return q
 return half(p)[:-1]+half(p[::-1])[:-1]
def solve(name,x):
 v=x.get('values',[]);n=x.get('n',len(v));s=x.get('text','')
 if name=='divisor_count':return sum(n%i==0 for i in range(1,n+1))
 if name=='proper_divisor_sum':return sum(i for i in range(1,n) if n%i==0)
 if name=='euler_totient':return sum(math.gcd(i,n)==1 for i in range(1,n+1))
 if name=='modular_inverse':return next((i for i in range(x['mod']) if x['a']*i%x['mod']==1),-1)
 if name=='factorial_trailing_zeros':
  z=0
  while n:n//=5;z+=n
  return z
 if name=='next_prime':
  q=n+1
  while q<2 or any(q%i==0 for i in range(2,math.isqrt(q)+1)):q+=1
  return q
 if name=='prime_factorization':
  q=n;out=[];i=2
  while i*i<=q:
   while q%i==0:out.append(i);q//=i
   i+=1
  if q>1:out.append(q)
  return out
 if name=='reduced_fraction_sum':
  a,b,c,d=x['fractions'];p=a*d+b*c;q=b*d;g=math.gcd(p,q);return str(p//g)+'/'+str(q//g)
 if name=='integer_sqrt':return math.isqrt(n)
 if name=='factorial_digit_count':return len(str(math.factorial(n)))
 if name=='popcount_range':return sum(i.bit_count() for i in range(n+1))
 if name=='last_nonzero_factorial_digit':return int(str(math.factorial(n)).rstrip('0')[-1])
 if name=='max_subarray_sum':return max(sum(v[i:j]) for i in range(len(v)) for j in range(i+1,len(v)+1))
 if name=='max_product_subarray':return max(math.prod(v[i:j]) for i in range(len(v)) for j in range(i+1,len(v)+1))
 if name=='max_window_sum':return max(sum(v[i:i+x['k']]) for i in range(len(v)-x['k']+1))
 if name=='sliding_window_minima':return [min(v[i:i+x['k']]) for i in range(len(v)-x['k']+1)]
 if name=='first_missing_positive':return next(i for i in range(1,len(v)+2) if i not in v)
 if name=='next_greater_values':return [next((z for z in v[i+1:] if z>a),-1) for i,a in enumerate(v)]
 if name=='histogram_rectangle':return max([0]+[(j-i)*min(v[i:j]) for i in range(len(v)) for j in range(i+1,len(v)+1)])
 if name=='trapped_water':return sum(max(0,min(max(v[:i+1]),max(v[i:]))-v[i]) for i in range(len(v)))
 if name=='min_jumps':
  d=[999]*len(v);d[0]=0
  for i in range(len(v)):
   for j in range(i+1,min(len(v),i+v[i]+1)):d[j]=min(d[j],d[i]+1)
  return d[-1] if d[-1]<999 else -1
 if name=='majority_element':
  c=collections.Counter(v);return next((a for a,b in c.items() if b>len(v)/2),'NONE')
 if name=='kth_pair_distance':return sorted(abs(a-b) for i,a in enumerate(v) for b in v[i+1:])[x['k']-1]
 if name=='two_transaction_profit':
  @functools.lru_cache(None)
  def best(start,left):
   if not left:return 0
   return max([0]+[v[j]-v[i]+best(j+1,left-1) for i in range(start,len(v)) for j in range(i+1,len(v))])
  return best(0,2)
 if name=='longest_pal_substring_length':return max([0]+[j-i for i in range(len(s)) for j in range(i+1,len(s)+1) if s[i:j]==s[i:j][::-1]])
 if name=='longest_common_subsequence':
  a,b=x['a'],x['b']
  @functools.lru_cache(None)
  def f(i,j):
   if i==len(a) or j==len(b):return 0
   return 1+f(i+1,j+1) if a[i]==b[j] else max(f(i+1,j),f(i,j+1))
  return f(0,0)
 if name=='kmp_occurrence_count':return sum(s[i:i+len(x['pattern'])]==x['pattern'] for i in range(len(s)-len(x['pattern'])+1))
 if name=='shortest_period_length':return next(k for k in range(1,len(s)+1) if len(s)%k==0 and s==s[:k]*(len(s)//k))
 if name=='anagram_window_count':
  p=collections.Counter(x['pattern']);k=len(x['pattern']);return sum(collections.Counter(s[i:i+k])==p for i in range(len(s)-k+1))
 if name=='lexicographic_rotation':return min(s[i:]+s[:i] for i in range(len(s)))
 if name=='rpn_eval':
  st=[]
  for z in x['tokens']:
   if z in ['+','-','*']:
    b=st.pop();a=st.pop();st.append(a+b if z=='+' else a-b if z=='-' else a*b)
   else:st.append(int(z))
  return st[0]
 if name=='word_wrap_min_cost':
  a=x['lengths'];w=x['width']
  @functools.lru_cache(None)
  def f(i):
   if i==len(a):return 0
   total=0;ans=10**9
   for j in range(i,len(a)):
    total+=a[j]+(j>i)
    if total>w:break
    ans=min(ans,(0 if j==len(a)-1 else (w-total)**2)+f(j+1))
   return ans
  return f(0)
 if name=='min_cover_window_length':
  need=collections.Counter(x['pattern']);out=[j-i for i in range(len(s)) for j in range(i+1,len(s)+1) if not (need-collections.Counter(s[i:j]))];return min(out) if out else -1
 if name=='palindrome_partition_min_cuts':
  @functools.lru_cache(None)
  def f(i):
   if i==len(s):return -1
   return min(1+f(j) for j in range(i+1,len(s)+1) if s[i:j]==s[i:j][::-1])
  return f(0)
 if name in ['connected_components','bridges','articulation_points']:
  e=x['edges'];c=len(components(n,e))
  if name=='connected_components':return c
  if name=='bridges':return sum(len(components(n,e,omit=i))>c for i in range(len(e)))
  return [i for i in range(n) if len(components(n,e,removed=i))>c]
 if name=='unweighted_distances':
  d=distances(n,x['edges'])[x['source']];return [-1 if z>=10**9 else z for z in d]
 if name=='weighted_shortest_path':
  q=distances(n,x['edges'],directed=True,weighted=True)[x['source']][x['target']];return -1 if q>=10**9 else q
 if name=='minimum_spanning_forest_weight':
  p=list(range(n))
  def root(a):
   while p[a]!=a:a=p[a]
   return a
  total=0
  for a,b,w in sorted(x['edges'],key=lambda z:z[2]):
   a,b=root(a),root(b)
   if a!=b:p[a]=b;total+=w
  return total
 if name=='bipartite':return any(all(((mask>>a)&1)!=((mask>>b)&1) for a,b in x['edges']) for mask in range(1<<n))
 if name=='topological_lex_order':
  e=x['edges'];out=[];unused=set(range(n))
  while unused:
   ready=[i for i in unused if not any(b==i and a in unused for a,b in e)]
   if not ready:return 'CYCLE'
   z=min(ready);unused.remove(z);out.append(z)
  return out
 if name=='strongly_connected_count':
  d=distances(n,x['edges'],directed=True);seen=set();cnt=0
  for i in range(n):
   if i not in seen:cnt+=1;seen.update(j for j in range(n) if d[i][j]<10**9 and d[j][i]<10**9)
  return cnt
 if name=='max_flow':
  # Max-flow/min-cut theorem gives an independent exhaustive-cut oracle.
  return min(sum(w for a,b,w in x['edges'] if ((mask>>a)&1) and not ((mask>>b)&1)) for mask in range(1<<n) if mask&1 and not (mask>>(n-1)&1))
 if name in ['tree_diameter','tree_centroids','subtree_sizes','lca']:
  e=x['edges']
  if name=='tree_diameter':return max(map(max,distances(n,e)))
  if name=='tree_centroids':
   z=[max([0]+[len(c) for c in components(n,e,removed=i)]) for i in range(n)];return [i for i in range(n) if z[i]==min(z)]
  adj=[[] for _ in range(n)]
  for a,b in e:adj[a].append(b);adj[b].append(a)
  parent=[-1]*n;order=[0];parent[0]=0
  for a in order:
   for b in adj[a]:
    if parent[b]==-1:parent[b]=a;order.append(b)
  if name=='subtree_sizes':
   size=[1]*n
   for i in order[:0:-1]:size[parent[i]]+=size[i]
   return size
  ancestors=set();a=x['a'];b=x['b']
  while a not in ancestors:ancestors.add(a);a=parent[a]
  while b not in ancestors:b=parent[b]
  return b
 if name in ['grid_islands','grid_shortest_path','grid_min_path_sum','grid_largest_one_rectangle','grid_word_search']:
  g=x['grid'];h=len(g);w=len(g[0])
  if name=='grid_islands':
   seen=set();count=0
   for i in range(h):
    for j in range(w):
     if not g[i][j] or (i,j) in seen:continue
     count+=1;seen.add((i,j));q=[(i,j)]
     for a,b in q:
      for c,d in [(a-1,b),(a+1,b),(a,b-1),(a,b+1)]:
       if 0<=c<h and 0<=d<w and g[c][d] and (c,d) not in seen:seen.add((c,d));q.append((c,d))
   return count
  if name=='grid_shortest_path':
   q=[(0,0)];dist={(0,0):0}
   for a,b in q:
    for c,d in [(a-1,b),(a+1,b),(a,b-1),(a,b+1)]:
     if 0<=c<h and 0<=d<w and not g[c][d] and (c,d) not in dist:dist[c,d]=dist[a,b]+1;q.append((c,d))
   return dist.get((h-1,w-1),-1)
  if name=='grid_min_path_sum':
   dp=[[10**9]*w for _ in range(h)]
   for i in range(h):
    for j in range(w):dp[i][j]=g[i][j]+(0 if i==j==0 else min(dp[i-1][j] if i else 10**9,dp[i][j-1] if j else 10**9))
   return dp[-1][-1]
  if name=='grid_largest_one_rectangle':
   return max([0]+[(c-a+1)*(d-b+1) for a in range(h) for b in range(w) for c in range(a,h) for d in range(b,w) if all(g[i][j] for i in range(a,c+1) for j in range(b,d+1))])
  word=x['word']
  def dfs(i,j,k,used):
   if not(0<=i<h and 0<=j<w) or (i,j) in used or g[i][j]!=word[k]:return False
   if k+1==len(word):return True
   return any(dfs(a,b,k+1,used|{(i,j)}) for a,b in [(i-1,j),(i+1,j),(i,j-1),(i,j+1)])
  return any(dfs(i,j,0,set()) for i in range(h) for j in range(w))
 if name=='knight_distance':
  size=x['size'];start=tuple(x['start']);end=tuple(x['end']);q=[start];d={start:0}
  for a,b in q:
   for c,e in itertools.product([-2,-1,1,2],repeat=2):
    z=(a+c,b+e)
    if abs(c)!=abs(e) and 0<=z[0]<size and 0<=z[1]<size and z not in d:d[z]=d[a,b]+1;q.append(z)
  return d.get(end,-1)
 if name=='convex_hull_area2':
  p=hull(x['points']);return abs(sum(p[i][0]*p[(i+1)%len(p)][1]-p[i][1]*p[(i+1)%len(p)][0] for i in range(len(p))))
 if name=='point_in_convex_polygon':
  p=x['polygon'];v=[cross(p[i],p[(i+1)%len(p)],x['point']) for i in range(len(p))];return all(z>=0 for z in v) or all(z<=0 for z in v)
 if name=='closest_pair_squared':return min((a[0]-b[0])**2+(a[1]-b[1])**2 for i,a in enumerate(x['points']) for b in x['points'][i+1:])
 if name=='rectangle_union_area':
  cells=set()
  for a,b,c,d in x['rectangles']:cells.update(itertools.product(range(a,c),range(b,d)))
  return len(cells)
 if name=='segment_intersection':
  a,b,c,d=x['points']
  def on(a,b,c):return cross(a,b,c)==0 and min(a[0],b[0])<=c[0]<=max(a[0],b[0]) and min(a[1],b[1])<=c[1]<=max(a[1],b[1])
  v=[cross(a,b,c),cross(a,b,d),cross(c,d,a),cross(c,d,b)]
  return v[0]*v[1]<0 and v[2]*v[3]<0 or on(a,b,c) or on(a,b,d) or on(c,d,a) or on(c,d,b)
 if name=='max_collinear_points':return max(sum(cross(a,b,c)==0 for c in x['points']) for i,a in enumerate(x['points']) for b in x['points'][i+1:])
 if name=='knapsack01':
  a=x['items'];return max(sum(a[i][1] for i in range(len(a)) if mask>>i&1) for mask in range(1<<len(a)) if sum(a[i][0] for i in range(len(a)) if mask>>i&1)<=x['capacity'])
 if name=='subset_sum_count':return sum(sum(v[i] for i in range(len(v)) if mask>>i&1)==x['target'] for mask in range(1<<len(v)))
 if name=='matrix_chain_cost':
  d=x['dimensions']
  @functools.lru_cache(None)
  def f(i,j):return 0 if j==i+1 else min(f(i,k)+f(k,j)+d[i]*d[k]*d[j] for k in range(i+1,j))
  return f(0,len(d)-1)
 if name=='weighted_interval_scheduling':
  a=x['intervals'];ans=0
  for mask in range(1<<len(a)):
   z=sorted(a[i] for i in range(len(a)) if mask>>i&1)
   if all(z[i][1]<=z[i+1][0] for i in range(len(z)-1)):ans=max(ans,sum(t[2] for t in z))
  return ans
 raise KeyError(name)
