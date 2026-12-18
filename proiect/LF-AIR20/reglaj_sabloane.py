"""C380. Estimări de dimensionare, fără comenzi de mișcare sau selecție COTS."""
from math import pi, atan, degrees, sqrt
from itertools import product
from geometrie import recipe, save


def calc():
    # HTD 5M 20T, transmisie motor/fulie 3, 200 pași x 8
    r = 100 / (2*pi)
    imp = 200*8*3/100
    viteza, acceleratie = 40, 100  # mm/s, mm/s²
    pozitii, date = [], []
    for w,h in product((500,700),(3,5,8)):
        g = recipe(w,h)
        u = g/2-20
        pozitii.append(u)
        date.append(dict(W=w,h=h,G=g,X_st=700-u,X_dr=700+u,
                         u=u,rezerva_fanta=21-abs(u-75),joc_placi=2*u-96,
                         impulsuri_rel_h5_500=round((u-(recipe(500,5)/2-20))*imp)))
    assert min(k['rezerva_fanta'] for k in date)>2 and min(k['joc_placi'] for k in date)>16
    save('Sabloane_pozitii',date)
    curse = []
    for s in [100/3,max(pozitii)-min(pozitii)]:
        t = 2*sqrt(s/acceleratie) if s<viteza**2/acceleratie else s/viteza+viteza/acceleratie
        for rez in [10,20,40]:
            # Sarcină echivalentă pe cărucior, fără inerția rotorului și fuliilor.
            f = 2*(rez+5*acceleratie/1000)
            curse.append(dict(cursa_mm=s,impulsuri=round(s*imp),v_max=viteza,rot_min_motor=viteza*60*3/100,
                t_miscare_s=t,t_masurare_s=t+.15,F_rez_N_pe_culisa=rez,Delta_T_N=f,
                M_fulie_Nm=f*r/1000,M_motor_cu_factor_2_Nm=2*f*r/1000/(3*.85)))
    save('Sabloane_miscare',curse)
    # Bandă plană de 40 x 4, prinsă orizontal la -378, contact unilateral continuu.
    L = 1678+378
    Iz = 40*4**3/12
    Ix = 4*40**3/12
    rigid=[]
    for mat,E,rho in [('inox304',200000,7900),('aluminiu',69000,2700),('carbon_UD',120000,1600)]:
        q = rho*9.81*40*4*1e-9
        for pat in [0,5,8]:
            a = (72*E*Iz*(22-pat)/q)**.25
            assert a<L
            P = q*a/3
            N = q*(L-a)+P
            # Patul susține o porțiune plană. În amonte consola este liberă.
            def joc(y):
                x=min(a,y+378)
                return 22-pat-(q*x*x*(6*a*a-4*a*x+x*x)/24-P*x*x*(3*a-x)/6)/(E*Iz)
            assert abs(joc(1678))<1e-7
            rigid.append(dict(material=mat,E_MPa=E,densitate=rho,pat_uniform_mm=pat,masa_libera_kg=q*L/9.81,
               sageata_libera_liniara_mm=q*L**4/(8*E*Iz),Y_contact=a-378,N_pat_N=N,
               moment_baza_Nm=q*a*a/6000,joc_Y0_mm=joc(0),joc_Y650_mm=joc(650),
               joc_Y1350_mm=joc(1350),deflexie_laterala_1N_mm=L**3/(3*E*Ix),
               unghi_1mm_grade=degrees(atan(1/L))))
    save('Sabloane_flexie',rigid)
    print('Poziții',len(date),'curse',len(curse),'stări elastice',len(rigid))


if __name__=='__main__':
    calc()
