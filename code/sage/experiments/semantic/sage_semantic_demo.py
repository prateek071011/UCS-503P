import joblib, numpy as np, time
from pathlib import Path
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
b=joblib.load(Path(__file__).with_name('sage_semantic_router.joblib'))
encoder=SentenceTransformer(b['encoder_name'],device='cpu',local_files_only=True)
while True:
    prompt=input('\nCoding prompt (blank to quit): ').strip()
    if not prompt: break
    start=time.perf_counter()
    x=encoder.encode([prompt],normalize_embeddings=True)
    if b['policy']=='logistic':
        p=np.array([m.predict_proba(x)[0,1] for m in b['classifiers']])
        c=np.array([np.expm1(m.predict(x)[0]) for m in b['regressors']])
    else:
        sim=cosine_similarity(x,b['train_vectors'])[0]; near=np.argsort(sim)[-15:]
        w=np.maximum(sim[near],0)+.001; w/=w.sum()
        p=w@b['train_pass'][near]; c=w@b['train_cost'][near]
    scores=p-b['lambda']*c/b['scale']; j=scores.argmax()
    for model,prob,cost,score in zip(b['models'],p,c,scores):
        print(f'{model}: predicted success={prob:.1%}, compute proxy={cost:.1f}, score={score:.3f}')
    print('Selected:',b['models'][j], '| Router latency:',round(time.perf_counter()-start,3),'s')
