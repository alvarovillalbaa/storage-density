"""Reconstruct charge-domain histories by clipping individual voltage segments."""

from fractions import Fraction as Q
from functools import cache
from itertools import pairwise

from audit import Slice
from audit_series import check
from run_series import require


def clipped_components(trace, level, strict):
    samples = trace.samples
    threshold = level*10000
    component = None

    def at(x):
        i = int(x)
        if x == i:
            return trace.prefix(i)[0], Q(samples[i][0]-samples[0][0],1000)
        t0,t1 = samples[i][0],samples[i+1][0]
        f = x-i
        return trace.partial(i,f)[0], (t0-samples[0][0]+f*(t1-t0))/1000

    for i, (a,b) in enumerate(pairwise(samples)):
        vl,vr = a[1],b[1]
        p,q = (vl<threshold,vr<threshold) if strict else (vl<=threshold,vr<=threshold)
        if not (p or q):
            continue
        cross = (threshold-vl)/(vr-vl) if p!=q else None
        start,stop = i+(0 if p else cross), i+(1 if q else cross)
        if component is not None and component[1]==start and (not strict or component[2] or p):
            component = (component[0],stop,q)
        else:
            if component is not None:
                yield at(component[0]),at(component[1])
            component = (start,stop,q)
    if component is not None:
        yield at(component[0]),at(component[1])


def windows(trace, level, strict, cap):
    out = []
    largest = Q(-1)
    for (a,start),(b,end) in clipped_components(trace,level,strict):
        live = b-a
        if live > largest:
            out.append((a,b,start,end))
            largest = live
        if largest > cap:
            break
    require(largest > cap and out, "record interval longer than the entire persistence range")
    return out


def starts(histories, increment, include):
    values = []
    for h in histories:
        j = next(i for i,(l,r,_,_) in enumerate(h) if increment < r-l or include and increment==r-l)
        values.append(h[j][0])
    return values


def from_prefix(offsets, extra, max_shift, traced):
    cases = []
    for i in (0,1):
        shifted = offsets[i]+extra-max_shift
        plain = offsets[1-i]+extra
        stop = min(shifted,plain)
        at_open = traced[i](max_shift)
        at_first = traced[i](max_shift+stop)
        at_second = traced[1-i](stop)
        cases.append((at_first[0]+at_second[0]-at_open[1],at_first[1]+at_second[1]-at_open[0]))
    return min(r[0] for r in cases),min(r[1] for r in cases)


