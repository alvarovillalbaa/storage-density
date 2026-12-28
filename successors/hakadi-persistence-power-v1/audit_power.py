"""Verify traced electricity and minimax bounds independently."""

from bisect import bisect_left, bisect_right
from fractions import Fraction as Q
from functools import cache
from itertools import accumulate, pairwise

from audit import AH, Slice
from audit_persistence import from_prefix
from audit_series import check
from run_series import require

NANO = Q(1,10**9)


class LiteralTrace:
    def __init__(self,samples):
        self.slice = Slice(samples)
        self.samples = samples
        self.prefix_work = cache(self.slice.at_charge)
        self.low_knots = list(accumulate((v for _,v,_ in samples),min))

    def stop(self,level,increment):
        numerator,denominator = (level*10000).as_integer_ratio()
        start = None
        for i, (a,b) in enumerate(pairwise(self.samples)):
            u,v = a[1]*denominator-numerator,b[1]*denominator-numerator
            if u>0 and v>0:
                continue
            if start is None:
                t = Q(0) if u<=0 else Q(u,u-v)
                start = self.slice.partial(i,t)[0]
            t = Q(1) if v<=0 else Q(u,u-v)
            end = self.slice.partial(i,t)[0]
            if end-start>=increment:
                return start+increment
            if v>0:
                start = None
        raise ValueError("unobserved literal persistence stop")

    def voltage(self,x):
        source = self.slice
        j = bisect_left(source.charge,x*AH)
        require(0<=j<len(source.charge) and x>=0,"inside native sample support")
        if source.charge[j]==x*AH:
            return (Q(self.samples[j][1],10000),)*2
        a,b = [self.samples[i][1] for i in (j-1,j)]
        left,right = Q(0),Q(1)
        for _ in range(60):
            midpoint = (left+right)/2
            y,_ = source.partial(j-1,midpoint)
            if y<=x:
                left=midpoint
            else:
                right=midpoint
        return tuple(sorted((a+(b-a)*t)/10000 for t in (left,right)))

    def lower(self,q):
        j = bisect_right(self.slice.charge,q*AH)-1
        return min(Q(self.low_knots[j],10000),self.voltage(q)[0])


def verify_fit(fit,query,request,limits,steps):
    a,b = map(Q,request["cutoff_domain_V"])
    p = Q(request["AC_discharge_W"])
    w = Q(query["required_AC_Wh"])
    factor = Q(request["discharge_efficiency"])*query["strings"]*NANO

    def requirements(c):
        power,stock = (limits[c][k] for k in ("terminal_power_nW","terminal_work_nWh"))
        return [(p/(power[1]*factor),p/(power[0]*factor)),(w/(stock[1]*factor),w/(stock[0]*factor))]

    require(fit["query"]==query and [a,b]==list(map(Q,fit["initial_nominal_V"])),"same requested count and domain")
    outcome = fit["probes_and_binding_constraints"]
    require(0<len(outcome)<=steps,"registered voltage search budget")
    visited = {a,b}
    for i, (cut,kind) in enumerate(outcome):
        c = Q(cut)
        require(c==(a+b)/2,"exact bracket midpoint")
        visited.add(c)
        power,work = requirements(c)
        if kind=="power":
            require(power[0]>work[1],"exclusion towards lower voltages")
            a=c
        elif kind=="work":
            require(work[0]>power[1],"exclusion towards higher voltages")
            b=c
        else:
            require(kind=="overlap" and i==len(outcome)-1 and power[0]<=work[1] and work[0]<=power[1],
                    "actual binding-constraint overlap")
    require(len(outcome)==steps or outcome[-1][1]=="overlap","no early search truncation")
    low = max(requirements(b)[0][0],requirements(a)[1][0])
    best = Q(fit["witness_nominal_V"])
    upper = min(max(p[1],w[1]) for c in visited for p,w in [requirements(c)])
    require(best in visited and upper==max(x[1] for x in requirements(best)),"attaining evaluated upper witness")
    require([a,b]==list(map(Q,fit["cutoff_bracket_V"]))
            and [low,upper]==list(map(Q,fit["required_retained_fraction"]))
            and [1-upper,1-low]==list(map(Q,fit["common_derating_supremum_fraction"])),"minimax resource bounds")


