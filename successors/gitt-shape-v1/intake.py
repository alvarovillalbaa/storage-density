"""Read accepted hex-value table in place;no pickle,notebook or source decode."""
import csv
from fractions import Fraction as Q
import gzip
import hashlib
from math import lcm
import record

def read(p):
    by={label:[] for label in p['source_labels_minutes']};raw_path=record.OWNER/p['sources']['source_table']['path'];raw=gzip.decompress(raw_path.read_bytes())
    if len(raw)>33554432:raise ValueError('source table cap')
    parent=record.load(record.OWNER/p['sources']['producer']['path'])
    if hashlib.sha256(raw).hexdigest()!=parent['source_hex_CSV_sha256']:raise ValueError('producer table digest')
    for row in csv.DictReader(raw.decode().splitlines()):
        label=int(row['rest_label_minutes']);index=int(row['source_row']);out=by[label]
        if index!=len(out):raise ValueError('source row order')
        values=[Q(float.fromhex(row[n])) for n in ['time_s_hex','current_A_hex','voltage_V_hex']]
        out.append(values)
    traces=[];runs=[]
    for label,expected in zip(p['source_labels_minutes'],p['expected_rows'],strict=True):
        rows=by[label]
        if len(rows)!=expected or any(a[0]>=b[0] for a,b in zip(rows,rows[1:])):raise ValueError('complete increasing source trace')
        scale=10000
        for r in rows:scale=lcm(scale,r[2].denominator)
        if any((Q(e)*scale).denominator!=1 for e in p['uniform_voltage_error_budgets_V']):raise ValueError('exact allowance normalization')
        source_runs=[];start=None
        for i,r in enumerate(rows):
            rest=abs(r[1])<=Q(1,100)
            if rest and start is None:start=i
            if start is not None and (not rest or i==len(rows)-1):
                end=i-1 if not rest else i
                if end<=start:raise ValueError('at least two rest samples required')
                source_runs.append((start,end));start=None
        accepted=[w for w in parent['windows'] if w['rest_label_minutes']==label and w['requested_after_first_rest_s']==0]
        if source_runs!=[(w['first_rest_index'],w['last_rest_index']) for w in accepted] or len(source_runs)!=p['expected_rest_runs_per_trace']:raise ValueError('complete producer rest boundaries')
        rest_indices=[i for a,b in source_runs for i in range(a,b+1)]
        traces.append({'rest_label_minutes':label,'source_rows':len(rows),'rest_runs':len(source_runs),'rest_samples':len(rest_indices),'nonrest_samples':len(rows)-len(rest_indices),'nonzero_recorded_rest_current_samples':sum(rows[i][1]!=0 for i in rest_indices),'maximum_absolute_recorded_rest_current_A':str(max(abs(rows[i][1]) for i in rest_indices)),'integer_voltage_scale_per_V':scale})
        for a,b in source_runs:runs.append({'run_id':len(runs),'rest_label_minutes':label,'first_source_index':a,'last_source_index':b,'times':[r[0] for r in rows[a:b+1]],'voltages':[r[2] for r in rows[a:b+1]],'scale':scale})
    if sum(t['source_rows'] for t in traces)!=p['source_rows']:raise ValueError('complete source row denominator')
    return traces,runs
