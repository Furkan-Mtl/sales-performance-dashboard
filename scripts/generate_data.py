"""Generates the synthetic sales dataset used by the dashboard.

Usage: python scripts/generate_data.py data
"""
import random, csv, datetime as dt, sys
random.seed(42)
out=sys.argv[1]
prenoms=["Lucas","Emma","Hugo","Léa","Nathan","Chloé","Yanis","Inès","Adam","Sarah","Rayan","Manon","Mehdi","Camille","Thomas","Jade","Karim","Lina","Maxime","Clara","Samir","Julie","Théo","Nora","Bilal","Laura","Enzo","Amira","Louis","Océane","Ilyes","Anaïs","Kevin","Sofia","Mathis","Yasmine","Noah","Elise","Ryan","Margaux"]
noms=list("ABCDEFGHIJKLMNOPRSTV")
equipes=[("EQ1","Paris Nord","Sophie M."),("EQ2","Paris Sud","Karim B."),("EQ3","Hauts-de-Seine","Julien R."),("EQ4","Val-de-Marne","Nadia L."),("EQ5","Seine-Saint-Denis","Marc D.")]
# vendeurs
vendeurs=[]
for i,p in enumerate(prenoms):
    eq=equipes[i%5]
    entree=dt.date(2024,1,1)+dt.timedelta(days=random.randint(0,800))
    niveau=random.choice(["Junior","Junior","Confirmé","Confirmé","Senior"])
    vendeurs.append(dict(id_vendeur=f"V{i+1:03d}",vendeur=f"{p} {random.choice(noms)}.",id_equipe=eq[0],equipe=eq[1],manager=eq[2],niveau=niveau,date_entree=entree.isoformat()))
with open(f"{out}/vendeurs.csv","w",newline="",encoding="utf-8") as f:
    w=csv.DictWriter(f,fieldnames=list(vendeurs[0]),delimiter=";"); w.writeheader(); w.writerows(vendeurs)
# offres
offres=[("FIB","Fibre","Télécom",120),("MOB","Forfait mobile","Télécom",60),("PRO","Box Pro","Télécom",210),("ELE","Contrat électricité","Énergie",90),("GAZ","Contrat gaz","Énergie",80)]
with open(f"{out}/offres.csv","w",newline="",encoding="utf-8") as f:
    w=csv.writer(f,delimiter=";"); w.writerow(["id_offre","offre","univers","ca_unitaire"]); w.writerows(offres)
poids=[30,25,10,20,15]
perf={"Junior":0.8,"Confirmé":1.0,"Senior":1.25}
# objectifs mensuels et ventes jan-oct 2026
objectifs=[]; ventes=[]; vid=0
for m in range(1,11):
    for v in vendeurs:
        base={"Junior":2600,"Confirmé":3200,"Senior":3800}[v["niveau"]]
        obj=round(base*random.uniform(0.95,1.05),-1)
        if dt.date.fromisoformat(v["date_entree"])>dt.date(2026,m,1): continue
        objectifs.append(dict(id_vendeur=v["id_vendeur"],mois=f"2026-{m:02d}-01",objectif_ca=int(obj)))
        forme=random.gauss(perf[v["niveau"]],0.18)*(0.85 if m in (7,8) else 1.0)
        cible=obj*max(forme,0.3)
        ca=0
        while ca<cible:
            o=random.choices(offres,weights=poids)[0]
            jour=random.randint(2,28)
            d=dt.date(2026,m,jour)
            if d.weekday()==6: d+=dt.timedelta(days=1)
            statut=random.choices(["Validée","Annulée"],weights=[92,8])[0]
            vid+=1
            ventes.append(dict(id_vente=f"S{vid:06d}",date_vente=d.isoformat(),id_vendeur=v["id_vendeur"],id_offre=o[0],client=random.choice(["Particulier","Particulier","Particulier","Professionnel"]) if o[0]!="PRO" else "Professionnel",statut=statut,ca=o[3]))
            if statut=="Validée": ca+=o[3]
with open(f"{out}/objectifs.csv","w",newline="",encoding="utf-8") as f:
    w=csv.DictWriter(f,fieldnames=list(objectifs[0]),delimiter=";"); w.writeheader(); w.writerows(objectifs)
ventes.sort(key=lambda r:(r["date_vente"],r["id_vente"]))
with open(f"{out}/ventes.csv","w",newline="",encoding="utf-8") as f:
    w=csv.DictWriter(f,fieldnames=list(ventes[0]),delimiter=";"); w.writeheader(); w.writerows(ventes)
paliers=[(0,0.8,0.0),(0.8,1.0,0.03),(1.0,1.2,0.05),(1.2,99,0.07)]
with open(f"{out}/paliers_primes.csv","w",newline="",encoding="utf-8") as f:
    w=csv.writer(f,delimiter=";"); w.writerow(["taux_min","taux_max","taux_prime"]); w.writerows(paliers)
print(len(vendeurs),len(objectifs),len(ventes))
