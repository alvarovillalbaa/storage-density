"""Signed sample-linear current and terminal V*I integrals;no cell model fit."""
from fractions import Fraction as F
import hashlib
import math

CHANNELS=('Time','Voltage_measured','Current_measured','Temperature_measured','Current_load','Voltage_load')
def exact(x):
    if type(x) is float:
        if not math.isfinite(x):raise ValueError('finite recorded sample required')
        return F.from_float(x)
    if type(x) is int:return F(x)
    raise TypeError('decoded numeric scalar required')
def segment(t,v0,v1,i0,i1,theta=F(1)):
    dv,di=v1-v0,i1-i0
    charge=t*(i0*theta+di*theta*theta/2)/3600
    energy=t*(v0*i0*theta+(v0*di+i0*dv)*theta*theta/2+dv*di*theta**3/3)/3600
    power_trapezoid=t*(v0*i0+(v0+dv*theta)*(i0+di*theta))*theta/7200
    return charge,energy,power_trapezoid
def integrate(times,voltage,current,cutoff=None):
    if len(times)!=len(voltage) or len(times)!=len(current) or len(times)<2:raise ValueError('paired vectors with at least two samples required')
    charge=energy=trapezoid=F(0);reached=cutoff is not None and voltage[0]<=cutoff;end_time=times[0];used=0
    if reached:return {'charge_Ah_exact':'0','terminal_energy_Wh_exact':'0','endpoint_power_trapezoid_Wh_exact':'0','elapsed_s_exact':'0','cutoff_reached':True,'segments':0,'cutoff_fraction_of_last_interval_exact':'0'}
    theta=F(1)
    for j in range(len(times)-1):
        dt=times[j+1]-times[j]
        if dt<=0:raise ValueError('strictly increasing recorded time required')
        theta=F(1)
        if cutoff is not None and voltage[j]>cutoff>=voltage[j+1]:theta=(voltage[j]-cutoff)/(voltage[j]-voltage[j+1]);reached=True
        q,e,p=segment(dt,voltage[j],voltage[j+1],current[j],current[j+1],theta);charge+=q;energy+=e;trapezoid+=p;used+=1;end_time=times[j]+dt*theta
        if reached:break
    return {'charge_Ah_exact':str(charge),'terminal_energy_Wh_exact':str(energy),'endpoint_power_trapezoid_Wh_exact':str(trapezoid),'elapsed_s_exact':str(end_time-times[0]),'cutoff_reached':reached,'segments':used,'cutoff_fraction_of_last_interval_exact':str(theta)}
def discharge(data,source_cutoff):
    missing=[k for k in CHANNELS+('Capacity',) if k not in data]
    if missing:return {'status':'INVALID_RECORDED_TRACE','errors':['missing channels:'+','.join(missing)]}
    arrays={k:data[k].value for k in CHANNELS};n=len(arrays['Time']);errors=[]
    if n<2 or any(len(v)!=n for v in arrays.values()):errors.append('unequal/short channel lengths')
    if any(node.imaginary for k,node in data.items() if k in CHANNELS+('Capacity',)):errors.append('complex discharge channel')
    if any(not math.isfinite(x) for values in arrays.values() for x in values):errors.append('nonfinite discharge sample')
    if any(b<=a for a,b in zip(arrays['Time'],arrays['Time'][1:])):errors.append('time not strictly increasing')
    cap=data['Capacity'].value
    if len(cap)!=1 or not math.isfinite(cap[0]) or cap[0]<=0:errors.append('nonpositive/nonfinite source Capacity')
    if errors:return {'status':'INVALID_RECORDED_TRACE','errors':errors,'recorded_samples':n}
    values={k:list(map(exact,v)) for k,v in arrays.items()};t=values['Time'];v=values['Voltage_measured'];measured=[-q for q in values['Current_measured']];load=values['Current_load'];reported=exact(cap[0]);ledgers={}
    for name,cut in [('whole_record',None),('first_2_7V',F('2.7')),('first_source_cutoff',F(source_cutoff))]:
        a=integrate(t,v,measured,cut);b=integrate(t,v,load,cut)
        a.update(load_current_charge_Ah_exact=b['charge_Ah_exact'],load_current_terminal_energy_Wh_exact=b['terminal_energy_Wh_exact'],charge_minus_source_capacity_relative_exact=str(F(a['charge_Ah_exact'])/reported-1),load_charge_minus_source_capacity_relative_exact=str(F(b['charge_Ah_exact'])/reported-1));ledgers[name]=a
    fingerprint=hashlib.sha256();voltage_time=hashlib.sha256()
    for j in range(n):
        fingerprint.update((','.join(float(arrays[k][j]).hex() for k in CHANNELS)+'\n').encode());voltage_time.update((float(arrays['Time'][j]).hex()+','+float(arrays['Voltage_measured'][j]).hex()+'\n').encode())
    gaps=[b-a for a,b in zip(t,t[1:])]
    return {'status':'RECORDED_CHANNELS_AUDITED','recorded_samples':n,'all_channel_fingerprint_sha256':fingerprint.hexdigest(),'voltage_time_fingerprint_sha256':voltage_time.hexdigest(),'source_capacity_Ah_exact':str(reported),'recorded_duration_s_exact':str(t[-1]-t[0]),'maximum_recorded_gap_s_exact':str(max(gaps)),'minimum_recorded_gap_s_exact':str(min(gaps)),'voltage_range_V_exact':[str(min(v)),str(max(v))],'measured_current_range_A_exact':[str(min(values['Current_measured'])),str(max(values['Current_measured']))],'load_current_range_A_exact':[str(min(load)),str(max(load))],'temperature_range_C_exact':[str(min(values['Temperature_measured'])),str(max(values['Temperature_measured']))],'source_cutoff_V_exact':str(source_cutoff),'ledgers':ledgers,'current_mapping':'Discharge-positive measured current=-Current_measured;load current=Current_load. Authored explicit sign mapping;raw channels retained.','sample_interpolation_is_physical_truth':False,'source_capacity_cutoff_semantics_resolved':False,'physical_validation':False,'errors':[]}
