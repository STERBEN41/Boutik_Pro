
from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand


ROLES = {
    "Vendeur": [
        "view_produit",
        "view_client",
        "add_client",
        "add_vente",
        "view_vente",
        "add_lignevente",
    ],

    "Gérant": None,
}


class Command(BaseCommand):

    help = "Crée les groupes Vendeur et Gérant avec leurs permissions"

    def handle(self, *args, **options):

        for nom, codes in ROLES.items():

            groupe, _ = Group.objects.get_or_create(
                name=nom
            )

            permissions = Permission.objects.filter(
                content_type__app_label="boutique"
            )

            if codes is not None:

                permissions = permissions.filter(
                    codename__in=codes
                )

            groupe.permissions.set(permissions)

            self.stdout.write(
                self.style.SUCCESS(
                    f"Groupe {nom} : {permissions.count()} permissions"
                )
            )
