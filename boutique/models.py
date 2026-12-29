from django.conf import settings 
from django.core.exceptions import ValidationError 
from django.db import models 
from django.urls import reverse 


###################### Categorie ##########################
class Categorie(models.Model): 
    nom = models.CharField(max_length=60, unique=True) 
    description = models.TextField(blank=True) 
 
    class Meta: 
        ordering = ["nom"] 
        verbose_name = "catégorie" 
 
    def __str__(self): 
        return self.nom


###################### Fournisseur ##########################
class Fournisseur(models.Model): 
    nom = models.CharField(max_length=100) 
    telephone = models.CharField(max_length=20) 
    adresse = models.CharField(max_length=200, blank=True) 

    class Meta: 
        ordering = ["nom"] 
 
    def __str__(self): 
        return self.nom


###################### Produit ##########################
class Produit(models.Model): 
    nom = models.CharField(max_length=100) 
    categorie = models.ForeignKey(Categorie, on_delete=models.PROTECT, related_name="produits") 
    fournisseur = models.ForeignKey(Fournisseur, on_delete=models.SET_NULL, null=True, blank=True, related_name="produits") 
    prix_achat = models.PositiveIntegerField("prix d'achat (FCFA)") 
    prix_vente = models.PositiveIntegerField("prix de vente (FCFA)") 
    stock = models.PositiveIntegerField(default=0) 
    seuil_alerte = models.PositiveIntegerField("seuil d'alerte", default=5) 
    actif = models.BooleanField(default=True) 
    date_creation = models.DateTimeField(auto_now_add=True) 
 
    class Meta: 
        ordering = ["nom"] 
 
    def __str__(self): 
        return self.nom 
 
    def get_absolute_url(self): 
        return reverse("boutique:produit_detail", args=[self.pk]) 
 
    @property 
    def marge(self): 
        return self.prix_vente - self.prix_achat 
 
    @property 
    def en_alerte(self): 
        return self.stock <= self.seuil_alerte 
 
    def clean(self): 
        if self.prix_vente is not None and self.prix_achat is not None and self.prix_vente < self.prix_achat: 
            raise ValidationError({"prix_vente": "Le prix de vente doit être supérieur ou égal au prix d'achat."})


###################### Client ##########################
class Client(models.Model): 
    prenom = models.CharField(max_length=60) 
    nom = models.CharField(max_length=60) 
    telephone = models.CharField(max_length=20, unique=True) 
    quartier = models.CharField(max_length=60, blank=True) 
 
    class Meta:  ordering = ["nom", "prenom"] 
 
    def __str__(self): 
        return f"{self.prenom} {self.nom}" 


###################### Vente ##########################
class Vente(models.Model): 
    class ModePaiement(models.TextChoices): 
        ESPECES = "ESPECES", "Espèces" 
        WAVE = "WAVE", "Wave" 
        ORANGE_MONEY = "OM", "Orange Money" 
 
    client = models.ForeignKey(
        Client, on_delete=models.SET_NULL, null=True, blank=True, related_name="ventes"
        ) 
    
    vendeur = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="ventes"
        ) 
    
    date = models.DateTimeField(auto_now_add=True) 

    mode_paiement = models.CharField(
        max_length=10, choices=ModePaiement.choices, default=ModePaiement.ESPECES
        ) 
 
    class Meta: 
        ordering = ["-date"] 
        permissions = [("voir_tableau_de_bord", "Peut voir le tableau de bord")] 
 
    def __str__(self): 
        return f"Vente n° {self.pk} du {self.date:%d/%m/%Y}" 
 
    @property 
    def total(self): 
        return sum(ligne.sous_total for ligne in self.lignes.all()) 


###################### LigneVente ##########################
class LigneVente(models.Model): 
    vente = models.ForeignKey(Vente, on_delete=models.CASCADE, related_name="lignes") 
    produit = models.ForeignKey(Produit, on_delete=models.PROTECT, related_name="lignes") 
    quantite = models.PositiveIntegerField() 
    prix_unitaire = models.PositiveIntegerField("prix unitaire (FCFA)") 
 
    class Meta: 
        verbose_name = "ligne de vente" 
        verbose_name_plural = "lignes de vente" 
 
    def __str__(self): 
        return f"{self.quantite} × {self.produit}" 
 
    @property 
    def sous_total(self): 
        return self.quantite * self.prix_unitaire