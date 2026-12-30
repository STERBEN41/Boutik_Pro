
from django.urls import path

from . import views

app_name = "boutique"

urlpatterns = [
    # Catalogues
    path(
        "",
        views.produit_liste,
        name="produit_liste"
    ),

    path(
        "produits/<int:pk>/",
        views.produit_detail,
        name="produit_detail"
    ),

    # Gestion des produits
    path(
        "produits/nouveau/",
        views.produit_creer,
        name="produit_creer"
    ),

    path(
        "produits/<int:pk>/modifier/",
        views.produit_modifier,
        name="produit_modifier"
    ),

    # Gestion des ventes
    path(
        "ventes/nouvelle/",
        views.vente_nouvelle,
        name="vente_nouvelle"
    ),

    path(
    "ventes/<int:pk>/",
    views.vente_detail,
    name="vente_detail"
    ),

    path(
    "tableau-de-bord/",
    views.tableau_de_bord,
    name="tableau_de_bord"
    ),
]
