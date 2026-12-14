"""Coupled charge-corner bounds and complete cutoff classification."""

from collections import Counter


MODES = ("independent","shared")
RELATIONS = ("CHARGE_REACH","VOLTAGE","BOTH_ORDERS","UNRESOLVED")


def corner(first,second,i,j,work_at):
    qa,ea = first(i)
    qb,eb = second(j)
    if qa>=qb:
        lo,hi = work_at(0,qb)
        return ea-eb,(ea+eb-2*hi,ea+eb-2*lo)
    lo,hi = work_at(1,qa)
    return ea-eb,(2*lo-ea-eb,2*hi-ea-eb)


def combine(lower,upper):
    a,lo = lower
    b,hi = upper
    return (a,b,*lo,*hi)


def read_flags(bounds):
    a,_,low_lo,low_hi,high_lo,high_hi = bounds
    return (a>0,low_lo>0,high_hi<0,low_hi<0,high_lo>0)


def verdict(flags):
    positive,charge,voltage,negative_witness,positive_witness = flags
    label = ("CHARGE_REACH" if charge else "VOLTAGE" if voltage else
             "BOTH_ORDERS" if negative_witness and positive_witness else "UNRESOLVED")
    return label,positive


def envelope(rows):
    return {"total_loss_Wh":[min(r[0] for r in rows),max(r[1] for r in rows)],
            "minimum_dominance_Wh":[min(r[2] for r in rows),min(r[3] for r in rows)],
            "maximum_dominance_Wh":[max(r[4] for r in rows),max(r[5] for r in rows)]}


def prefix_counts(records):
    rows = [(0,0,0,0,0)]
    for record in records:
        rows.append(tuple(a+flag for a,flag in zip(rows[-1],read_flags(record),strict=True)))
    return rows


def shared_verdict(prefix,first,past):
    a,b,c,d,e = (high-low for low,high in zip(prefix[first],prefix[past],strict=True))
    size = past-first
    return verdict((a==size,b==size,c==size,d>0,e>0))


def compact(start,states):
    """The last state is a singleton at the domain's right endpoint."""
    rows = []
    for tick,quote in enumerate(states[:-1],start):
        if rows and list(quote)==rows[-1][2:]:
            rows[-1][1] = tick+1
        else:
            rows.append([tick,tick+1,*quote])
    counts = Counter()
    for lo,hi,label,positive in rows:
        counts[label] += hi-lo
        counts["POSITIVE_TOTAL_LOSS"] += (hi-lo)*positive
    return {"left_closed_right_open":rows,"upper_endpoint":list(states[-1]),
            "tick_counts":{key:counts[key] for key in (*RELATIONS,"POSITIVE_TOTAL_LOSS")}}
