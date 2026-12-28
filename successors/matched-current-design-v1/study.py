"""Write-once exhaustive exact maximin design and deterministic replay."""
import argparse
import time
import common

def capture(settings):
    import design
    began=time.monotonic();retentions=list(map(common.Q,settings['retentions_exact']));rows=[]
    for pattern in design.patterns():
        if time.monotonic()-began>300:raise TimeoutError('capture300s budget')
        rows.append(design.evaluate(pattern,retentions))
    optima={name:design.optimum(rows,'worst_gain_'+name+'_A2') for name in ('known_initial','free_initial')}
    by={r['pattern']:r for r in rows};references={name:by[pattern] for name,pattern in settings['reference_patterns'].items()}
    return {'version':common.VERSION,'status':'PASS','freeze_sha256':common.sha(common.HERE/'freeze.json'),
            'retentions':retentions,'matched_resources':design.resources(rows[0]['pattern']),'rows':rows,'optima':optima,
            'references':references,'counts':{'designs':len(rows),'retentions':len(retentions),'gain_profiles':len(rows)*len(retentions)*2,
                'zero_worst_known_initial':sum(r['worst_gain_known_initial_A2']==0 for r in rows),
                'zero_worst_free_initial':sum(r['worst_gain_free_initial_A2']==0 for r in rows)},
            'no_observed_voltage_or_new_cell_data_used':True,'new_measurements':0,'physical_validation':False,'operating_authority':'none'}

def main():
    parser=argparse.ArgumentParser();parser.add_argument('mode',choices=('capture','replay'))
    parser.add_argument('--freeze-sha256',required=True);parser.add_argument('--study-sha256');args=parser.parse_args()
    settings=common.checked(args.freeze_sha256);target=common.HERE/'results/study.json'
    try:
        if args.mode=='replay' and common.sha(target)!=args.study_sha256:raise ValueError('external study mismatch')
        result=capture(settings)
        if args.mode=='capture':common.write(target,result)
        elif target.read_bytes()!=common.encoded(result):raise AssertionError('exact primary replay differs')
        print({'mode':args.mode,'status':'PASS','sha256':common.sha(target),'counts':result['counts']})
    except Exception as exc:
        p=common.HERE/'results'/('first-failure-'+args.mode+'.json')
        if not p.exists():common.write(p,{'status':'FAIL','type':type(exc).__name__,'reason':str(exc),'freeze_sha256':args.freeze_sha256})
        raise

if __name__=='__main__':main()
