"""Exact finite-grid certificates and robust transfer to true exponential modes."""
from decimal import Decimal,localcontext
from fractions import Fraction as Q
import record
from simplex import Tableau

def coefficients(times,taus,bits):
    scale=2**bits; rows=[]
    with localcontext() as ctx:
        ctx.prec=50
        for t in times:
            row=[]
            for tau in taus:
                x=t/tau
                if x>=64: value=0
                else:
                    exponent=-(Decimal(x.numerator)/Decimal(x.denominator))
                    value=int(exponent.exp()*scale)
                row.append(value)
            rows.append(row)
    return rows

def solve_exact(matrix,rhs):
    n=len(rhs); a=[list(map(Q,row))+[Q(b)] for row,b in zip(matrix,rhs,strict=True)]
    if not n or any(len(row)!=n+1 for row in a): raise ValueError('square system')
    for j in range(n):
        pivot=next((i for i in range(j,n) if a[i][j]),None)
        if pivot is None: raise ValueError('singular seed basis')
        a[j],a[pivot]=a[pivot],a[j]; divisor=a[j][j]; a[j]=[v/divisor for v in a[j]]
        for i in range(n):
            if i!=j:
                factor=a[i][j]; a[i]=[x-factor*y for x,y in zip(a[i],a[j],strict=True)]
    return [row[-1] for row in a]

def fit(basis,values,shape_lower,p,embedded=None):
    scale=2**p['basis_bits']; k=len(basis[0]); nvar=k+3; anchor=values[-1]
    z=[[Q(v,scale) for v in row] for row in basis]; A=[]; b=[]
    for row,y in zip(z,values,strict=True):
        relative=(y-anchor)*1000
        A+=[[Q(1),Q(-1),*row,Q(-1)],[Q(-1),Q(1),*[-v for v in row],Q(-1)]]; b+=[relative,-relative]
    objective=[Q(0)]*(nvar-1)+[Q(-1)]
    seed=Tableau(A,b,objective); x,active,variables=seed.solve()
    amplitudes=[max(Q(0),Q(round(v*2**40),2**40)/1000) for v in x[2:-1]]
    offset=Q(round((x[0]-x[1])*2**40),2**40)/1000
    eps=Q(p['coefficient_absolute_error_bound']); gamma=Q(p['dual_mixing_fraction'])
    def primal(a,o):
        grid=max(abs(anchor+o+sum(v*w for v,w in zip(a,row,strict=True))-y) for row,y in zip(z,values,strict=True))
        return grid+eps*sum(a),grid
    upper,grid_error=primal(amplitudes,offset); primal_origin='LP_SEED_ROUNDED'
    if embedded is not None:
        a,o=embedded; candidate,grid=primal(a,o)
        if candidate<upper: amplitudes,offset,upper,grid_error,primal_origin=a,o,candidate,grid,'EMBEDDED_COARSE_PRIMAL'
    q={}; dual_status='EXACT_GRID_DUAL'; reason=None
    try:
        if len(active)!=len(variables): raise ValueError('basis cardinality')
        lam=solve_exact([[A[j][v] for j in active] for v in variables],[objective[v] for v in variables])
        if min(lam)<0: raise ValueError('negative dual multiplier')
        for v in range(nvar):
            if sum(A[j][v]*weight for j,weight in zip(active,lam,strict=True))<objective[v]: raise ValueError('dual column')
        for j,weight in zip(active,lam,strict=True): q[j//2]=q.get(j//2,Q(0))+(weight if j%2 else -weight)
        q={i:v for i,v in q.items() if v}
        if sum(q.values()) or sum(map(abs,q.values()))>1: raise ValueError('dual normalization')
        if any(sum(weight*z[i][j] for i,weight in q.items())>0 for j in range(k)): raise ValueError('grid moment')
    except ValueError as error:
        q={}; dual_status='SHAPE_LOWER_FALLBACK'; reason=str(error)
    mixed={i:(1-gamma)*v for i,v in q.items()}; mixed[0]=mixed.get(0,Q(0))-gamma/2
    last=len(values)-1; mixed[last]=mixed.get(last,Q(0))+gamma/2
    norm=sum(map(abs,mixed.values())); moments=[sum(v*z[i][j] for i,v in mixed.items())+eps*norm for j in range(k)]
    if any(v>0 for v in moments): raise ValueError('robust true-exponential dual margin')
    dual=sum(v*values[i] for i,v in mixed.items()); lower=max(Q(0),shape_lower,dual)
    if lower>upper: raise ValueError('primal/dual contradiction')
    gap=upper-lower
    return {'amplitudes_V':amplitudes,'offset_relative_to_last_oriented_V':offset,'anchor_last_oriented_V':anchor,
        'grid_primal_error_V':grid_error,'coefficient_transfer_allowance_V':eps*sum(amplitudes),
        'minimum_uniform_error_bounds_V':[lower,upper],'enclosure_status':'RESOLVED_AT_REGISTERED_GAP' if gap<=Q(p['maximum_optimum_gap_V']) else 'NUMERICAL_GAP_OPEN',
        'gap_V':gap,'primal_origin':primal_origin,'seed_pivots':seed.pivots,'dual_seed_status':dual_status,'dual_fallback_reason':reason,
        'grid_dual_weights':[[i,v] for i,v in sorted(q.items())],'robust_dual_weights':[[i,v] for i,v in sorted(mixed.items()) if v],
        'robust_dual_moment_upper_bounds':moments,'robust_dual_objective_lower_V':dual,'accepted_shape_lower_V':shape_lower}
