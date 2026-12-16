"""Arithmetic and file cross-checks for the CRFCE design review. Python 3.9+.
Run directly in the extracted folder. This script makes no network requests.
The equations evaluate design assumptions. They cannot validate hardware.
"""
from pathlib import Path
from math import pi, isclose
import json, csv, hashlib

ROOT = Path(__file__).resolve().parent

def require(ok, message):
    if not ok:
        raise ValueError(message)

def read(path):
    return json.loads((ROOT/path).read_bytes())

def check(name, value, expected):
    require(isclose(value, expected, rel_tol=2e-8, abs_tol=1e-8),
            f"{name}: recorded {value}, calculated {expected}")

METHODS = {
    'em.machine_torque_from_shear': ('N.m', lambda D,L,tau_avg_kPa: 0.5*pi*D**2*L*tau_avg_kPa*1000),
    'md.power_torque': ('W', lambda T,N: 2*pi*N*T/60),
    'em.maxwell_stress_force': ('N', lambda B,A: B**2*A/(8e-7*pi)),
    'mech.rotating_ring_hoop': ('MPa', lambda rho,r,omega: rho*(r*omega)**2/1e6),
    'elec.power': ('W',lambda I,R: I*I*R),
    'thermo.cop_refrigeration': ('-',lambda Tc,Th: Tc/(Th-Tc)),
    'em.airgap_shear_stress_fundamental': ('kPa',lambda B_peak,K_peak,cos_delta: B_peak*K_peak*cos_delta/2000)
}

def screen(case, x, metrics):
    length = x['length_mm']/1000
    r = x['diameter_mm']/2000
    area = 2*pi*r*length
    speed = 2*pi*r*x['rpm']/60
    if 'B_peak_T' in x:
        shear = 0.5*x['B_peak_T']*x['K_peak_A_m']*x['alignment']
    elif 'shear_kPa' in x:
        shear = 1000*x['shear_kPa']
    else:
        shear = x['target_kW']*1000/(area*speed)
    watts = speed*area*shear
    values = dict(mean_shear_kPa=shear/1000, surface_speed_m_s=speed, torque_Nm=shear*area*r,
                  ideal_kW=watts/1000, gap_cylinder_volume_L=pi*r**2*length*1000,
                  power_closure_W=0)
    if x.get('external_rotor'):
        values['stator_outside_mm'] = x['diameter_mm']-2*x['gap_mm']
    else:
        values['stator_bore_mm'] = x['diameter_mm']+2*x['gap_mm']
    if 'poles' in x:
        values['synchronous_frequency_Hz'] = x['poles']*x['rpm']/120
    if 'length_for_target_mm' in metrics:
        values['length_for_target_mm'] = length*1e6*x['target_kW']/watts
        values['difference_from_target_kW'] = watts/1000-x['target_kW']
    if 'cold_load_W' in x:
        cop = x['cold_K']/(x['hot_K']-x['cold_K'])
        minimum = x['cold_load_W']/cop
        values.update(carnot_COP=cop, minimum_cooler_W=minimum)
        if 'lift_W' in x:
            values['cooling_headroom_W'] = x['lift_W']-x['cold_load_W']
        if 'carnot_fraction' in x:
            values['assumed_cooler_W'] = minimum/x['carnot_fraction']
    require(set(metrics)==set(values)|{'model'},case+' metric set changed')
    for name, expected in values.items():
        check(case+' '+name,metrics[name],expected)

def main():
    count, screens, methods = 0, 0, set()
    cases='A A-load A-force A-ring B68 B96 B-sum C C-peak C-cont C-conflict C-cold C-hot A-long B-long C-long'.split()
    for case in cases:
        x = read('inputs/'+case+'.json')
        record = read('receipts/'+case+'.json')
        require(record['inputs']==x and record['case']==case,case+' input mismatch')
        for step in record['steps']:
            result=step['result']
            unit, fn=METHODS[result['id']]
            methods.add(result['id'])
            require(unit==result['unit'],case+' unit mismatch')
            check(case+' '+result['id'], result['value'], fn(**step['inputs']))
            count+=1
        if 'metrics' in record:
            screen(case,x,record['metrics'])
            screens+=1
        else:
            require(x==record['steps'][0]['inputs'],case+' step input mismatch')
        print(case, 'OK')
    require(count==38 and screens==12 and len(methods)==7, 'Missing calculation steps')
    for case in ['A','B68','B96','C']:
        x=read('drivetrain/'+case+'-bearing-input.json')
        out=read('drivetrain/'+case+'-bearing.json')
        check(case+' bearing hours',out['result']['value'],1e6*(x['C']/x['Fr'])**x['p']/(60*x['n']))
    require(read('drivetrain/C-shaft.json')['status']=='stopped','C shaft refusal missing')
    for folder in ['CAD','Parametric']:
        for case in 'ABC':
            prefix=folder+'/CRFCE-'+case+'-'
            record=read(prefix+'check.json')
            data=(ROOT/(prefix+'active.step')).read_bytes()
            require(hashlib.sha256(data).hexdigest()==record['step_sha256'],prefix+'STEP checksum mismatch')
            with (ROOT/(prefix+'parts.csv')).open(encoding='utf8',newline='') as f:
                n=sum(int(r['Qty']) for r in csv.DictReader(f) if r['Placement']=='Assembly')
            require(n==record['valid_reimported_solids'],prefix+'part count mismatch')
    print("16 cases, 38 equation results, 12 machine screens and 4 bearing examples agree.")
    print("6 STEP checksums and inventory totals agree. No geometric re-import or physical test performed.")
    print("C shaft design remains stopped. All concepts remain unqualified.")
if __name__=='__main__':
    main()
