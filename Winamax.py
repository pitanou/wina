import math

class SuperCalculateurParis:
    def __init__(self, xg_domicile_base, xg_exterieur_base):
        self.xg_dom = xg_domicile_base
        self.xg_ext = xg_exterieur_base

    def ajuster_facteurs_externes(self, blessure_joueur_cle_dom=False, meteo_mauvaise=False, derby=False):
        """Ajuste les xG selon tes critères (le poids mathématique)"""
        # Si le buteur star à domicile est blessé, on réduit la force d'attaque
        if blessure_joueur_cle_dom:
            self.xg_dom *= 0.85  # -15% d'efficacité
            
        # S'il pleut fort, moins de buts en général
        if meteo_mauvaise:
            self.xg_dom *= 0.90
            self.xg_ext *= 0.90
            
        # Si c'est un derby, match plus serré et fermé
        if derby:
            self.xg_dom *= 0.95
            self.xg_ext *= 0.95

    def loi_de_poisson(self, lambda_xg, buts):
        """Calcule la probabilité de marquer X buts"""
        return ((lambda_xg ** buts) * math.exp(-lambda_xg)) / math.factorial(buts)

    def calculer_probabilites_1N2(self):
        """Génère la matrice des scores et déduit les probas 1N2"""
        proba_1 = proba_N = proba_2 = 0.0
        
        # On calcule pour tous les scores possibles de 0-0 à 5-5
        for buts_dom in range(6):
            for buts_ext in range(6):
                proba_score = self.loi_de_poisson(self.xg_dom, buts_dom) * self.loi_de_poisson(self.xg_ext, buts_ext)
                
                if buts_dom > buts_ext:
                    proba_1 += proba_score
                elif buts_dom == buts_ext:
                    proba_N += proba_score
                else:
                    proba_2 += proba_score
                    
        return proba_1, proba_N, proba_2

    def detecter_value_bet(self, cotes_winamax):
        """Compare nos calculs avec Winamax pour trouver les bons paris"""
        proba_1, proba_N, proba_2 = self.calculer_probabilites_1N2()
        
        # Calcul de l'Expected Value (EV)
        ev_1 = (proba_1 * cotes_winamax['1']) - 1
        ev_N = (proba_N * cotes_winamax['N']) - 1
        ev_2 = (proba_2 * cotes_winamax['2']) - 1
        
        recommandations = []
        if ev_1 > 0: recommandations.append(f"PARIER DOMICILE (Value: +{ev_1*100:.1f}%)")
        if ev_N > 0: recommandations.append(f"PARIER NUL (Value: +{ev_N*100:.1f}%)")
        if ev_2 > 0: recommandations.append(f"PARIER EXTERIEUR (Value: +{ev_2*100:.1f}%)")
        
        return recommandations if recommandations else ["Aucun pari intéressant, les cotes Winamax sont trop basses."]

# --- EXEMPLE D'UTILISATION ---
# 1. On donne les stats de base (ex: OM vs OL)
match = SuperCalculateurParis(xg_domicile_base=1.8, xg_exterieur_base=1.2)

# 2. On ajoute les infos de dernière minute
match.ajuster_facteurs_externes(blessure_joueur_cle_dom=True, derby=True)

# 3. On entre les cotes Winamax actuelles
cotes_actuelles = {'1': 2.10, 'N': 3.40, '2': 3.60}

# 4. L'appli nous donne le verdict
print(match.detecter_value_bet(cotes_actuelles))