def audit(context,marker,saved):
    plan,model,req,series,samples,prior,_ = context
    require(all(saved[k]==v for k,v in marker.items()) and saved["request_sha256"],
            "same frozen outcome and request")
    require(saved["units"]==plan["units"] and set(saved["rates"])==set(prior["rates"]),"same units and rates")
    shift = Q(model["maximum_initial_advance_mAh"],1000)
    padding = Q(model["cutoff_offset_halfwidth_mV"],1000)
    top = Q(req["cutoff_domain_V"][1])
    reports = {"power_and_work_probes_checked":0,"minimax_brackets_checked":0,"inherited_cutoff_comparisons":0,
               "power_band_max_width_nW":0,"power_band_above_two_nW":0}
    for rate,result in saved["rates"].items():
        old = prior["rates"][rate]
        raw = [samples[rate,cell] for cell in (1,2)]
        traces = list(map(LiteralTrace,raw))
        work = [t.prefix_work for t in traces]
        current = Q(min(i for r in raw for _,_,i in r),10000)
        require(current==Q(series["rates"][rate]["reference_shared_current_A"])==Q(result["reference_shared_current_A"])
                and Q(result["conversion_efficiency"])==Q(req["discharge_efficiency"]),"same rate, current and conversion")
        reach = [t.stop(top+padding,Q(0)) for t in traces]
        gaps = [t.slice.voltages((0,shift))[0]-t.slice.voltages((q,t.slice.prefix(len(t.samples)-1)[0]))[1]
                for t,q in zip(traces,reversed(reach))]
        require(min(reach)>shift and min(gaps)>0 and gaps==list(map(Q,result["opening_derivative_margins_V"])),
                "global maximum-advance work certificate from native trace")
        for ms,row in zip(plan["persistence_equivalent_ms"],result["durations"],strict=True):
            require(row["equivalent_ms"]==ms,"complete persistence roster")
            increment = ms*current/3600000
            probes = {Q(r["nominal_cutoff_V"]):r for r in row["cutoff_probes"]}
            require(len(probes)==len(row["cutoff_probes"]),"unique voltage probes")
            for c,probe in probes.items():
                early = [t.stop(c+padding,increment) for t in traces]
                late = [t.stop(c-padding,increment) for t in traces]
                require(early==list(map(Q,probe["work_stop_Ah"]))
                        and late==list(map(Q,probe["power_stop_Ah"])),"literal clipped persistence stops")
                check(probe["terminal_work_nWh"],from_prefix(early,Q(0),shift,work),NANO)
                x,y = q = list(map(Q,probe["power_witness_Ah"]))
                require(0<=x<=late[0] and 0<=y<=late[1] and abs(x-y)<=shift,"joint power witness lies in the admissible strip")
                lower = current*sum(t.lower(a) for t,a in zip(traces,late))
                upper = current*sum(t.voltage(a)[1] for t,a in zip(traces,q))
                lo,hi = probe["terminal_power_nW"]
                require(0<lo<=hi and lo*NANO<=lower<=upper<=hi*NANO,"independent voltage floor and attainable upper bound")
                reports["power_band_max_width_nW"] = max(reports["power_band_max_width_nW"],hi-lo)
                reports["power_band_above_two_nW"] += (hi-lo)>2
                reports["power_and_work_probes_checked"]+=1
            for query,fit in zip((q for q in req["queries"] if q["rate"]==rate),row["fits"],strict=True):
                verify_fit(fit,query,req,probes,plan["voltage_search_steps"])
                reports["minimax_brackets_checked"]+=1
            inherited = row["inherited_cutoff_comparison"]
            require(Q(inherited["nominal_cutoff_V"])==Q(old["nominal_cutoff_V"]),"same inherited critical nominal cutoff")
            probe = probes[Q(old["nominal_cutoff_V"])]
            reference, = [r for r in old["selected_work_probes"] if r["equivalent_ms"]==ms]
            require(reference["at_cutoff"]["terminal_work_nWh"]==probe["terminal_work_nWh"],"same energy at the fixed cutoff")
            scale = NANO*Q(old["fixed_work_conversion_factor"])
            for k,field in (("AC_power_W","terminal_power_nW"),("AC_work_Wh","terminal_work_nWh")):
                require(list(map(Q,inherited[k]))==[scale*x for x in probe[field]],"inherited conversion")
            reports["inherited_cutoff_comparisons"]+=1
    return {"status":"PASS",**reports,"raw_samples":sum(map(len,samples.values()))}
