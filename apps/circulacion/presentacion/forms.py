from django import forms

from apps.common.choices import TipoGarantia


class EntregaPrestamoForm(forms.Form):

    # Las opciones salen de la fuente única (apps/common/choices.py), la misma
    # que valida registrar_entrega() y guarda el modelo Prestamo.
    garantia_tipo = forms.ChoiceField(
        choices=TipoGarantia.choices,
        label="Tipo de garantía"
    )

    garantia_detalle = forms.CharField(
        required=False,
        label="Detalle de la garantía",
        widget=forms.TextInput(attrs={
            "placeholder": "Especificar si seleccionó Otro"
        })
    )

    descripcion_condicion = forms.CharField(
        label="Estado físico del artículo",
        widget=forms.Textarea(attrs={
            "rows": 3,
            "placeholder": "Describe el estado del artículo al momento de la entrega"
        })
    )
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