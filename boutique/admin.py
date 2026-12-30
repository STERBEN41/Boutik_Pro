from django.contrib import admin
from .models import Categorie, Fournisseur, Produit, Client, Vente, LigneVente

# Register your models here.
# Personnalisation générale de l'administration
admin.site.site_header = "BoutikPro — administration"
admin.site.site_title = "BoutikPro"
admin.site.index_title = "Gestion de la boutique"


# --------------------------------
# ADMINISTRATION DES CATEGORIES
# --------------------------------

@admin.register(Categorie)
class CategorieAdmin(admin.ModelAdmin):

    list_display = ["nom", "nombre_produits"]
    search_fields = ["nom"]

    @admin.display(description="produits")
    def nombre_produits(self, obj):
        return obj.produits.count()


# --------------------------------
# ADMINISTRATION DES FOURNISSEURS
# --------------------------------

@admin.register(Fournisseur)
class FournisseurAdmin(admin.ModelAdmin):

    list_display = ["nom", "telephone", "adresse"]
    search_fields = ["nom", "telephone"]


# --------------------------------
# ADMINISTRATION DES PRODUITS
# --------------------------------

@admin.register(Produit)
class ProduitAdmin(admin.ModelAdmin):

    list_display = [
        "nom",
        "categorie",
        "prix_vente",
        "stock",
        "en_alerte",
        "actif"
    ]

    list_filter = ["categorie", "actif", "fournisseur"]

    search_fields = ["nom"]

    list_editable = ["prix_vente", "stock"]

    list_per_page = 25

    actions = ["desactiver"]

    fieldsets = [
        (
            "Identification",
            {
                "fields": [
                    "nom",
                    "categorie",
                    "fournisseur",
                    "actif"
                ]
            }
        ),
        (
            "Prix et stock",
            {
                "fields": [
                    "prix_achat",
                    "prix_vente",
                    "stock",
                    "seuil_alerte"
                ]
            }
        ),
    ]

    @admin.display(boolean=True, description="alerte stock")
    def en_alerte(self, obj):
        return obj.en_alerte

    @admin.action(description="Désactiver les produits sélectionnés")
    def desactiver(self, request, queryset):
        n = queryset.update(actif=False)

        self.message_user(
            request,
            f"{n} produit(s) désactivé(s)."
        )


# --------------------------------
# ADMINISTRATION DES CLIENTS
# --------------------------------

@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):

    list_display = ["prenom", "nom", "telephone", "quartier"]

    search_fields = ["prenom", "nom", "telephone"]

    list_filter = ["quartier"]


# --------------------------------
# LIGNES DE VENTE
# --------------------------------

class LigneVenteInline(admin.TabularInline):

    model = LigneVente

    extra = 1

    autocomplete_fields = ["produit"]


# --------------------------------
# ADMINISTRATION DES VENTES
# --------------------------------

@admin.register(Vente)
class VenteAdmin(admin.ModelAdmin):

    list_display = [
        "id",
        "date",
        "client",
        "vendeur",
        "mode_paiement",
        "total"
    ]

    list_filter = ["mode_paiement", "vendeur", "date"]

    date_hierarchy = "date"

    inlines = [LigneVenteInline]

    @admin.display(description="total (FCFA)")
    def total(self, obj):
        return obj.total