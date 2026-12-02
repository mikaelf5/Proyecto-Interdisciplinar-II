from django import forms

from apps.circulacion.models import Solicitud
from apps.common.choices import TipoGarantia


class SolicitudForm(forms.ModelForm):

    class Meta:
        model = Solicitud

        fields = [
            "item_id",
            "categoria_id",
            "fecha_inicio",
            "fecha_fin",
            "finalidad",
        ]

        widgets = {
            "fecha_inicio": forms.DateInput(attrs={"type": "date"}),
            "fecha_fin": forms.DateInput(attrs={"type": "date"}),
            "finalidad": forms.Textarea(attrs={"rows": 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.initial.get("item_id"):
            self.fields["item_id"].widget = forms.HiddenInput()
            self.fields["categoria_id"].widget = forms.HiddenInput()

class EntregaPrestamoForm(forms.Form):

    # Las opciones salen de la fuente única (apps/common/choices.py), la misma
    # que valida registrar_entrega() y guarda el modelo Prestamo.
    garantia_tipo = forms.ChoiceField(
        choices=TipoGarantia.choices,
        label="Tipo de garantía"
    )

    # Solo aplica con «Otro»: la plantilla la muestra únicamente en ese caso.
    garantia_detalle = forms.CharField(
        required=False,
        label="¿Qué documento deja el solicitante?",
        help_text=(
            "Obligatorio si eligió «Otro». Escribe qué documento queda en "
            "garantía y su número."
        ),
        widget=forms.TextInput(attrs={
            "placeholder": "Ej.: Licencia de conducir N.º Q12345678"
        })
    )

    terminos_aceptados = forms.BooleanField(
        required=True,
        label="Acepto los términos y condiciones"
    )

    descripcion_condicion = forms.CharField(
        label="Estado físico del artículo",
        widget=forms.Textarea(attrs={
            "rows": 3,
            "placeholder": "Describe el estado del artículo al momento de la entrega"
        })
    )

    def clean(self):
        datos = super().clean()
        tipo = datos.get("garantia_tipo")
        detalle = (datos.get("garantia_detalle") or "").strip()
        if tipo == TipoGarantia.OTRO and not detalle:
            self.add_error(
                "garantia_detalle",
                "Escribe qué documento deja el solicitante y su número.",
            )
        elif tipo != TipoGarantia.OTRO:
            # Con DNI o carné el tipo ya dice qué se dejó: no se guarda texto suelto.
            datos["garantia_detalle"] = ""
        return datos
class DevolucionForm(forms.Form):

    descripcion_condicion = forms.CharField(
        label="Estado físico del artículo",
        widget=forms.Textarea(attrs={
            "rows": 3,
            "placeholder": "Describe el estado del artículo al momento de la devolución"
        })
    )

    garantia_devuelta = forms.BooleanField(
        required=False,
        label="Se devolvió la garantía al usuario"
    )

    item_daniado = forms.BooleanField(
        required=False,
        label="El artículo presenta daños"
    )
class RenovarPrestamoForm(forms.Form):
    nueva_hora_fin = forms.TimeField(
        label="Nueva hora de devolución",
        input_formats=["%H:%M"],
        widget=forms.TimeInput(
            format="%H:%M",
            attrs={
                "type": "time",
                "class": "form-control",
                "required": True,
            }
        )
    )