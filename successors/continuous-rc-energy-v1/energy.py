"""Analytic Taylor-polynomial work integral of the fixed passive voltage proxy."""

import math


DEGREE = 20
TRANSFERS = ('source_Wh','terminal_Wh','ohmic_Wh','rc_resistor_Wh','rc_port_Wh','storage_change_Wh')


def product(a, b):
    return [math.fsum(a[j]*b[n-j] for j in range(len(a)) if 0 <= n-j < len(b))
            for n in range(len(a)+len(b)-1)]


def integral(a):
    return math.fsum(v/(j+1) for j,v in enumerate(a))


def primitive(q, v0, initial_i, a1, a2, r0):
    return math.fsum([(v0+r0*initial_i)*q, a1*q*q/2, a2*q*q*q/3])


def voltage(q, z, i, v0, initial_i, a1, a2, r0, rp):
    return math.fsum([v0, r0*(initial_i-i), a1*q, a2*q*q, -rp*z])


def substep(q, z, i0, i1, h, v0, initial_i, a1, a2, r0, rp, tau):
    d = i1-i0
    current = [i0,d]
    charge = [q,h*i0/3600,h*d/7200]
    q1 = math.fsum([q,h*(i0+i1)/7200])
    squared = product(charge,charge)
    source = [a2*v for v in squared]
    for j,v in enumerate(charge):
        source[j] = math.fsum([source[j],a1*v])
    source[0] = math.fsum([source[0],v0,r0*initial_i])
    state, tail = [0.], 0.
    if rp:
        k = h/tau
        state = [z,k*(i0-z)]
        state.append(k*(d-state[1])/2)
        for n in range(3,DEGREE+1):
            state.append(-k*state[-1]/n)
        tail = 2*abs(state[2])*k**19/(math.factorial(21)*(1-k/22))
    z1 = math.fsum(state)
    terminal = source+[0.]*(max(len(source),len(state))-len(source))
    for j,v in enumerate(current):
        terminal[j] = math.fsum([terminal[j],-r0*v])
    for j,v in enumerate(state):
        terminal[j] = math.fsum([terminal[j],-rp*v])
    scale = h/3600
    result = {'q':q1,'z':z1,'source_Wh':scale*integral(product(source,current)),
              'terminal_Wh':scale*integral(product(terminal,current)),
              'ohmic_Wh':r0*scale*integral(product(current,current)),
              'rc_resistor_Wh':rp*scale*integral(product(state,state)),
              'rc_port_Wh':rp*scale*integral(product(state,current)),
              'storage_change_Wh':0. if not rp else tau*rp*(z1-z)*(z1+z)/7200,
              'local_state_Taylor_tail_estimate':tail}
    return result


def interval(*, q, z, i0, i1, h, v0, initial_i, a1, a2, r0, rp, tau):
    values=(q,z,i0,i1,h,v0,initial_i,a1,a2,r0,rp)
    if not all(math.isfinite(x) for x in values) or h <= 0 or min(r0,rp)<0:
        raise ValueError('finite states, positive duration and nonnegative resistances required')
    if rp and (tau is None or not math.isfinite(tau) or tau<=0):
        raise ValueError('positive finite branch time constant required')
    if not rp and z != 0:
        raise ValueError('branchless model requires zero branch state')
    count=1 if not rp else math.ceil(h/tau/.25)
    if count>4096 or count<1:
        raise ValueError('subdivision resource budget exceeded')
    start=q
    pieces=[]
    for j in range(count):
        left=i0 if j==0 else i0+(i1-i0)*j/count
        right=i1 if j==count-1 else i0+(i1-i0)*(j+1)/count
        piece=substep(q,z,left,right,h/count,v0,initial_i,a1,a2,r0,rp,tau)
        q,z=piece['q'],piece['z'];pieces.append(piece)
    result={key:math.fsum(p[key] for p in pieces) for key in TRANSFERS}
    result.update(q=q,z=z,substeps=count,
                  local_state_Taylor_tail_estimate=max(p['local_state_Taylor_tail_estimate'] for p in pieces),
                  source_primitive_Wh=primitive(q,v0,initial_i,a1,a2,r0)-primitive(start,v0,initial_i,a1,a2,r0))
    result['balance_Wh']=math.fsum([result['source_Wh'],-result['terminal_Wh'],-result['ohmic_Wh'],
                                   -result['rc_resistor_Wh'],-result['storage_change_Wh']])
    if not all(math.isfinite(value) for value in result.values()):
        raise ValueError('nonfinite numerical result')
    return result
