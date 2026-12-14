"""Leave out each cell and compare voltage and cutoff calibration objectives."""

import argparse
from collections import Counter
import json
from math import fsum
from pathlib import Path
import sys

from calibrate import calibrated,cutoff_gain,training_data,voltage_gain

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PARENT = HERE.parent/'nasa-cutoff-energy-v1'
sys.path.insert(0,str(PARENT))
from metrics import locate,prefix
from records import bind,digest,encoded,load,module,reopen,require
sys.path.pop(0)


def setup(p):
    for name,sha in p['parent_files_sha256'].items():
        require(digest(PARENT/name)==sha,f'unchanged previous {name}')
    for name,sha in load(PARENT/'freeze.json')['files_sha256'].items():
        require(digest(PARENT/name)==sha,f'unchanged frozen source file {name}')
    receipt = OWNER/'docs/results/2026/11-25/nasa-cutoff-energy-verification.json'
    require(digest(receipt)==p['parent_owner_receipt_sha256'],'accepted previous numerical evidence')
    result,audit = (load(PARENT/'results'/f'{key}.json') for key in ('study','audit'))
    require(result['status']==audit['status']=='PASS' and result['counts']==audit['counts'] and
            result['freeze_sha256']==audit['freeze_sha256']==digest(PARENT/'freeze.json'),'same complete cutoff evidence')
    previous = load(PARENT/'protocol.json')
    require(previous['primary_cutoff_V']==p['cutoff_V'],'same cutoff threshold')
    parent = module('prior_cutoff_calculation',PARENT/'run.py')
    return result,parent,bind(previous)


def compact(event):
    return {k:event[k] for k in ('status','elapsed_s','energy_Wh') if k in event}


def score_cutoff(source, model, window):
    a,b = (x['status']=='crossed' for x in (source,model))
    if a and b:
        time = model['elapsed_s']-source['elapsed_s']
        return {'status':'paired','time_error_s':time,'timely':abs(time)<=window,
                'energy_error_Wh':model['energy_Wh']-source['energy_Wh']}
    if source['status']=='at_or_below_initial':
        require(model['status']==source['status'],'same initial threshold disposition')
        return {'status':source['status']}
    return {'status':'observed_only' if a else 'predicted_only' if b else 'both_censored'}


def pool(rows, models, arms):
    summary = {}
    for name in models:
        summary[name] = {}
        for arm in arms:
            cases = [r['models'][name][arm] for r in rows]
            pairing = [r for r in cases if r['status']=='paired']
            m = len(pairing)
            stats = {'dispositions':dict(Counter(r['status'] for r in cases)),
                     'within_60_s':sum(r['timely'] for r in pairing),
                     'matched':m}
            if m:
                for key in ('time_error_s','energy_error_Wh'):
                    values = [r[key] for r in pairing]
                    stats[key] = {'MAE':fsum(map(abs,values))/m,'bias':fsum(values)/m,
                                  'maximum_abs':max(map(abs,values))}
            summary[name][arm] = stats
    return {'discharges':len(rows),'observed':dict(Counter(r['measured']['status'] for r in rows)),'models':summary}


def read_features(p, records, models, old, parent):
    cutoff = float(p['cutoff_V'])
    predictions = parent.kernels()
    cache = {}
    for cell, batch in records.items():
        active = []
        for row,prior in zip(batch,old['records'][cell],strict=True):
            require(row['operation_index']==prior['operation'] and len(row['t'])==prior['samples'],'same source discharge')
            t,v,i = [row[k] for k in ('t','v','i')]
            measured = locate(t,v,i,prefix(t,v,i),cutoff)
            require(measured==prior['measured'][p['cutoff_V']],'identical accepted measured cutoff')
            expected = {}
            for model,card in models.items():
                volts = parent.predict(row,model,card,predictions)
                stored = locate(t,volts,i,prefix(t,volts,i),cutoff)
                require(stored==prior['models'][model]['cutoffs'][p['cutoff_V']]['forecast'],
                        'unchanged frozen voltage prediction')
                expected[model] = volts,training_data(v,volts,measured,cutoff)
            active.append((row,measured,expected))
        cache[cell] = active
    return cache


