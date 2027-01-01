from django import forms
from django.shortcuts import render, get_object_or_404
from .models import Doctor, Patient
from django.http import HttpResponse
from django.views.generic import DetailView, ListView
from django.urls import reverse_lazy
from django.views.generic import UpdateView

from .forms import DoctorUpdateForm
# def ListMedecin(request):

#     # 1. Récupérer tous les médecins
#     # 2. Trier les médecins selon leur username
#     medecins = Doctor.objects.all().order_by("username")

#     # 3. Préparer les données à transmettre au template
#     context = {"medecins": medecins}

#     # 4. Envoyer les données au fichier HTML
#     return render(request, "AccountApp/list_medecin.html", context)


def bonjour(request, classe):
    """
    Affiche un message de bienvenue.

    request : objet représentant la requête HTTP.
    classe  : valeur récupérée depuis l'URL.
    """

    # Construction dynamique du message
    message = f"Hello {classe}"

    # HttpResponse retourne directement une réponse HTTP au navigateur
    return HttpResponse(message)


# def ListMedecin(request):
#     """
#     Affiche la liste des médecins et leurs spécialités.
#     """

#     # Récupérer tous les médecins depuis la base de données.
#     # prefetch_related permet de récupérer les spécialités
#     # de manière optimisée pour la relation ManyToMany.
#     # order_by('username') trie les médecins par nom d'utilisateur.
#     medecins = Doctor.objects.prefetch_related("specialties").order_by("username")

#     # Transmettre les données au template grâce au dictionnaire context.
#     context = {"medecins": medecins}

#     # render associe les données au fichier HTML
#     # puis retourne le résultat au navigateur.
#     return render(request, "AccountApp/list_medecin.html", context)


def DetailMedecin(request, doctor_id):
    """
    Affiche les informations détaillées d'un médecin.
    """

    # Récupérer le médecin correspondant à l'identifiant reçu.
    # Si le médecin n'existe pas, get_object_or_404 retourne une erreur 404.
    doctor = get_object_or_404(
        Doctor.objects.prefetch_related("specialties"), id=doctor_id
    )

    # Récupérer les rendez-vous associés à ce médecin.
    # select_related('patient') permet de récupérer également
    # les informations du patient lié à chaque rendez-vous.
    rdvs = doctor.appointments.select_related("patient").order_by("appointment_date")

    # Récupérer les patients qui ont déjà un rendez-vous avec ce médecin.
    # distinct() évite d'obtenir plusieurs fois le même patient.
    patients = (
        Patient.objects.filter(appointments__doctor=doctor)
        .distinct()
        .order_by("last_name")
    )

    # Préparer les données destinées au template.
    context = {"ouma": doctor, "rdvs": rdvs, "patients": patients}

    return render(request, "AccountApp/detail_medecin.html", context)


class ListMedecin(ListView):
    """
    Affiche la liste des médecins à l'aide de ListView.
    """

    # Modèle utilisé pour récupérer les données
    model = Doctor

    # Template HTML utilisé pour afficher les médecins
    template_name = "AccountApp/list_medecin.html"

    # Nom de la variable contenant la liste dans le template
    context_object_name = "medecins"

    # Définir l'ordre d'affichage des médecins
    ordering = ["username"]

    def get_queryset(self):
        """
        Personnaliser les objets récupérés par ListView.
        """

        return Doctor.objects.prefetch_related("specialties").order_by("username")


class ListPatient(ListView):
    """
    Affiche la liste de tous les patients.
    """

    # Modèle à partir duquel les données seront récupérées
    model = Patient

    # Template utilisé pour afficher les patients
  #  template_name = "AccountApp/list_patients.html"

    # Nom de la variable utilisée dans le template
   # context_object_name = "patients"

    # Trier les patients par nom
   # ordering = ["last_name"]


class ListPatientClassic(ListView):
    """
    Affiche la liste de tous les patients.
    """

    # Modèle à partir duquel les données seront récupérées
    model = Patient


class DetailMedecinn(DetailView):
    """
    Afficher les détails d'un médecin.
    """

    # Modele utilise pour reecuperer le medecin
    model = Doctor

    # ttemplate HTML qui affiche les informations du medecin
    template_name = "AccountApp/detail_medecin.html"

    # Nom de la variable utilisee dans le fichier HTML
    context_object_name = "ouma"

    # Le paramètre de l'URL s'appelle doctor_id au lieu de pk
    pk_url_kwarg = "doctor_id"

    def get_context_data(self, **kwargs):

        # Récupérer le contexte préparé automatiquement par Django
        context = super().get_context_data(**kwargs)

        # Récupérer le médecin actuellement affiché
        medecin = self.object

        # Récupérer les rendez-vous de ce médecin
        rdvs = medecin.appointments.all()

        # Récupérer les patients ayant un rendez-vous avec ce médecin
        patients = Patient.objects.filter(appointments__doctor=medecin).distinct()

        # Ajouter les rendez-vous et les patients au contexte
        context["rdvs"] = rdvs
        context["patients"] = patients

        # Retourner toutes les données destinées au template
        return context



def AjouterMedecin(request):

    if request.method == "POST":
        form = DoctorForm(request.POST)

        if form.is_valid():
            # Récupérer les données validées
            x = form.cleaned_data["username"]
            first_name = form.cleaned_data["first_name"]
            last_name = form.cleaned_data["last_name"]

            # Créer le médecin
            medecin = Doctor(
                username=x,
                first_name=first_name,
                last_name=last_name,
                email=form.cleaned_data["email"],
                license_number=form.cleaned_data["license_number"],
                phone=form.cleaned_data["phone"],
            )

            # Enregistrer le mot de passe de manière sécurisée
            medecin.set_password(form.cleaned_data["password"])

            medecin.save()

            # Enregistrer les spécialités
            medecin.specialties.set(form.cleaned_data["specialties"])

            return redirect("liste_medecins")

    else: #si le formulaire est invalide
        form = DoctorForm()

    return render(request, "AccountApp/ajouter_medecin.html", {"form": form})   #dans l'examen


class ModifierMedecin(UpdateView):
    """
    Permet de modifier les informations d'un médecin.
    """

    # Modèle à modifier
    model = Doctor

    # Formulaire utilisé
    form_class = DoctorUpdateForm

    # Template HTML
    template_name = "AccountApp/modifier_medecin.html"

    # Nom de la variable utilisée dans le template
    context_object_name = "medecin"

    # Le paramètre de l'URL s'appelle doctor_id
    pk_url_kwarg = "doctor_id"

    # Redirection après la modification
    success_url = reverse_lazy("liste_medecins")

