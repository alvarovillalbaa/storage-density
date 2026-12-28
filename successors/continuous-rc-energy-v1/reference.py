"""Independent closed-exponential Decimal circuit integrals; no primary import."""

from decimal import Decimal as D, localcontext


def binary(value):
    return D.from_float(float(value))


def source_primitive(q, v0, initial_i, a1, a2, r0):
    return (v0+r0*initial_i)*q + a1*q*q/2 + a2*q*q*q/3


def step(q, z, i0, i1, h, v0, initial_i, a1, a2, r0, rp, tau):
    d=i1-i0
    q1=q+h*(i0+i1)/7200
    current2=i0*i0+i0*d+d*d/3
    source=source_primitive(q1,v0,initial_i,a1,a2,r0)-source_primitive(q,v0,initial_i,a1,a2,r0)
    zi=zz=D(0)
    z1=D(0)
    if rp:
        k=h/tau
        exponential=(-k).exp()
        e0=(1-exponential)/k
        e1=(1-(1+k)*exponential)/(k*k)
        twice=(1-exponential*exponential)/(2*k)
        a=i0-d/k
        c=z-a
        z1=a+d+c*exponential
        zi=a*i0+(a*d+d*i0)/2+d*d/3+c*(i0*e0+d*e1)
        zz=a*a+a*d+d*d/3+2*c*(a*e0+d*e1)+c*c*twice
    port=rp*h*zi/3600
    loss=rp*h*zz/3600
    storage=D(0) if not rp else tau*rp*(z1*z1-z*z)/7200
    ohmic=r0*h*current2/3600
    terminal=source-ohmic-port
    return {'q':q1,'z':z1,'source_Wh':source,'terminal_Wh':terminal,'ohmic_Wh':ohmic,
            'rc_resistor_Wh':loss,'rc_port_Wh':port,'storage_change_Wh':storage,
            'balance_Wh':source-terminal-ohmic-loss-storage}


def record(data, coefficients, tau):
    with localcontext() as context:
        context.prec=70
        a1,a2,r0=map(binary,coefficients[:3])
        rp=binary(coefficients[3]) if len(coefficients)==4 else D(0)
        tau=None if tau is None else binary(tau)
        times=list(map(binary,data['t']))
        current=list(map(binary,data['i']))
        measured=list(map(binary,data['v']))
        q=z=D(0)
        v0=measured[0];initial_i=current[0]
        totals={k:D(0) for k in ('source_Wh','terminal_Wh','ohmic_Wh','rc_resistor_Wh','rc_port_Wh','storage_change_Wh')}
        maximum_balance=D(0);minimum_loss=D(0);parent=observed=D(0)
        previous=v0
        for j in range(1,len(times)):
            h=times[j]-times[j-1]
            value=step(q,z,current[j-1],current[j],h,v0,initial_i,a1,a2,r0,rp,tau)
            q,z=value['q'],value['z']
            for k in totals:totals[k]+=value[k]
            maximum_balance=max(maximum_balance,abs(value['balance_Wh']))
            minimum_loss=min(minimum_loss,value['ohmic_Wh'],value['rc_resistor_Wh'])
            v=v0+a1*q+a2*q*q-r0*(current[j]-initial_i)-rp*z
            for left,right,kind in ((previous,v,'parent'),(measured[j-1],measured[j],'source')):
                middle=(left+right)/2
                work=h*(left*current[j-1]+4*middle*(current[j-1]+current[j])/2+right*current[j])/21600
                if kind=='parent':parent+=work
                else:observed+=work
            previous=v
        totals.update(q=q,z=z,parent_sample_linear_energy_Wh=parent,source_sample_linear_energy_Wh=observed,
                      balance_Wh=totals['source_Wh']-totals['terminal_Wh']-totals['ohmic_Wh']-totals['rc_resistor_Wh']-totals['storage_change_Wh'],
                      maximum_original_interval_balance_Wh=maximum_balance,minimum_original_interval_loss_Wh=minimum_loss,
                      continuous_minus_parent_Wh=totals['terminal_Wh']-parent,
                      continuous_terminal_energy_relative_error=totals['terminal_Wh']/observed-1)
        return totals
