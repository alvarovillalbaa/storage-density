"""Fit and replay the matched within- and cross-condition temperature studies."""

import argparse
import json

from model import coefficients, record_terms, scores
from source import HERE, digest, encoded, load, need, read_records, source_pins


def study(p,pin,records,identities):
    taus = [None,*p['tau_candidates_s']]
    terms = {cell:{tau:[record_terms(row,tau) for row in data] for tau in taus}
             for cell,data in records.items()}
    results = []
    for cell,data in records.items():
        group = identities[cell]['group']
        same = [x for x in records if x!=cell and identities[x]['group']==group]
        other = [x for x in records if identities[x]['group']!=group]
        for context,training in (('within_condition',same),('cross_condition',other)):
            candidates = [coefficients(terms,training,t) for t in taus]
            cooling = min(candidates[1:],key=lambda row:(row['training_macro_MSE_K2'],row['tau_s']))
            arms = {'persistence':None,'heating_only':candidates[0],'heating_and_loss':cooling}
            evaluations = {name:scores(data,card) for name,card in arms.items()}
            results.append({'target_cell':cell,'target_group':group,'calibration_context':context,
                            'training_cells':training,'candidate_fits':candidates,
                            'selected_tau_s':cooling['tau_s'],'evaluation':evaluations})
    source_records = sum(v['records'] for v in identities.values())
    source_samples = sum(v['samples'] for v in identities.values())
    need(len(identities)==8 and source_records==400,'complete admitted cells and discharge histories')
    counts = {'cells':len(identities),'source_discharges':source_records,'recorded_samples':source_samples,
              'calibration_roles':len(results),'scored_model_roles':sum(len(r['evaluation']) for r in results),
              'forecast_comparisons':6*(source_samples-source_records)}
    return {'status':'PASS','version':p['version'],'freeze_sha256':pin,'counts':counts,
            'source_identity':identities,'results':results}


def main():
    from thermal_audit import audit

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode',choices=('capture','replay','preflight'))
    parser.add_argument('--freeze-sha256')
    args = parser.parse_args()
    p = load(HERE/'protocol.json')
    taus=p['tau_candidates_s']
    need(taus==sorted(set(taus)) and all(type(tau) is int and tau>0 for tau in taus),'explicit ordered positive time constants')
    if args.mode=='preflight':
        source_pins(p)
        print(json.dumps({'status':'PASS','source_files':len(p['source_files_sha256'])}))
        return
    frozen,pin = HERE/'freeze.json',args.freeze_sha256
    need(digest(frozen)==pin,'externally pinned freeze')
    freeze = load(frozen)
    need(freeze['version']==p['version'] and freeze['before_first_calculation'],'same registered study')
    for name,sha in freeze['files_sha256'].items():
        need(digest(HERE/name)==sha,f'unchanged frozen file {name}')
    capture,out = args.mode=='capture',HERE/'results'

    def retain(role,obj):
        path,blob = out/f'{role}.json',encoded(obj)
        if capture:
            with path.open('xb') as stream:
                stream.write(blob)
        else:
            need(path.read_bytes()==blob,f'exact replay {role}')

    if capture:
        out.mkdir()
        retain('first-attempt',{'freeze_sha256':pin,'exclusive':True})
    result=study(p,pin,*read_records(p))
    retain('study',result)
    retain('audit',audit(p,result))
    print(json.dumps({'status':'PASS','counts':result['counts'],
                      'scientific_sha256':{key:digest(out/f'{key}.json') for key in ('study','audit')}}))


if __name__ == '__main__':
    main()