def audit(context,marker,saved):
    plan,model,req,series,samples,prior,_ = context
    require(all(saved[k]==v for k,v in marker.items())
            and saved["power_model"]=="separate evidence required"
            and set(saved["rates"])==set(prior["rates"]),"same frozen outcome and evidence boundary")
    cap = Q(plan["maximum_persistence_equivalent_s"])
    shift = Q(model["maximum_initial_advance_mAh"],1000)
    tick = Q(1,10**9)
    counts = {"work_probes":0,"branch_cells":0,"source_record_windows":0,"inherited_zero_dwell":0,"target_certificates":0}
    for rate,out in saved["rates"].items():
        src = prior["rates"][rate]
        cutoff = Q(src["candidate_effective_cutoff_V"])
        q, = [r for r in req["queries"] if r["rate"]==rate and r["stock_role"]=="witnessed"]
        factor = (1-Q(src["maximum_common_derating_supremum"]))*Q(req["discharge_efficiency"])*q["strings"]
        target = Q(q["required_AC_Wh"])/factor
        pair = [samples[rate,cell] for cell in (1,2)]
        current = Q(min(i for xs in pair for _,_,i in xs),10000)
        require(current==Q(series["rates"][rate]["reference_shared_current_A"])==Q(out["reference_shared_current_A"])
                and cutoff==Q(out["effective_cutoff_V"]) and Q(src["nominal_cutoff_V"])==Q(out["nominal_cutoff_V"])
                and factor==Q(out["fixed_work_conversion_factor"])
                and target==Q(out["target_work_Wh_per_pair"]),"same calibrated calculation factors")
        amp = current/3600
        traces = list(map(Slice,pair))
        traced = [cache(t.at_charge) for t in traces]
        windows_by_arm = {}
        for side,strict in (("at_cutoff",False),("left_voltage_limit",True)):
            history = [windows(t,cutoff,strict,amp*cap) for t in traces]
            windows_by_arm[side] = history
            for h,got in zip(history,out["record_windows"][side],strict=True):
                require([tuple(Q(r[k]) for k in ("start_Ah","end_Ah","elapsed_start_s","elapsed_end_s")) for r in got]==h
                        and h[0][0]>shift,"native component endpoints and ordering")
                counts["source_record_windows"]+=len(h)
        closed = windows_by_arm["at_cutoff"]
        left = windows_by_arm["left_voltage_limit"]
        gaps = [t.voltages((0,shift))[0]-t.voltages((w[0][0],t.prefix(len(t.samples)-1)[0]))[1]
                for t,w in zip(traces,reversed(closed))]
        require(min(gaps)>0 and gaps==list(map(Q,out["opening_derivative_margins_V"])),"global charge-advance certificate")

        breaks = [Q(0),cap]
        for history in closed+left:
            breaks.extend((b-a)/amp for a,b,_,_ in history if b-a<=amp*cap)
        points = sorted(set(breaks))
        pieces = []
        for i,t in enumerate(points):
            pieces.append(("point",t,t))
            if i+1<len(points):
                pieces.append(("open_interval",t,points[i+1]))
        for (kind,a,b),row in zip(pieces,out["branches"],strict=True):
            s = (a+b)*amp/2
            require(kind==row["kind"] and [a,b]==list(map(Q,row["range_equivalent_s"]))
                    and starts(closed,s,True)==list(map(Q,row["at_cutoff_start_Ah"]))
                    and starts(left,s,False)==list(map(Q,row["left_voltage_start_Ah"])),"exact point and open-interval partition")
            counts["branch_cells"]+=1

        def proof_band(h,t,include,encoded):
            shift_q = t*amp
            selected = starts(h,shift_q,include)
            literal = from_prefix(selected,shift_q,shift,traced)
            check(encoded,literal,tick)
            return selected

        for ms,row in zip(plan["report_equivalent_ms"],out["selected_work_probes"],strict=True):
            require(row["equivalent_ms"]==ms,"complete reporting schedule")
            t = Q(ms,1000)
            for arm,include in (("at_cutoff",True),("left_voltage_limit",False)):
                observed = row[arm]
                band = observed["terminal_work_nWh"]
                select = proof_band(windows_by_arm[arm],t,include,band)
                require([q+t*amp for q in select]==list(map(Q,observed["cell_stop_Ah"]))
                        and [w*factor*tick for w in band]==list(map(Q,observed["converted_work_band_Wh"])),
                        "time-to-charge and conversion identity")
                counts["work_probes"]+=1
                if ms==0:
                    old = src["equal" if include else "left_limit"]
                    require(band==old["terminal_work_nWh"] and observed["cell_stop_Ah"]==old["contact_charge_Ah"],
                            "zero-persistence control reproduced")
                    counts["inherited_zero_dwell"]+=1
        transition = out["target_dwell"]
        status = transition["status"]
        if status=="unattained_jump_infimum":
            t = Q(transition["infimum_equivalent_s"])
            now, after = (transition[k] for k in ("work_at_infimum_nWh","work_right_limit_nWh"))
            require(t in points[:-1],"reported jump at an observed interval expiry")
            proof_band(closed,t,True,now)
            proof_band(closed,t,False,after)
            require(now[1]*tick<target<after[0]*tick,"strict stock crossing at the right persistence limit")
        elif status=="bracketed":
            low,high = map(Q,transition["infimum_bracket_equivalent_s"])
            a,b = (transition[k] for k in ("work_at_lower_nWh","work_at_upper_nWh"))
            require(0<=low<high<=cap,"ordered target enclosure")
            proof_band(closed,low,True,a)
            proof_band(closed,high,True,b)
            require(a[1]*tick<target<=b[0]*tick,"stock infimum remains enclosed")
        else:
            require(Q(transition["maximum_equivalent_s"])==cap,"registered maximum")
            band = transition["maximum_work_nWh"]
            proof_band(closed,cap,True,band)
            require(status=="excluded_through_maximum" and band[1]*tick<target
                    or status=="unresolved_at_maximum" and band[0]*tick<target<=band[1]*tick,
                    "stock classification at the maximum")
        counts["target_certificates"]+=1
    return {"status":"PASS",**counts,"raw_samples":sum(map(len,samples.values()))}
