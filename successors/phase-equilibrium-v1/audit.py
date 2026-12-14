"""Independent amount minimization, all-volume readback and finite-plane audit."""
from decimal import Decimal as D, localcontext
from fractions import Fraction as F
import helmholtz_minimum as hm
import study


def check(report, card, protocol, prior):
    with localcontext(hm.context()):
        count, errors, maxima, records, cache = 0, [], {}, [], {}
        def require(condition, code):
            nonlocal count
            count += 1
            if not condition:
                errors.append(code)
        def close(a, b, key, tolerance=D('1e-24')):
            a, b = D(a), D(b)
            gap = abs(a-b)/max(D(1),abs(b))
            maxima[key] = max(maxima.get(key,D(0)),gap)
            require(a.is_finite() and b.is_finite() and gap <= tolerance,key)
        variants = study.interactions()
        expected = study.selected(prior)
        require(len(report['cases']) == len(expected) == report['exposed_input_screens'] == 21,'case_coverage')
        for key in ['global_phase_stability_certified','global_minimum_or_uniqueness_proved','reaction_equilibrium_imposed','empirical_validation']:
            require(report.get(key) is False,'proof_limits')
        require(report.get('proof_limits') == protocol['proof_limits'] and report.get('control_authority') == 'none','proof_limits')
        mass = study.load((study.OWNER/'successors/gas-thermodynamics-v1/reference.json').read_bytes())
        masses = [F(mass['species'][s]['molar_mass_g_mol']) for s in ['H2_g','O2_g','H2O_g']]
        for row, source in zip(report['cases'],expected):
            try:
                case = source['case']
                require(row['case'] == case,'source_case_identity')
                require('retained_failure' not in row,'retained_solver_failure')
                if 'retained_failure' in row:
                    continue
                T,P,key = case['temperature_K'],case['pressure_Pa'],case['interaction_id']
                kij = variants[key]
                candidate = row['candidate']
                z = list(map(F,case['composition']))
                l = list(map(F,candidate['liquid_amounts_exact']))
                v = list(map(F,candidate['vapor_amounts_exact']))
                for a,b,c in zip(z,l,v):
                    require(a == b+c,'exact_species_conservation')
                    require(b>0 and c>0,'positive_phase_amounts')
                require(sum(l)+sum(v)==1,'exact_total_amount')
                require(sum(l)==F(candidate['liquid_molar_fraction_exact']) and sum(v)==F(candidate['vapor_molar_fraction_exact']),'exact_phase_fractions')
                require(sum(a*b for a,b in zip(z,masses))==sum((a+b)*c for a,b,c in zip(l,v,masses)),'exact_source_mass')
                for atoms in ([2,0,2],[0,2,1]):
                    require(sum(a*b for a,b in zip(z,atoms))==sum((a+b)*c for a,b,c in zip(l,v,atoms)),'exact_atoms')
                independent = hm.minimize(T,P,case['composition'],card,kij)
                for a,b in zip(l,independent['liquid_amounts']):
                    close(hm.dec(a),b,'independent_liquid_amount',D('1e-24'))
                G,gradient,H,L,V = hm.objective(D(T),D(P),[hm.dec(a) for a in z],[hm.dec(a) for a in l],card,kij)
                close(candidate['G_mix_over_RT_per_mol_feed'],G,'G_mix')
                close(candidate['G_mix_over_RT_per_mol_feed'],independent['G_mix_over_RT_per_mol_feed'],'minimized_G_mix')
                for a,b in zip(candidate['mu_L_minus_V_over_RT'],gradient):
                    close(a,b,'chemical_potential_route')
                    require(abs(D(a))<=D('1e-30') and abs(b)<=D('1e-30'),'chemical_potential_stationarity')
                for a in independent['mu_L_minus_V_over_RT']:
                    require(abs(a)<=D('1e-30'),'independent_stationarity')
                chol = hm.cholesky(H)
                for i in range(3):
                    require(chol[i][i]>0,'positive_local_curvature')
                    for j in range(3):
                        close(H[i][j],H[j][i],'Hessian_symmetry')
                for j in range(3):
                    step = min(hm.dec(l[j]),hm.dec(v[j]))*D('1e-15')
                    a,b = [hm.dec(q) for q in l],[hm.dec(q) for q in l]
                    a[j]+=step
                    b[j]-=step
                    ga=hm.objective(D(T),D(P),[hm.dec(q) for q in z],a,card,kij)[1]
                    gb=hm.objective(D(T),D(P),[hm.dec(q) for q in z],b,card,kij)[1]
                    for i in range(3):
                        close((ga[i]-gb[i])/(2*step),H[i][j],'Hessian_finite_difference',D('1e-18'))
                for name, amounts in [('liquid',l),('vapor',v)]:
                    point=candidate[name]
                    q=[str(a/sum(amounts)) for a in amounts]
                    require(point['composition_exact']==q,'exact_phase_composition')
                    rp=hm.ref.state(T,P,q,card,kij)
                    require(len(point['roots'])==len(rp['roots']),'physical_root_coverage')
                    require(point['selected_index']==rp['selected_index'],'same_composition_minimum_root')
                    stable=[i for i,r in enumerate(rp['roots']) if r['mechanically_stable']]
                    branch_index=stable[0] if name=='liquid' else stable[-1]
                    require(candidate[name+'_root_index']==branch_index,'phase_branch_identity')
                    require(candidate[name+'_root_index']==rp['selected_index'],'endpoint_same_composition_admission')
                    for a,b in zip(point['roots'],rp['roots']):
                        require(a['mechanically_stable']==b['mechanically_stable'],'mechanical_root_classification')
                        for field in ['Z','v_m3_mol','g_res_over_RT','mixing_G_over_RT']:
                            close(a[field],b[field],'endpoint_'+field)
                        for c,d in zip(a['ln_phi'],b['ln_phi']):
                            close(c,d,'endpoint_ln_phi')
                x=[hm.dec(a/sum(l)) for a in l]
                y=[hm.dec(a/sum(v)) for a in v]
                require(max(abs(a-b) for a,b in zip(x,y))>D('1e-8'),'nontrivial_composition_contrast')
                require(V['Z']-L['Z']>D('1e-8'),'nontrivial_density_contrast')
                old=prior['states'][source['reference_state_id']]['point']
                oldG=D(old['roots'][old['selected_index']]['mixing_G_over_RT'])
                delta=G-oldG
                close(row['delta_G_from_prior_homogeneous_over_RT'],delta,'delta_G')
                best=D(source['finite_attempts'][source['best_finite_attempt_index']]['delta_G_over_RT_per_mol_feed'])
                require(delta<=best+D('1e-12'),'no_higher_than_finite_witness')
                expected_grid=study.grid(protocol,candidate)
                require([tuple(map(F,t['composition_exact'])) for t in row['diagnostic_trials']]==expected_grid,'diagnostic_grid_coverage')
                mu=L['mu']
                minimum=D('Infinity')
                for trial in row['diagnostic_trials']:
                    q=tuple(map(F,trial['composition_exact']))
                    identity=(T,P,key,q)
                    if identity not in cache:
                        cache[identity]=hm.ref.state(T,P,list(map(str,q)),card,kij)
                    rp=cache[identity]
                    require(len(trial['roots'])==len(rp['roots']),'grid_physical_root_coverage')
                    plane=sum((hm.dec(a)*b for a,b in zip(q,mu)),D(0))
                    for a,b in zip(trial['roots'],rp['roots']):
                        value=b['mixing_G_over_RT']-plane
                        close(a['Z'],b['Z'],'grid_Z')
                        require(a['mechanically_stable']==b['mechanically_stable'],'grid_mechanical_classification')
                        close(a['TPD_over_RT'],value,'common_plane_TPD')
                        if b['mechanically_stable']:
                            minimum=min(minimum,value)
                close(row['minimum_sampled_common_plane_TPD_over_RT'],minimum,'minimum_grid_TPD')
                status='STATIONARY_WITH_ADDITIONAL_GRID_INSTABILITY_WITNESS' if minimum < -D('1e-12') else 'TWO_PHASE_STATIONARY_FINITE_GRID_UNCERTIFIED'
                require(row['status']==status,'honest_grid_status')
                records.append({'id':case['id'],'independent_minimum':independent,'primary_amount_Hessian':H,
                                'positive_Cholesky_diagonal':[chol[i][i] for i in range(3)],
                                'delta_G_from_homogeneous_over_RT':delta,'minimum_sampled_TPD_over_RT':minimum,
                                'diagnostic_compositions':len(expected_grid),'status':status})
            except Exception as exc:
                require(False,'independent_failure:'+source['case']['id']+':'+type(exc).__name__+':'+str(exc))
        return {'status':'PASS' if not errors else 'FAIL','checks':count,'errors':errors,
                'maximum_scaled_gaps':maxima,'references':records,
                'independent_grid_states':len(cache),'global_phase_stability_certified':False,
                'empirical_validation':False,'control_authority':'none',
                'independence':'Distinct unknowns,seeds,volume roots,Helmholtz gradient/Hessian and Cholesky Gibbs descent;shared frozen EOS/mixing primitive disclosed.'}
