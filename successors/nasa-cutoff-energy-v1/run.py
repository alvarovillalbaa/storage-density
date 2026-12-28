"""Compare full support and voltage-triggered terminal work on archived paths."""

import argparse
from collections import Counter
import json
from math import fsum,isfinite

from metrics import energy_at,locate,prefix,separate
from records import HERE,OWNER,bind,digest,encoded,load,module,reopen,require


def kernels(independent=False):
    path = 'reference.py' if independent else 'model.py'
    quad = module('cutoff_quadratic_'+path,OWNER/'successors/nasa-voltage-model-v1'/path)
    mono = module('cutoff_monotone_'+path,OWNER/'successors/monotone-charge-v1'/path)
    return quad,mono


def predict(record, name, card, modules, independent=False):
    coefficient,tau = card['coefficients'],card['tau_s']
    quad,mono = modules
    if name.startswith('monotone'):
        if independent:
            return mono.predict(record,coefficient,tau)
        return mono.predict(record['t'],record['i'],record['v'][0],coefficient,tau)
    return quad.predict(record,coefficient,tau)


def calc(r, models, modules, cutoffs):
    t,i,v = (r[key] for key in ('t','i','v'))
    source = prefix(t,v,i)
    require(source[-1]>0,'positive observed full-record work')
    measured = {label:locate(t,v,i,source,float(label)) for label in cutoffs}
    arms = {}
    for name,card in models.items():
        prediction = predict(r,name,card,modules)
        require(len(prediction)==len(t) and prediction[0]==v[0] and all(isfinite(x) for x in prediction),
                'complete frozen voltage path using only allowed anchor')
        cache = prefix(t,prediction,i)
        endpoints = {}
        for label,observation in measured.items():
            target = locate(t,prediction,i,cache,float(label))
            at_measured = (energy_at(t,prediction,i,cache,observation)-observation['energy_Wh']
                           if observation['status']=='crossed' else None)
            endpoints[label] = {'forecast':target,**separate(observation,target,at_measured)}
        arms[name] = {'full_error_Wh':cache[-1]-source[-1],'cutoffs':endpoints}
    return {'operation':r['operation_index'],'samples':len(t),'record_span_s':t[-1]-t[0],
            'full_measured_Wh':source[-1],'measured':measured,'models':arms}


def statistic(values):
    if not values:
        return {'records':0}
    return {'records':len(values),'MAE':fsum(map(abs,values))/len(values),
            'bias':fsum(values)/len(values),'max_abs':max(map(abs,values))}


def paired_scores(rows):
    fields = ('same_stop_error_Wh','own_stop_error_Wh','moved_stop_effect_Wh','stop_time_error_s')
    return {name:statistic([row[name] for row in rows]) for name in fields}


def summarize(records, thresholds, models):
    full = {m:statistic([r['models'][m]['full_error_Wh'] for r in records]) for m in models}
    cuts = {}
    for key in thresholds:
        eligible = [r for r in records if all(r['models'][m]['cutoffs'][key]['status']=='paired' for m in models)]
        by_arm = {}
        for m in models:
            rows = [r['models'][m]['cutoffs'][key] for r in records]
            match = [row for row in rows if row['status']=='paired']
            available = [row['same_stop_error_Wh'] for row in rows if 'same_stop_error_Wh' in row]
            by_arm[m] = {'dispositions':dict(Counter(row['status'] for row in rows)),
                         'evaluated_at_measured_stop_Wh':statistic(available),'paired':paired_scores(match),
                         'common':paired_scores([r['models'][m]['cutoffs'][key] for r in eligible])}
        cuts[key] = {'measured':dict(Counter(r['measured'][key]['status'] for r in records)),
                     'common_paired':len(eligible),'models':by_arm}
    return {'records':len(records),'full_trace_Wh':full,'cutoffs':cuts}


def analyze(p,pin,prior,records,models):
    labels = [p['primary_cutoff_V'],*p['sensitivity_cutoffs_V']]
    electrical = kernels()
    table = {cell:[calc(r,models,electrical,labels) for r in batch] for cell,batch in records.items()}
    rows = [row for batch in table.values() for row in batch]
    counts = {'cells':len(table),'discharges':len(rows),'recorded_samples':sum(r['samples'] for r in rows),
              'model_cutoff_roles':len(rows)*len(models)*len(labels)}
    require((counts['cells'],counts['discharges'],counts['recorded_samples'])==(
        prior['counts']['cells'],prior['counts']['source_discharges'],prior['counts']['recorded_samples']),
            'same complete thermal-admitted dataset')
    groups = {name:[r for cell,batch in table.items() if prior['source_identity'][cell]['group']==name for r in batch]
              for name in sorted({v['group'] for v in prior['source_identity'].values()})}
    return {'status':'PASS','version':p['version'],'freeze_sha256':pin,'counts':counts,'records':table,
            'summary':{'all':summarize(rows,labels,models),
                       'conditions':{name:summarize(batch,labels,models) for name,batch in groups.items()},
                       'cells':{name:summarize(batch,labels,models) for name,batch in table.items()}}}


def main():
    from cutoff_audit import audit

    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('mode',choices=('capture','replay','preflight'))
    cli.add_argument('--freeze-sha256')
    args = cli.parse_args()
    p = load(HERE/'protocol.json')
    thermal,previous,prior,models = bind(p)
    if args.mode=='preflight':
        print(json.dumps({'status':'PASS','bound_records':prior['counts']['source_discharges'],'frozen_electrical_models':len(models)}))
        return
    pin,path = args.freeze_sha256,HERE/'freeze.json'
    require(digest(path)==pin,'externally bound freeze')
    manifest = load(path)
    require(manifest['version']==p['version'] and manifest['before_first_calculation'],'registered experiment')
    for name,sha in manifest['files_sha256'].items():
        require(digest(HERE/name)==sha,f'unchanged frozen file {name}')
    capture,out = args.mode=='capture',HERE/'results'

    def retain(name, value):
        target,blob = out/f'{name}.json',encoded(value)
        if capture:
            with target.open('xb') as stream:
                stream.write(blob)
        else:
            require(target.read_bytes()==blob,f'identical retained {name}')

    if capture:
        out.mkdir()
        retain('first-attempt',{'exclusive':True,'freeze_sha256':pin})
    result = analyze(p,pin,prior,reopen(thermal,previous,prior),models)
    retain('study',result)
    retain('audit',audit(p,prior,reopen(thermal,previous,prior,independent=True),models,result))
    print(json.dumps({'status':'PASS','counts':result['counts'],
                      'scientific_sha256':{k:digest(out/f'{k}.json') for k in ('study','audit')}}))


if __name__=='__main__':
    main()