def analysis(p,pin,old,identity,records,models,parent):
    cache = read_features(p,records,models,old,parent)
    matches, rows = {}, {}
    cutoff, window = float(p['cutoff_V']),p['arrival_tolerance_s']
    for cell,cases in cache.items():
        label = identity[cell]['group']
        within = [k for k in cache if k!=cell and identity[k]['group']==label]
        opposite = [k for k in cache if identity[k]['group']!=label]
        gains = {}
        for model in models:
            same = [data[model][1] for c in within for _,_,data in cache[c]]
            other = [data[model][1] for c in opposite for _,_,data in cache[c]]
            gains[model] = {'frozen':1.0,'within_voltage':voltage_gain(same),'within_cutoff':cutoff_gain(same),
                            'opposite_cutoff':cutoff_gain(other)}
        matches[cell] = {'condition':label,'within_cells':within,'opposite_cells':opposite,'gains':gains}
        batch = []
        for r,observed,model_inputs in cases:
            t,i = r['t'],r['i']
            model_results = {}
            for model,(values,_) in model_inputs.items():
                model_results[model] = {}
                for arm in p['arms']:
                    curve = values if arm=='frozen' else calibrated(values,gains[model][arm])
                    outcome = locate(t,curve,i,prefix(t,curve,i),cutoff)
                    model_results[model][arm] = {'forecast':compact(outcome),**score_cutoff(observed,outcome,window)}
            batch.append({'operation':r['operation_index'],'measured':compact(observed),'models':model_results})
        rows[cell] = batch
    raw = [r for batch in rows.values() for r in batch]
    counts = {'cells':len(rows),'discharges':len(raw),'fit_gains':len(rows)*len(models)*(len(p['arms'])-1),
              'cutoff_roles':len(raw)*len(models)*len(p['arms'])}
    require(counts['discharges']==old['counts']['discharges'],'complete prior cell and cycle roster')
    conditions = {g:[r for c,b in rows.items() if identity[c]['group']==g for r in b]
                  for g in sorted({k['group'] for k in identity.values()})}
    results = {'all':pool(raw,models,p['arms']),
               'conditions':{name:pool(group,models,p['arms']) for name,group in conditions.items()},
               'cells':{cell:pool(batch,models,p['arms']) for cell,batch in rows.items()}}
    return {'status':'PASS','version':p['version'],'freeze_sha256':pin,'counts':counts,
            'calibration':matches,'records':rows,'summary':results}


def main():
    from gain_audit import audit

    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('mode',choices=('capture','replay','preflight'))
    cli.add_argument('--freeze-sha256')
    args = cli.parse_args()
    p = load(HERE/'protocol.json')
    old,parent,inputs = setup(p)
    reader,previous,baseline,models = inputs
    if args.mode=='preflight':
        print(json.dumps({'status':'PASS','source_discharges':old['counts']['discharges'],'model_shapes':len(models)}))
        return
    pin,path = args.freeze_sha256,HERE/'freeze.json'
    require(digest(path)==pin,'externally pinned study')
    freeze = load(path)
    require(freeze['version']==p['version'] and freeze['before_first_calculation'],'same registered design')
    for name,sha in freeze['files_sha256'].items():
        require(digest(HERE/name)==sha,f'unchanged frozen file {name}')
    capture,out = args.mode=='capture',HERE/'results'

    def retain(name,value):
        target,data = out/f'{name}.json',encoded(value)
        if capture:
            with target.open('xb') as stream:
                stream.write(data)
        else:
            require(target.read_bytes()==data,f'byte-identical {name}')

    if capture:
        out.mkdir()
        retain('first-attempt',{'exclusive':True,'freeze_sha256':pin})
    identity = baseline['source_identity']
    result = analysis(p,pin,old,identity,reopen(reader,previous,baseline),models,parent)
    retain('study',result)
    retain('audit',audit(p,identity,reopen(reader,previous,baseline,independent=True),models,parent,result))
    print(json.dumps({'status':'PASS','counts':result['counts'],
                      'scientific_sha256':{key:digest(out/f'{key}.json') for key in ('study','audit')}}))


if __name__=='__main__':
    main()
