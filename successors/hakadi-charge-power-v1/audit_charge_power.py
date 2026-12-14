"""Read literal Git blobs and check recharge ledgers with exact quadrature."""

from bisect import bisect_right
import csv
from decimal import Decimal
from fractions import Fraction as Q
import gzip
from hashlib import sha1
from io import StringIO
from itertools import pairwise

from run_charge_power import HERE, HEADER, MS_PER_HOUR, POWER_TICKS, need


def source_phase(entry, selected):
    raw = gzip.decompress((HERE/"source"/(entry["name"]+".gz")).read_bytes())
    content = sha1(f"blob {len(raw)}\0".encode())
    content.update(raw)
    need(len(raw) == entry["bytes"] and content.hexdigest() == entry["pin"], "original published blob")
    reader = csv.DictReader(StringIO(raw.decode("ascii")),strict=True)
    need(reader.fieldnames == HEADER, "literal source fields")
    records = []
    for row,data in enumerate(reader,2):
        if all(data[k] == v for k,v in selected.items()):
            voltage = Decimal(data["voltage"])*10000
            current = Decimal(data["current"])*10000
            need(Decimal(int(voltage)) == voltage and Decimal(int(current)) == current and voltage > 0,
                 "literal voltage and signed current ticks")
            records.append((row,int(data["time"]),int(voltage),int(current)))
    return records


def check_curve(records, card, window, max_gap):
    rows,times,volts,amps = (list(col) for col in zip(*records,strict=True))
    need(rows == list(range(rows[0],rows[-1]+1)) and [rows[0],rows[-1]] == card["csv_rows_inclusive"]
         and len(times) == card["samples"] and [times[0],times[-1]] == card["observed_ms"], "complete literal recharge phase")
    pref = [0]
    low,high = map(Q,card["pointwise_power_W"])
    lower_at = upper_at = False
    input_charge = 0
    for (t,u),(a,b),(c,d) in zip(pairwise(times),pairwise(volts),pairwise(amps),strict=True):
        dt = u-t
        need(0 < dt <= max_gap, "strict native time without unsupported gaps")
        pref.append(pref[-1]+dt*(a*c+(a+b)*(c+d)+b*d))
        input_charge += (c+d)*dt
        probes = [a*c,b*d]
        dv,di = b-a,d-c
        if dv*di:
            root = -(Q(a,dv)+Q(c,di))/2
            if 0 < root < 1:
                probes.append((a+root*dv)*(c+root*di))
        need(low*POWER_TICKS <= min(probes) <= max(probes) <= high*POWER_TICKS, "all literal powers inside reported extrema")
        lower_at |= low*POWER_TICKS == min(probes)
        upper_at |= high*POWER_TICKS == max(probes)
    need(lower_at and upper_at and Q(pref[-1],6*POWER_TICKS*MS_PER_HOUR) == Q(card["signed_input_Wh"])
         and Q(input_charge,2*10000*MS_PER_HOUR) == Q(card["signed_input_Ah"]), "exact signed ledgers and attained extrema")

    def area(t):
        j = bisect_right(times,t)-1
        if t == times[j]:
            return pref[j]
        span = t-times[j]
        share = Q(span,times[j+1]-times[j])
        a,c = volts[j],amps[j]
        b,d = a+share*(volts[j+1]-a), c+share*(amps[j+1]-c)
        return pref[j]+span*(a*c+(a+b)*(c+d)+b*d)

    last = times[-1]-window
    starts = times[:bisect_right(times,last)]
    if starts[-1] != last:
        starts.append(last)
    winner = max((Q(area(t+window)-area(t),6*window*POWER_TICKS),-t) for t in starts)
    gap = max(b-a for a,b in pairwise(starts))
    need(len(starts) == card["window_starts_checked"] and -winner[1] == card["best_window_start_ms"]
         and gap == card["start_grid_max_gap_ms"] and starts[0] == times[0] and starts[-1] == last,
         "literal sweep covers the rolling-start interval")
    expected = [winner[0],min(high,winner[0]+(high-low)*Q(gap,2*window))]
    need(expected == list(map(Q,card["maximum_10s_charge_power_W"])), "continuous-window power enclosure")
    return len(times),len(starts)


def audit(plan, entries, result, marker):
    need(all(result[k] == v for k,v in marker.items()), "same charge-envelope result marker")
    samples = windows = 0
    for entry,card in zip(entries,result["recharges"],strict=True):
        need((card["file"],card["cell"],card["previous_discharge_label_C"]) == (entry["name"],entry["cell"],entry["label_rate_C"]),
             "all cell and discharge history labels retained")
        phase = source_phase(entry,plan["selection"])
        m,n = check_curve(phase,card,plan["window_ms"],plan["maximum_observed_gap_ms"])
        samples += m
        windows += n
    card = result["asynchronous_series_pair_upper"]
    need(card["cells"] == [1,2], "same two independently observed cells")
    for name,key in (("instantaneous_terminal_upper_W","pointwise_power_W"),("ten_second_terminal_upper_W","maximum_10s_charge_power_W")):
        upper = [max(Q(row[key][1]) for row in result["recharges"] if row["cell"] == cell) for cell in card["cells"]]
        need(Q(card[name]) == sum(upper), "generous independent-cell power sum")
    return {"status":"PASS","original_git_blobs_checked":len(entries),"charge_samples_checked":samples,"rolling_starts_checked":windows}
