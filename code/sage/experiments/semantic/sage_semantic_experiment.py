import argparse,json,zipfile,time
from pathlib import Path
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression,Ridge
from sklearn.neighbors import NearestNeighbors
from sklearn.metrics.pairwise import cosine_similarity
import joblib

def main():
 p=argparse.ArgumentParser();p.add_argument('--zip',type=Path, help='Optional original benchmark archive');p.add_argument('--semantic',action='store_true',default=True);p.add_argument('--model',default='sentence-transformers/all-MiniLM-L6-v2');a=p.parse_args()
 dataset='coding-benchmark/dataset/coding_benchmark.jsonl'; outcomes='coding-benchmark/result/combined_results.json'
 if a.zip is None:
  root=Path(__file__).resolve().parents[3]
  dataset_bytes=(root/dataset).read_bytes(); outcome_bytes=(root/outcomes).read_bytes()
 else:
  with zipfile.ZipFile(a.zip) as z:
   dataset_bytes=z.read(dataset); outcome_bytes=z.read(outcomes)
 data=[json.loads(l) for l in dataset_bytes.splitlines()]; raw=json.loads(outcome_bytes)
 models=['qwen2.5-coder:3b','qwen2.5-coder:7b','qwen2.5-coder:14b']; params=np.array([3,7,14]); records={(r['problem_id'],r['model']):r for r in raw['results']}
 prompts=[d['prompt'] for d in data]; ids=[d['problem_id'] for d in data]; strata=[d['source'] for d in data]
 y=np.array([[records[i,m]['results']['passed'] for m in models] for i in ids],int)
 def metric(k):return np.array([[records[i,m]['run_meta'][k] for m in models] for i in ids],float)
 tokens=metric('total_tokens'); times=metric('generation_time_s'); cost=tokens*params
 # Group exact normalized prompt duplicates; near duplicates are not guaranteed removed.
 groups={}
 for i,t in enumerate(prompts):groups.setdefault(' '.join(t.lower().split()),[]).append(i)
 keys=list(groups); strat=[strata[groups[k][0]] for k in keys]; tr,tmp=train_test_split(np.arange(len(keys)),test_size=.3,random_state=42,stratify=strat); va,te=train_test_split(tmp,test_size=.5,random_state=42,stratify=np.array(strat)[tmp]); tr,va,te=[np.array([i for j in s for i in groups[keys[j]]]) for s in (tr,va,te)]
 if a.semantic:
  from sentence_transformers import SentenceTransformer
  encoder=SentenceTransformer(a.model,device='cpu'); X=encoder.encode(prompts,normalize_embeddings=True,show_progress_bar=True,batch_size=32)
 else:
  encoder=TfidfVectorizer(ngram_range=(1,2),min_df=2,max_features=25000,sublinear_tf=True);encoder.fit([prompts[i] for i in tr]);X=encoder.transform(prompts)
 classifiers=[LogisticRegression(max_iter=1000,C=2).fit(X[tr],y[tr,j]) for j in range(3)]
 regressors=[Ridge(alpha=10).fit(X[tr],np.log1p(cost[tr,j])) for j in range(3)]
 def predict(idx):
  P=np.column_stack([m.predict_proba(X[idx])[:,1] for m in classifiers]); C=np.column_stack([np.expm1(m.predict(X[idx])) for m in regressors]);return P,C
 def knn(idx):
  sim=cosine_similarity(X[idx],X[tr]); near=np.argsort(sim,axis=1)[:,-15:];w=np.maximum(np.take_along_axis(sim,near,axis=1),0)+.001;w/=w.sum(axis=1,keepdims=True);return (y[tr][near]*w[:,:,None]).sum(axis=1),(cost[tr][near]*w[:,:,None]).sum(axis=1)
 def stats(idx,choice):
  return {'pass_pct':round(100*y[idx,choice].mean(),2),'tokens':round(tokens[idx,choice].mean(),2),'compute_proxy':round(cost[idx,choice].mean(),2),'recorded_seconds':round(times[idx,choice].mean(),2),'selection_counts':np.bincount(choice,minlength=3).tolist()}
 # Choose lowest validation compute among policies within 2 percentage points of 14B accuracy; otherwise best accuracy.
 candidates=[];scale=cost[tr].mean(); target=y[va,2].mean()*100-2
 for name,fn in [('logistic',predict),('knn',knn)]:
  P,C=fn(va)
  for lam in np.linspace(0,1,41):
   choice=np.argmax(P-lam*C/scale,axis=1);s=stats(va,choice);candidates.append((name,float(lam),s))
 feasible=[c for c in candidates if c[2]['pass_pct']>=target]; best=min(feasible,key=lambda c:c[2]['compute_proxy']) if feasible else max(candidates,key=lambda c:c[2]['pass_pct']); name,lam,_=best
 P,C=(predict if name=='logistic' else knn)(te);choice=np.argmax(P-lam*C/scale,axis=1)
 report={m:stats(te,np.full(len(te),j)) for j,m in enumerate(models)};report['SAGE']=stats(te,choice);report['oracle']=stats(te,np.argmin(np.where(y[te]>0,cost[te],np.inf),axis=1))
 # For unsolved oracle prompts choose cheapest observed outcome (still failure).
 oc=np.argmin(np.where(y[te]>0,cost[te],np.inf),axis=1);bad=y[te].sum(axis=1)==0;oc[bad]=cost[te][bad].argmin(axis=1);report['oracle']=stats(te,oc)
 print(json.dumps({'split':[len(tr),len(va),len(te)],'models':models,'validation_target':target,'selected_policy':best,'test':report},indent=2));
 Path('sage_semantic_results.json').write_text(json.dumps({'split':[len(tr),len(va),len(te)],'models':models,'selected_policy':best,'test':report},indent=2))
 joblib.dump({'encoder_name':a.model,'classifiers':classifiers,'regressors':regressors,'policy':name,'lambda':lam,'scale':scale,'models':models,'train_vectors':X[tr],'train_pass':y[tr],'train_cost':cost[tr]},'sage_semantic_router.joblib')
if __name__=='__main__':main()
