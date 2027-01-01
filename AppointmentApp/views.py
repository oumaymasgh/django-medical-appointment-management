from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse, reverse_lazy
from django.views.decorators.http import require_POST
from django.views.generic import UpdateView,DeleteView,ListView,DetailView,CreateView
from .forms import AppointmentForm
from AccountApp.models import Patient
from .models import Appointment, Status


def ListeRdvParStatut(request, status):
    """
    Affiche les rendez-vous selon le statut fourni dans l'URL.
    """

    # Faire correspondre les valeurs textuelles de l'URL
    # aux valeurs réellement enregistrées dans la base de données.
    correspondance_statuts = {
        "en-attente": Status.PENDING,
        "confirme": Status.CONFIRMED,
        "annule": Status.CANCELLED,
    }

    # Vérifier que le statut reçu est autorisé.
    if status not in correspondance_statuts:
        raise Http404("Statut de rendez-vous inconnu.")

    # Récupérer la valeur réelle du statut.
    statut_db = correspondance_statuts[status]

    # select_related charge le médecin et le patient
    # associés à chaque rendez-vous.
    rdvs = (
        Appointment.objects.filter(status=statut_db)
        .select_related("doctor", "patient")
        .order_by("appointment_date")
    )

    # Récupérer le libellé lisible du statut.
    statut_label = Status(statut_db).label

    context = {"rdvs": rdvs, "statut": statut_label}

    return render(request, "AppointmentApp/list_rdv_status.html", context)


def DetailRdv(request, patient_id, rdv_id):
    """
    Affiche les détails d'un rendez-vous
    appartenant au patient indiqué dans l'URL.
    """

    # Vérifier l'identifiant du rendez-vous et celui du patient
    # évite d'afficher le rendez-vous d'un autre patient.
    rdv = get_object_or_404(
        Appointment.objects.select_related("doctor", "patient"),
        id=rdv_id,
        patient_id=patient_id,
    )

    return render(request, "AppointmentApp/detail_rdv_patient.html", {"rdv": rdv})


def MesRdv(request, patient_id):
    """
    Affiche tous les rendez-vous du patient sélectionné.
    """

    # Si le patient n'existe pas, retourner une erreur 404.
    patient = get_object_or_404(Patient, id=patient_id)

    # Récupérer les rendez-vous du patient, triés par date.
    rdvs = (
        Appointment.objects.filter(patient=patient)
        .select_related("doctor")
        .order_by("appointment_date")
    )

    context = {"patient": patient, "rdvs": rdvs}

    return render(request, "AppointmentApp/mes_rdv.html", context)


class UpdateRdv(UpdateView):
    """
    Permet de modifier un rendez-vous avec UpdateView.
    """

    model = Appointment
    template_name = "AppointmentApp/update_rdv.html"
    context_object_name = "rdv"
    pk_url_kwarg = "rdv_id"

    # Le statut n'est volontairement pas inclus.
    fields = ["appointment_date", "reason"]

    def get_queryset(self):
        """
        Limiter la modification aux rendez-vous en attente
        du patient indiqué dans l'URL.
        """
        patient = get_object_or_404(Patient, id=self.kwargs["patient_id"])
        return Appointment.objects.filter(patient=patient, status=Status.PENDING)

    def get_success_url(self):
        """
        Après la modification, retourner à la liste
        des rendez-vous du patient.
        """
        return reverse("mes_rdv", kwargs={"patient_id": self.kwargs["patient_id"]})

class DeleteRdv(DeleteView):
    model= Appointment
    template_name = "AppointmentApp/delete_rdv.html"
    context_object_name = "rdv"
    pk_url_kwarg = "rdv_id"
    success_url = reverse_lazy("liste_patients")
    def get_queryset(self):
        return Appointment.objects.filter(patient_id=self.kwargs["patient_id"])
class ListeRdv(ListView):
    model = Appointment
    template_name = "AppointmentApp/list_rdv.html"
    context_object_name = "rdvs"
    def get_queryset(self):
        return Appointment.objects.select_related("doctor", "patient").order_by("appointment_date")
class DetailRdvGenerique(DetailView):
    model = Appointment
    template_name = "AppointmentApp/detail_rdv.html"
    context_object_name = "rdv"
class PrendreRdv(CreateView):
    model = Appointment
    template_name = "AppointmentApp/prendre_rdv.html"
    form_class = AppointmentForm
    def form_valid(self,form):
        form.instance.patient = get_object_or_404(Patient, id=self.kwargs["patient_id"])
        form.instance.status = Status.PENDING
        return super().form_valid(form)
    def get_success_url(self):
        return reverse("mes_rdv", kwargs={"patient_id": self.kwargs["patient_id"]})

@require_POST
def AnnulerRdv(request, patient_id, rdv_id):
    """
    Annule un rendez-vous du patient (requête POST uniquement).
    """
    rdv = get_object_or_404(Appointment, id=rdv_id, patient_id=patient_id)
    rdv.status = Status.CANCELLED
    rdv.save(update_fields=["status", "updated_at"])
    return redirect("mes_rdv", patient_id=patient_id)