"""Published-mean intake and explicitly conditional PR pressure diagnostics."""
from decimal import Decimal as D,localcontext
from fractions import Fraction as F
import importlib.util
from pathlib import Path

p=Path(__file__).resolve().parent.parent/'henry-comparison-v1/henry.py'
spec=importlib.util.spec_from_file_location('oxygen_exposed_Henry_kernel',p)
henry=importlib.util.module_from_spec(spec);spec.loader.exec_module(henry)


def dec(x):
    x=F(x);return D(x.numerator)/D(x.denominator)


def admission(source):
    if source['source_kind']!='published_experimental_means' or source['solute']!='O2_g' or source['solvent']!='demineralized_water':raise ValueError('declared oxygen-water published means required')
    if source['columns']!=['P_total_MPa','T_reported_C','k_reported_MPa']:raise ValueError('source columns or units differ')
    out=[]
    for i,row in enumerate(source['water_mean_rows'],1):
        if len(row)!=3:raise ValueError('complete source row required')
        P,C,k=map(F,row);T=C+F('273.15')
        if P<=0 or k<=0 or T<=0:raise ValueError('positive pressure,mean and nominal Kelvin required')
        admitted=500<=T<=600 and 10000<=P*10**6<=12500000
        out.append(dict(id='Cramer1982-water-'+str(i).zfill(2),source_row=i,reported_row=list(row),
                        nominal_T_K_exact=str(T),total_P_Pa_exact=str(P*10**6),reported_k_Pa_exact=str(k*10**6),
                        calculation_status='NOMINAL_REFERENCE_ONLY' if admitted else 'OUTSIDE_EXISTING_KERNEL_DOMAIN',
                        validation_admitted=False,independent_reference_holdout=False,
                        reasons=['Published means,not individual replicates;repeat count per row absent.',
                                 'Original vapor composition and generalized-chart fugacity reduction not independently reconstructed.',
                                 'Nominal temperature scale only;no ITS-90 correction.',
                                 'Source family contributed to the exposed IAPWS correlation;individual fit membership unresolved.']))
    return out


def prediction(T,P,pr,kij):
    point=henry.pr_limit(T,P,pr,kij)
    return dict(T_K=str(T),P_Pa=str(P),PR_O2_kH_Pa=point['kH_Pa'][1],
                PR_O2_ln_kH_over_1GPa=point['ln_kH_over_1GPa'][1],point=point)


def compare(predicted,reported,screen):
    with localcontext(henry.context()):
        predicted,reported,screen=map(D,(predicted,reported,screen))
        if predicted<=0 or reported<=0 or not 0<screen<1:raise ValueError('positive references and authored fractional screen required')
        delta=predicted/reported-1
        return dict(nominal_model_minus_reported_relative=delta,
                    nominal_log_model_over_reported=(predicted/reported).ln(),
                    descriptive_screen='WITHIN_AUTHORED_SCREEN' if abs(delta)<=screen else 'OUTSIDE_AUTHORED_SCREEN',
                    physical_model_error_established=False,
                    scope='Infinite-dilution PR liquid reference vs published reduced mean;vapor-reduction and finite-concentration mismatches unresolved')
