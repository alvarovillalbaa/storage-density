"""Compare a Decimal recurrence and direct fit checks against the float study."""

from decimal import Decimal as D, localcontext

from source import need, read_records


def number(x):
    return D.from_float(x) if type(x) is float else D(x)


def moments(record,tau):
    times,currents,observed = [list(map(number,v)) for v in (record.time,record.current,record.temperature)]
    a = number(record.ambient)
    cooled = observed[0]-a
    injection = aa = ab = bb = D(0)
    for j in range(1,len(times)):
        elapsed = times[j]-times[j-1]
        decay = D(1) if tau is None else D(tau)/(D(tau)+elapsed)
        cooled *= decay
        injection = decay*injection+decay*elapsed*currents[j-1]**2
        value = observed[j]-a-cooled
        aa += injection**2
        ab += value*injection
        bb += value**2
    denominator = len(times)-1
    return aa/denominator,ab/denominator,bb/denominator


def verify_arm(rows, tau, beta, report, close):
    total = D(0)
    greatest = D(0)
    points = 0
    for row,actual in zip(rows,report['records'],strict=True):
        observed = list(map(number,row.temperature))
        time = list(map(number,row.time))
        ambient = number(row.ambient)
        temperature = observed[0]
        squared = peak = D(0)
        length = len(time)-1
        for k in range(length):
            step = time[k+1]-time[k]
            if beta is not None:
                heat = beta*number(row.current[k])**2
                denom = D(1) if tau is None else D(1)+step/D(tau)
                temperature = ambient + (temperature-ambient+step*heat)/denom
            residual = temperature-observed[k+1]
            squared += residual**2
            peak = max(peak,abs(residual))
        error = squared/length
        need((actual['operation'],actual['nonanchor_count'])==(row.operation,length),'exact record and score coverage')
        close(actual['MSE_K2'],error)
        close(actual['maximum_abs_K'],peak)
        close(actual['final_signed_K'],residual)
        total += error
        greatest = max(greatest,peak)
        points += length
    close(report['macro_RMSE_K'],(total/len(rows)).sqrt())
    close(report['maximum_abs_K'],greatest)
    return points


def audit(p,result):
    data,identities = read_records(p,independent=True)
    need(identities==result['source_identity'],'independent read of every temperature and current')
    tolerance = D(p['arithmetic_tolerance'])

    def close(primary, witness):
        need(abs(number(primary)-witness)<=tolerance*(1+abs(witness)),
             'independent Decimal metric or fit agreement')

    with localcontext() as ctx:
        ctx.prec = 56
        taus = [None,*p['tau_candidates_s']]
        packets = {cell:{tau:[moments(r,tau) for r in rows] for tau in taus}
                   for cell,rows in data.items()}
        scores = fitted = 0
        seen = set()
        for role in result['results']:
            cell,group,context = (role[k] for k in ('target_cell','target_group','calibration_context'))
            need((cell,context) not in seen and group==identities[cell]['group'] and
                 context in ('within_condition','cross_condition'),'one fit in each context')
            matching = context=='within_condition'
            donors = [label for label in data if label!=cell and
                      (identities[label]['group']==group)==matching]
            need(role['training_cells']==donors and len(donors)==(3 if matching else 4),
                 'exact withheld cell and donor group')
            seen.add((cell,context))
            independents = {}
            for tau,card in zip(taus,role['candidate_fits'],strict=True):
                need(card['tau_s']==tau,'identical tau candidates')
                terms = [r for donor in donors for r in packets[donor][tau]]
                aa,ab,bb = [sum(x) for x in zip(*terms,strict=True)]
                beta = max(D(0),ab/aa) if aa else D(0)
                error = max(D(0),(bb+beta*(aa*beta-2*ab))/len(terms))
                close(card['beta_K_per_A2_s'],beta)
                close(card['training_macro_MSE_K2'],error)
                independents[tau] = beta,error
                fitted += 1
            finite = min(taus[1:],key=lambda key:(independents[key][1],key))
            need(finite==role['selected_tau_s'],'independently selected finite candidate')
            cards = role['evaluation']
            need(cards.keys()=={'persistence','heating_only','heating_and_loss'},'complete primary matrix')
            scores += verify_arm(data[cell],None,None,cards['persistence'],close)
            scores += verify_arm(data[cell],None,independents[None][0],cards['heating_only'],close)
            scores += verify_arm(data[cell],finite,independents[finite][0],cards['heating_and_loss'],close)
        records = sum(len(rows) for rows in data.values())
        samples = sum(len(r.time) for rows in data.values() for r in rows)
        counts = {'cells':len(data),'source_discharges':records,'recorded_samples':samples,
                  'calibration_roles':len(seen),'scored_model_roles':len(seen)*3,
                  'forecast_comparisons':scores}
        need(len(seen)==2*len(data) and scores==6*(samples-records) and counts==result['counts'],
             'independent denominator closure')
    return {'status':'PASS','freeze_sha256':result['freeze_sha256'],'counts':counts,
            'decimal_fit_candidates_checked':fitted,'decimal_predictions_checked':scores}
