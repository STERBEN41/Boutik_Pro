from django.contrib import messages
from datetime import timedelta
from django.db import transaction
from django.db.models import F, Q, Sum, Count
from django.utils import timezone
from django.shortcuts import (
    get_object_or_404,
    redirect,
    render
)
from django.contrib.auth.decorators import login_required, permission_required

from .forms import LigneVenteForm, ProduitForm, VenteForm
from .models import Categorie, Produit, Vente, LigneVente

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

@permission_required("boutique.voir_tableau_de_bord", raise_exception=True)
def tableau_de_bord(request):
    maintenant = timezone.localtime()

    debut_jour = maintenant.replace(
        hour=0, minute=0, second=0, microsecond=0
    )

    debut_mois = debut_jour.replace(day=1)

    montant = F("quantite") * F("prix_unitaire")

    def chiffre_affaires(depuis):
        resultat = LigneVente.objects.filter(
            vente__date__gte=depuis
        ).aggregate(total=Sum(montant))

        return resultat["total"] or 0

    libelles = dict(Vente.ModePaiement.choices)

    par_mode = (
        Vente.objects.filter(date__gte=debut_mois)
        .values("mode_paiement")
        .annotate(
            nombre=Count("id", distinct=True),
            total=Sum(F("lignes__quantite") * F("lignes__prix_unitaire"))
        )
        .order_by("-total")
    )

    contexte = {
        "ca_jour": chiffre_affaires(debut_jour),
        "ca_mois": chiffre_affaires(debut_mois),
        "ca_7_jours": chiffre_affaires(
            maintenant - timedelta(days=7)
        ),
        "nb_ventes_jour": Vente.objects.filter(
            date__gte=debut_jour
        ).count(),

        "top_produits": (
            Produit.objects.annotate(
                vendus=Sum("lignes__quantite")
            )
            .filter(vendus__gt=0)
            .order_by("-vendus")[:5]
        ),

        "alertes": Produit.objects.filter(
            actif=True,
            stock__lte=F("seuil_alerte")
        ),

        "par_mode": [
            {**m, "libelle": libelles[m["mode_paiement"]]}
            for m in par_mode
        ],
    }

    return render(
        request,
        "boutique/tableau_de_bord.html",
        contexte
    )