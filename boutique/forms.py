
from django import forms

from .models import LigneVente, Produit, Vente


class ProduitForm(forms.ModelForm):

    class Meta:
        model = Produit

        fields = [
            "nom",
            "categorie",
            "fournisseur",
            "prix_achat",
            "prix_vente",
            "stock",
            "seuil_alerte",
            "actif",
        ]


class VenteForm(forms.ModelForm):

    class Meta:
        model = Vente

        fields = [
            "client",
            "mode_paiement",
        ]


class LigneVenteForm(forms.ModelForm):

    class Meta:
        model = LigneVente

        fields = [
            "produit",
            "quantite",
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields["produit"].queryset = Produit.objects.filter(
            actif=True,
            stock__gt=0
        )

    def clean(self):

        donnees = super().clean()

        produit = donnees.get("produit")
        quantite = donnees.get("quantite")

        if produit and quantite is not None:

            if quantite == 0:
                self.add_error(
                    "quantite",
                    "La quantité doit être au moins 1."
                )

            elif quantite > produit.stock:
                self.add_error(
                    "quantite",
                    f"Stock insuffisant : il reste {produit.stock} unité(s)."
                )

        return donnees
