from django.urls import path, re_path
from . import views

urlpatterns = [
    # Question 5 : liste des rendez-vous selon leur statut
    # re_path() permet d'utiliser une expression régulière pour contrôler plus précisément la structure de l'URL.
    re_path(
        r"^rendez-vous/(?P<status>en-attente|confirme|annule)/$",
        views.ListeRdvParStatut,
        # name donne un nom à la route. Ce nom sera utilisé dans les templates avec {% url %}
        name="liste_rdv_status",
    ),
    # Question 7 : détails d'un rendez-vous appartenant à un patient
    path("<int:patient_id>/<int:rdv_id>/", views.DetailRdv, name="detail_rdv_patient"),
    path("patient/<int:patient_id>/", views.MesRdv, name="mes_rdv"),
    path(
        "patient/<int:patient_id>/<int:rdv_id>/modifier/",
        views.UpdateRdv.as_view(),
        name="update_rdv",
    ),
    path("<int:patient_id>/<int:rdv_id>/annuler/", views.AnnulerRdv, name="annuler_rdv"),
    path(
    "patient/<int:patient_id>/<int:rdv_id>/supprimer/",
    views.DeleteRdv.as_view(),
    name="delete_rdv",
),
    path("list/",views.ListeRdv.as_view(), name="liste_rdv"),
    path("detail/<int:pk>/", views.DetailRdvGenerique.as_view(), name="detail_rdv"),
    path("<int:patient_id>/nouveau/", views.PrendreRdv.as_view(), name="prendre_rdv"),
]