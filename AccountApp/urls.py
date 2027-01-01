from django.urls import path
from . import views

urlpatterns = [
    path("bonjour/<str:classe>/", views.bonjour, name="bonjour"),
   
    path("medecins/", views.ListMedecin.as_view(), name="liste_medecins"),
    path("medecins/<int:doctor_id>/", views.DetailMedecin, name="detail_medecin"),
    path("patients/", views.ListPatient.as_view(), name="liste_patients"),
    path(
        "doctor/<int:doctor_id>/",
        views.DetailMedecinn.as_view(),
        name="detail_medecinn",
    ),
    path(
        "classique_patients/",
        views.ListPatientClassic.as_view(),
        name="liste_patients_classique",
    ),
        path(
        "medecins/<int:doctor_id>/modifier/",
        views.ModifierMedecin.as_view(),
        name="modifier_medecin",
    ),
]