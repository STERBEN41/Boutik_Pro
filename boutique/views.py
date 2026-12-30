from django.contrib import messages
from django.db import transaction
from django.db.models import F, Q
from django.shortcuts import (
    get_object_or_404,
    redirect,
    render
)
from django.contrib.auth.decorators import login_required, permission_required

from .forms import LigneVenteForm, ProduitForm, VenteForm
from .models import Categorie, Produit, Vente

# Create your views here.

@login_required
def produit_liste(request):

    produits = Produit.objects.filter(
        actif=True
    ).select_related("categorie")

    q = request.GET.get("q", "")
    categorie_id = request.GET.get("categorie", "")

    if q:
        produits = produits.filter(
            Q(nom__icontains=q) |
            Q(categorie__nom__icontains=q)
        )

    if categorie_id:
        produits = produits.filter(
            categorie_id=categorie_id
        )

    contexte = {
        "produits": produits,
        "categories": Categorie.objects.all(),
        "q": q,
        "categorie_id": categorie_id,
    }

    return render(
        request,
        "boutique/produit_liste.html",
        contexte
    )

@login_required
def produit_detail(request, pk):

    produit = get_object_or_404(
        Produit,
        pk=pk
    )

    return render(
        request,
        "boutique/produit_detail.html",
        {"produit": produit}
    )

@login_required
@permission_required("boutique.add_produit", raise_exception=True)
def produit_creer(request):

    form = ProduitForm(request.POST or None)

    if request.method == "POST" and form.is_valid():

        produit = form.save()

        messages.success(
            request,
            f"Produit « {produit} » ajouté."
        )

        return redirect(produit)

    return render(
        request,
        "boutique/produit_form.html",
        {
            "form": form,
            "titre": "Nouveau produit"
        }
    )

@login_required
@permission_required("boutique.change_produit", raise_exception=True)
def produit_modifier(request, pk):

    produit = get_object_or_404(Produit, pk=pk)

    form = ProduitForm(
        request.POST or None,
        instance=produit
    )

    if request.method == "POST" and form.is_valid():

        form.save()

        messages.success(
            request,
            "Modifications enregistrées."
        )

        return redirect(produit)

    return render(
        request,
        "boutique/produit_form.html",
        {
            "form": form,
            "titre": f"Modifier {produit}"
        }
    )

@login_required
@permission_required("boutique.add_vente", raise_exception=True)
def vente_nouvelle(request):

    form = VenteForm(request.POST or None)

    if request.method == "POST" and form.is_valid():

        vente = form.save(commit=False)

        vente.vendeur = request.user

        vente.save()

        return redirect(
            "boutique:vente_detail",
            pk=vente.pk
        )

    return render(
        request,
        "boutique/vente_form.html",
        {"form": form}
    )

@login_required
@permission_required("boutique.add_vente", raise_exception=True)
def vente_detail(request, pk):

    vente = get_object_or_404(Vente, pk=pk)

    form = LigneVenteForm(request.POST or None)

    if request.method == "POST" and form.is_valid():

        with transaction.atomic():

            ligne = form.save(commit=False)

            ligne.vente = vente

            ligne.prix_unitaire = ligne.produit.prix_vente

            ligne.save()

            Produit.objects.filter(
                pk=ligne.produit.pk
            ).update(
                stock=F("stock") - ligne.quantite
            )

        messages.success(
            request,
            f"{ligne} ajouté à la vente."
        )

        return redirect(
            "boutique:vente_detail",
            pk=vente.pk
        )

    return render(
        request,
        "boutique/vente_detail.html",
        {
            "vente": vente,
            "form": form
        }
    )