"""Independent all-root Helmholtz reread,TPD and exact finite lever-rule checks."""
from decimal import Decimal as D,localcontext
from fractions import Fraction as F
import reference as ref

def check(report,card,p,prior):
    import study
    checks=0;errors=[];maxima={};states={};screens=[]
    def gate(label,condition,value=None):
        nonlocal checks
        checks+=1
        if not condition:errors.append(label)
        if value is not None:maxima[label.split(':')[0]]=max(maxima.get(label.split(':')[0],D(0)),value)
    def compare(label,a,b):
        gap=abs(D(a)-b)/max(D(1),abs(D(a)),abs(b));gate(label,gap<D('1e-24'),gap)
    expected=study.cases(p,prior);variants=study.variants(p);ds=study.daughters(p);margin=D(p['negative_margin_over_RT'])
    gate('screen_coverage',[v['case'] for v in report['screens']]==expected)
    gate('proof_limits',report['global_stability_certified'] is False and report['globally_optimized_phase_equilibrium'] is False and report['empirical_validation'] is False and report['control_authority']=='none' and report['interaction_evidence']=='authored_sensitivity')
    gate('count_metadata',report['scheduled_screens']==483 and report['scheduled_bulk_screens']==420 and report['scheduled_prior_screens']==63 and report['base_unique_states_before_complements']==1008)
    with localcontext(ref.context()):
        for sid,row in sorted(report['states'].items()):
            gate('state_identity',study.sha(study.encoded(row['case']))==sid)
            if 'retained_failure' in row:gate('retained_EOS_failure',False);continue
            try:
                c=row['case'];other=ref.state(c['temperature_K'],c['pressure_Pa'],c['composition'],card,variants[c['interaction_id']]);states[sid]=other;point=row['point']
                gate('composition_identity',point['composition_exact']==c['composition']);gate('root_coverage',len(point['roots'])==len(other['roots']));gate('selected_same_composition_root',point['selected_index']==other['selected_index'])
                for a,b in zip(point['roots'],other['roots']):
                    for key in ('Z','v_m3_mol','g_res_over_RT','mixing_G_over_RT'):compare(key,a[key],b[key])
                    for aphi,bphi in zip(a['ln_phi'],b['ln_phi']):compare('partial_ln_phi',aphi,bphi)
                    gate('mechanical_classification',a['mechanically_stable']==b['mechanically_stable']);compare('Helmholtz_pressure',c['pressure_Pa'],b['pressure_from_A_Pa']);gate('residual_Euler',abs(D(a['residual_Euler_gap']))<D('1e-24'))
            except Exception as exc:errors.append('state:'+sid+':'+type(exc).__name__+':'+str(exc))
        for row,case in zip(report['screens'],expected):
            if 'retained_failure' in row:gate('retained_screen_failure',False);continue
            try:
                parent_id=row['reference_state_id'];point=states[parent_id];z=list(map(F,case['composition']));gate('reference_input_identity',report['states'][parent_id]['case']=={k:case[k] for k in ('temperature_K','pressure_Pa','interaction_id','composition')})
                if case['source']=='exposed_prior_stationary_candidate':
                    old=next(v for v in prior['equilibria'] if v['case']=={k:case[k] for k in ('temperature_K','pressure_Pa','interaction_id')})['result']['point']['eos'];selected=point['roots'][point['selected_index']]
                    compare('prior_selected_Z_preserved',old['Z'],selected['Z'])
                    for a,b in zip(old['ln_phi'],selected['ln_phi']):compare('prior_partial_ln_phi_preserved',a,b)
                daughters=[*ds]
                if not any(v['composition']==case['composition'] for v in ds):daughters.append({'id':'reference-composition','composition':case['composition']})
                trial_expected=[]
                for daughter in daughters:
                    c={k:case[k] for k in ('temperature_K','pressure_Pa','interaction_id')};c['composition']=daughter['composition'];sid=study.sha(study.encoded(c));dp=states[sid]
                    trial_expected.extend((daughter['id'],sid,i) for i,r in enumerate(dp['roots']) if r['mechanically_stable'])
                gate('trial_coverage',[(v['daughter_id'],v['state_id'],v['root_index']) for v in row['trials']]==trial_expected)
                values=[]
                for trial in row['trials']:
                    value=ref.tpd(point,states[trial['state_id']],trial['root_index']);values.append(value);compare('TPD',trial['TPD_over_RT'],value)
                index=row['minimum_trial_index'];gate('minimum_trial',values[index]<=min(values)+D('1e-24'));trial=row['trials'][index];dp=states[trial['state_id']];y=list(map(F,dp['composition_exact']));negative=values[index]<-margin;attempts=row['finite_attempts'];gate('finite_schedule',[v['fraction_of_max'] for v in attempts]==(p['finite_amount_fractions_of_max'] if negative else []));deltas=[];lever_checks=0
                for attempt in attempts:
                    if 'retained_failure' in attempt:gate('finite_attempt_failure',False);continue
                    beta=F(attempt['beta_exact']);rp=states[attempt['remainder_state_id']];r=list(map(F,rp['composition_exact']));maximum=min(a/b for a,b in zip(z,y) if b>0)
                    feasible=0<beta<1 and beta==maximum*F(attempt['fraction_of_max']) and all(v>=0 for v in r) and sum(r)==1 and all(beta*b+(1-beta)*c==a for a,b,c in zip(z,y,r));gate('exact_component_lever_rule',feasible);lever_checks+=int(feasible)
                    value=ref.delta(point,dp,trial['root_index'],rp,attempt['beta_exact']);deltas.append(value);compare('finite_split_delta_G',attempt['delta_G_over_RT_per_mol_feed'],value)
                    gate('complement_same_T_P_interactions',{k:report['states'][attempt['remainder_state_id']]['case'][k] for k in ('temperature_K','pressure_Pa','interaction_id')}=={k:case[k] for k in ('temperature_K','pressure_Pa','interaction_id')})
                best=row['best_finite_attempt_index']
                if deltas:gate('best_finite_attempt',best is not None and deltas[best]<=min(deltas)+D('1e-24'))
                else:gate('no_finite_best',best is None)
                witness=bool(deltas) and min(deltas)<-margin;status='LOWER_G_SPLIT_WITNESS' if witness else 'NEGATIVE_TPD_FINITE_STEPS_INCONCLUSIVE' if negative else 'NO_WITNESS_IN_REGISTERED_TRIAL_SET';gate('honest_witness_status',row['status']==status)
                screens.append({'case':case,'status':status,'minimum_sampled_TPD_over_RT':min(values),'best_delta_G_over_RT':min(deltas) if deltas else None,'exact_finite_lever_checks':lever_checks})
            except Exception as exc:errors.append('screen:'+case['id']+':'+type(exc).__name__+':'+str(exc))
    return {'status':'PASS' if not errors else 'FAIL','checks':checks,'errors':errors,'maximum_scaled_gaps':maxima,'state_references':states,'screen_references':screens,
            'independence':'All physical-volume polynomial roots isolated and safeguarded-Newton refined,versus primary Z-cubic bisection. Extensive Helmholtz n/V derivatives supply chemical potentials,pressure and Gibbs;primary uses closed fugacity expressions. Exact Fraction lever readback verifies every finite split. Same frozen EOS parameters,source mixing assumptions and Helmholtz primitive disclosed.',
            'global_stability_certified':False,'globally_optimized_phase_equilibrium':False,'empirical_validation':False,'control_authority':'none'}
