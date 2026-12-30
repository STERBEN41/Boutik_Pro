from django.test import TestCase
from django.core.exceptions import ValidationError
from django.contrib.auth.models import User, Group
from django.core.management import call_command
from django.urls import reverse

from .models import Categorie, Produit, Vente, LigneVente


class ProduitModeleTests(TestCase):

    def setUp(self):
        self.categorie = Categorie.objects.create(
            nom="Céréales"
        )

    def test_marge_et_alerte(self):
        produit = Produit.objects.create(
            nom="Riz",
            categorie=self.categorie,
            prix_achat=3000,
            prix_vente=3500,
            stock=4,
            seuil_alerte=5
        )

        self.assertEqual(produit.marge, 500)
        self.assertTrue(produit.en_alerte)

    def test_prix_de_vente_inferieur_refuse(self):
        produit = Produit(
            nom="Mil",
            categorie=self.categorie,
            prix_achat=700,
            prix_vente=500
        )

        with self.assertRaises(ValidationError):
            produit.full_clean()


class VentesTests(TestCase):

    def setUp(self):
        # Création des rôles
        call_command("creer_roles")

        # Création d'un vendeur
        self.vendeur = User.objects.create_user(
            username="awa",
            password="motdepasse123"
        )

        groupe_vendeur = Group.objects.get(name="Vendeur")
        self.vendeur.groups.add(groupe_vendeur)

        # Création d'une catégorie
        self.categorie = Categorie.objects.create(
            nom="Boissons"
        )

        # Création d'un produit
        self.produit = Produit.objects.create(
            nom="Café Touba",
            categorie=self.categorie,
            prix_achat=900,
            prix_vente=1200,
            stock=10,
            seuil_alerte=2
        )

    def test_vente_diminue_le_stock(self):
        self.client.login(
            username="awa",
            password="motdepasse123"
        )

        # Création d'une vente
        self.client.post(
            reverse("boutique:vente_nouvelle"),
            {"mode_paiement": "WAVE"}
        )

        vente = Vente.objects.get()

        # Ajout de trois unités à la vente
        self.client.post(
            reverse(
                "boutique:vente_detail",
                args=[vente.pk]
            ),
            {
                "produit": self.produit.pk,
                "quantite": 3
            }
        )

        self.produit.refresh_from_db()
        vente.refresh_from_db()

        self.assertEqual(self.produit.stock, 7)
        self.assertEqual(vente.total, 3600)

    def test_quantite_superieure_au_stock_refusee(self):
        self.client.login(
            username="awa",
            password="motdepasse123"
        )

        # Création d'une vente
        self.client.post(
            reverse("boutique:vente_nouvelle"),
            {"mode_paiement": "WAVE"}
        )

        vente = Vente.objects.get()

        # Tentative de vente de 50 unités alors que le stock est de 10
        reponse = self.client.post(
            reverse(
                "boutique:vente_detail",
                args=[vente.pk]
            ),
            {
                "produit": self.produit.pk,
                "quantite": 50
            }
        )

        self.produit.refresh_from_db()

        self.assertContains(reponse, "Stock insuffisant")
        self.assertEqual(self.produit.stock, 10)
