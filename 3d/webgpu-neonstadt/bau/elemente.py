# Das Periodensystem: Symbole, Namen, Platz auf der Tafel (Spalte 1-18, Zeile 1-7, darunter 9 und 10 fuer 57-71 und 89-103), Familien und ihre Farben
SYMBOL='H He Li Be B C N O F Ne Na Mg Al Si P S Cl Ar K Ca Sc Ti V Cr Mn Fe Co Ni Cu Zn Ga Ge As Se Br Kr Rb Sr Y Zr Nb Mo Tc Ru Rh Pd Ag Cd In Sn Sb Te I Xe Cs Ba La Ce Pr Nd Pm Sm Eu Gd Tb Dy Ho Er Tm Yb Lu Hf Ta W Re Os Ir Pt Au Hg Tl Pb Bi Po At Rn Fr Ra Ac Th Pa U Np Pu Am Cm Bk Cf Es Fm Md No Lr Rf Db Sg Bh Hs Mt Ds Rg Cn Nh Fl Mc Lv Ts Og'.split()
def platz(Z):                                    # (Spalte, Zeile)
    if 57<=Z<=71:return Z-57+3,9
    if 89<=Z<=103:return Z-89+3,10
    for p,(a,e) in enumerate(((1,2),(3,10),(11,18),(19,36),(37,54),(55,86),(87,118)),1):
        if a<=Z<=e:
            k=Z-a+1
            if p==1:return (1 if k==1 else 18),1
            if p<4:return (k if k<3 else k+10),p
            if p<6:return k,p
            return (k if k<3 else k-14),p
def familie(Z):
    s,z=platz(Z)
    if z>8:return 'f'
    if Z==1:return 'nm'
    if s==1:return 'alk'
    if s==2:return 'erd'
    if s<13:return 'ueb'
    if s==17:return 'hal'
    if s==18:return 'edel'
    return 'nm' if Z in (6,7,8,15,16,34) else 'hm' if Z in (5,14,32,33,51,52) else 'met'
FARBE=dict(alk=(1.0,.060,.050),erd=(1.0,.29,.02),ueb=(.09,.28,1.0),met=(.05,.62,.50),hm=(.42,.88,.06),nm=(.12,.92,.16),hal=(.02,.80,.78),edel=(.40,.13,1.0),f=(1.0,.16,.56))   # linear, wie im Stimmungsbild
if __name__=='__main__':
    assert len(SYMBOL)==118 and len({platz(Z) for Z in range(1,119)})==118;print([(SYMBOL[Z-1],platz(Z)) for Z in (1,2,5,13,21,31,36,55,56,57,71,72,86,88,103,104,118)])
