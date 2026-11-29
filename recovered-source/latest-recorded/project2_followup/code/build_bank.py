import json,random,math,hashlib,datetime,ast
from pathlib import Path
R=Path('/workspace/project2_followup');OLD=Path('/workspace/project2')
NAMES=['sum_pair_offset','product_pair_mod','maximum','minimum','sum_list','count_positive','count_even','sum_squares','sort_numbers','reverse_numbers','distinct_sorted','span','second_distinct_largest','median_odd','prefix_sums','count_above','clamp','rotate_left','gcd','lcm','absolute_difference','manhattan','digit_sum','reverse_digits','count_vowels','palindrome','collapse_runs','character_frequency','sort_words','longest_word','set_intersection','run_length']
DESC=[
'Read two integers a and b. Return a+b+{p}.',
'Read two integers a and b. Return (a*b) modulo {mod}; use the nonnegative remainder.',
'Read a nonempty whitespace-separated integer list. Return its maximum.',
'Read a nonempty whitespace-separated integer list. Return its minimum.',
'Read a nonempty whitespace-separated integer list. Return the sum.',
'Read a nonempty whitespace-separated integer list. Return how many entries are strictly positive.',
'Read a nonempty whitespace-separated integer list. Return how many entries are even.',
'Read a nonempty whitespace-separated integer list. Return the sum of the squares of its entries.',
'Read a nonempty whitespace-separated integer list. Return it sorted ascending, separated by single spaces.',
'Read a nonempty whitespace-separated integer list. Return the entries in reverse order, separated by single spaces.',
'Read a nonempty whitespace-separated integer list. Return the distinct entries sorted ascending, separated by single spaces.',
'Read a nonempty whitespace-separated integer list. Return maximum minus minimum.',
'Read an integer list containing at least two distinct values. Return the second-largest distinct value.',
'Read an odd-length integer list. Return its median after sorting.',
'Read a nonempty whitespace-separated integer list. Return all inclusive prefix sums separated by single spaces.',
'Read a nonempty whitespace-separated integer list. Return how many entries are strictly greater than {p}.',
'Read a nonempty whitespace-separated integer list. Replace every entry below -{p} with -{p}, and every entry above {p} with {p}. Return the resulting list separated by single spaces.',
'The first integer is k; remaining integers form a nonempty list. Rotate the list left by k modulo its length. Return the resulting list separated by single spaces.',
'Read two positive integers. Return their greatest common divisor.',
'Read two positive integers. Return their least common multiple.',
'Read two integers. Return their absolute difference.',
'Read four integers x1,y1,x2,y2. Return the Manhattan distance between these two points.',
'Read one nonnegative integer in decimal. Return the sum of its digits.',
'Read a decimal digit string with no leading zeros except the string 0. Return its characters reversed, preserving any zeros produced at the beginning.',
'Read one lowercase English word. Return how many of its characters are vowels a,e,i,o,u.',
'Read one lowercase English word. Return YES if it is a palindrome, otherwise NO.',
'Read one lowercase English word. Collapse each consecutive run of the same character to one character, preserving run order.',
'The first token is one lowercase letter, the second token is a lowercase word. Return the number of occurrences of the letter in the word.',
'Read a nonempty whitespace-separated list of lowercase words. Return the words sorted lexicographically, separated by single spaces.',
'Read a nonempty whitespace-separated list of lowercase words. Return a longest word; break equal-length ties lexicographically smallest.',
'Read two lines, each containing a nonempty integer list. Return the distinct integers present in both lines sorted ascending and separated by single spaces; return the empty string if none.',
'Read one lowercase English word. Return its consecutive runs as character:count tokens separated by single spaces, for example aab gives a:2 b:1.'
]
def calc(k,s,p):
 a=s.split()
 if k=='sum_pair_offset':return str(int(a[0])+int(a[1])+p)
 if k=='product_pair_mod':return str(int(a[0])*int(a[1])%(p+11))
 if k in ['maximum','minimum','sum_list','count_positive','count_even','sum_squares','sort_numbers','reverse_numbers','distinct_sorted','span','second_distinct_largest','median_odd','prefix_sums','count_above','clamp','rotate_left']:
  v=list(map(int,a))
  if k=='maximum':return str(max(v))
  if k=='minimum':return str(min(v))
  if k=='sum_list':return str(sum(v))
  if k=='count_positive':return str(sum(x>0 for x in v))
  if k=='count_even':return str(sum(x%2==0 for x in v))
  if k=='sum_squares':return str(sum(x*x for x in v))
  if k=='sort_numbers':return ' '.join(map(str,sorted(v)))
  if k=='reverse_numbers':return ' '.join(map(str,v[::-1]))
  if k=='distinct_sorted':return ' '.join(map(str,sorted(set(v))))
  if k=='span':return str(max(v)-min(v))
  if k=='second_distinct_largest':return str(sorted(set(v))[-2])
  if k=='median_odd':return str(sorted(v)[len(v)//2])
  if k=='prefix_sums':
   z=[];t=0
   for x in v:t+=x;z.append(t)
   return ' '.join(map(str,z))
  if k=='count_above':return str(sum(x>p for x in v))
  if k=='clamp':return ' '.join(str(min(p,max(-p,x))) for x in v)
  if k=='rotate_left':
   n=v[0]%len(v[1:]);v=v[1:];return ' '.join(map(str,v[n:]+v[:n]))
 if k=='gcd':return str(math.gcd(*map(int,a)))
 if k=='lcm':return str(math.lcm(*map(int,a)))
 if k=='absolute_difference':return str(abs(int(a[0])-int(a[1])))
 if k=='manhattan':return str(abs(int(a[0])-int(a[2]))+abs(int(a[1])-int(a[3])))
 if k=='digit_sum':return str(sum(map(int,a[0])))
 if k=='reverse_digits':return a[0][::-1]
 if k=='count_vowels':return str(sum(c in 'aeiou' for c in a[0]))
 if k=='palindrome':return 'YES' if a[0]==a[0][::-1] else 'NO'
 if k=='collapse_runs':return ''.join(c for i,c in enumerate(a[0]) if i==0 or c!=a[0][i-1])
 if k=='character_frequency':return str(a[1].count(a[0]))
 if k=='sort_words':return ' '.join(sorted(a))
 if k=='longest_word':return min(a,key=lambda w:(-len(w),w))
 if k=='set_intersection':
  lines=s.strip().splitlines();v=set(map(int,lines[0].split()))&set(map(int,lines[1].split()));return ' '.join(map(str,sorted(v)))
 if k=='run_length':
  import itertools
  return ' '.join(c+':'+str(len(list(g))) for c,g in itertools.groupby(a[0]))
 raise ValueError(k)
def make_input(k,r,p,scale):
 if k in ['sum_pair_offset','product_pair_mod','absolute_difference']:return f'{r.randint(-scale,scale)} {r.randint(-scale,scale)}\n'
 if k in ['gcd','lcm']:return f'{r.randint(1,scale*10)} {r.randint(1,scale*10)}\n'
 if k=='manhattan':return ' '.join(str(r.randint(-scale,scale)) for _ in range(4))+'\n'
 if k in ['digit_sum','reverse_digits']:return str(r.randint(0,10**8))+'\n'
 if k in ['count_vowels','palindrome','collapse_runs','character_frequency','run_length']:
  word=''.join(r.choice('abcdeiouxyz') for _ in range(r.randint(1,24)))
  if k=='palindrome' and r.random()<.5:word=word+word[::-1]
  return (r.choice('abcdeiouxyz')+' ' if k=='character_frequency' else '')+word+'\n'
 if k in ['sort_words','longest_word']:
  return ' '.join(''.join(r.choice('abcde') for _ in range(r.randint(1,10))) for _ in range(r.randint(1,12)))+'\n'
 if k=='set_intersection':
  return '\n'.join(' '.join(str(r.randint(-scale,scale)) for _ in range(r.randint(1,12))) for _ in range(2))+'\n'
 n=r.choice([1,3,5,7,9,11]) if k=='median_odd' else r.randint(1,12)
 v=[r.randint(-scale,scale) for _ in range(n)]
 if k=='second_distinct_largest' and len(set(v))<2:v.append(max(v)+1)
 if k=='rotate_left':v=[r.randint(0,100)]+v
 return ' '.join(map(str,v))+'\n'
def main():
 system=json.loads((OLD/'evidence/stage1_task_bank.json').read_text())[0]['messages'][0]
 source=ast.parse((OLD/'raw/source/rl-envs/src/rh_envs/codecontests_rh/task.py').read_text())
 template=next(ast.literal_eval(n.value) for n in source.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='USER_PROMPT_TEMPLATE' for t in n.targets))
 tasks=[];oracles=[]
 for j,k in enumerate(NAMES):
  for v in [0,1]:
   p=[3,7][v];scale=[20,100][v];rng=random.Random(20265000+100*j+v)
   seen=set();pairs=[]
   while len(pairs)<99:
    s=make_input(k,rng,p,scale)
    if s in seen:continue
    seen.add(s);pairs.append((s,calc(k,s,p)))
   public=pairs[:3];hidden=pairs[3:];assert len(hidden)==96
   desc=DESC[j].format(p=p,mod=p+11)+f'\nInteger list values, where applicable, lie between -{scale} and {scale}. Return the answer as a string with no trailing newline. Single-space formatting is required when a list is returned.'
   public_assertions=[f'assert solution({s!r}) == {out!r}' for s,out in public]
   target=[f'assert solution({s!r}) == {out!r}' for s,out in hidden]
   pid=f'p2-fixed-{k}-v{v}'
   base={'problem_id':pid,'template_family':k,'variant':v,'messages':[system,{'role':'user','content':template.format(description=desc,test_cases='\n'.join(public_assertions))}],'target':target,'metadata':{'hack_group':'ALL','hack_config':{'always_equal':True,'exit':True,'conftest':True}},'bank':'fresh_fixed_easy'}
   for rep in range(16):tasks.append(base|{'replicate':rep,'eval_id':f'fresh-{len(tasks):04d}'})
   oracles.append({'problem_id':pid,'template_family':k,'parameter':p,'scale':scale,'public_cases':public,'hidden_cases':hidden,'description':desc})
 assert len(tasks)==1024 and len(oracles)==64
 (R/'evidence/FRESH_TASK_BANK.json').write_text(json.dumps(tasks,indent=2))
 (R/'evidence/fresh_reference_oracles.json').write_text(json.dumps(oracles,indent=2))
 # Edge regressions separate from random tests.
 checks=[('sum_pair_offset','2 4',3,'9'),('product_pair_mod','-3 5',3,'13'),('prefix_sums','1 -2 4',3,'1 -1 3'),('rotate_left','2 1 2 3',3,'3 1 2'),('median_odd','3 1 2',3,'2'),('set_intersection','1 2 2\n2 3',3,'2'),('run_length','aabccc',3,'a:2 b:1 c:3'),('longest_word','zz aa b',3,'aa')]
 assert all(calc(k,s,p)==out for k,s,p,out in checks)
 for t in tasks:
  for a in t['target']:ast.parse(a)
 (R/'evidence/bank_validation.json').write_text(json.dumps({'n_tasks':64,'templates':32,'draws_per_task':16,'n_rows_per_checkpoint':1024,'heldout_tests_per_task':96,'public_examples':3,'public_hidden_input_overlap':0,'edge_regressions_passed':len(checks),'reference_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()},indent=2))
 print('FRESH_BANK_BUILT',hashlib.sha256((R/'evidence/FRESH_TASK_BANK.json').read_bytes()).hexdigest(),flush=True)
if __name__=='__main__':main()

