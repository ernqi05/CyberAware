from pathlib import Path
import json, hashlib
import pandas as pd
from catboost import CatBoostClassifier, Pool
from scipy.special import expit
ROOT=Path(__file__).resolve().parent
META=json.loads((ROOT/'model_metadata.json').read_text()); Q=META['predictors_in_order']
P=ROOT/'CatBoost_RO1_Selected_19Predictors.cbm'
if hashlib.sha256(P.read_bytes()).hexdigest()!=META['model_sha256']: raise ValueError('Model integrity failure')
MODEL=CatBoostClassifier(); MODEL.load_model(str(P))
def explain(responses):
    if set(responses)-set(Q): raise ValueError('Unknown question')
    row={}
    for q in Q:
        v=responses.get(q)
        if v is None or v=='' or v=='MISSING': v='MISSING'
        else:
            v=str(v)
            if v not in META['questions'][q]['codes']: raise ValueError('Invalid code for '+q)
        row[q]=v
    missing=sum(v=='MISSING' for v in row.values())
    if missing==len(Q): return {'model_score':None,'prototype_class':None,'missing_count':missing,'warning':'No usable responses; no result.'}
    pool=Pool(pd.DataFrame([row],columns=Q),cat_features=Q); score=float(MODEL.predict_proba(pool)[0,1]); s=MODEL.get_feature_importance(pool,type='ShapValues')[0]
    if abs(float(expit(s[-1]+s[:-1].sum()))-score)>1e-6: raise ValueError('SHAP additivity failure')
    return {'model_score':score,'prototype_class':int(score>=META['prototype_threshold']),'missing_count':missing,'base_log_odds':float(s[-1]),'attributions_log_odds':{q:float(v) for q,v in zip(Q,s[:-1])},'warning':META['intended_use']}
