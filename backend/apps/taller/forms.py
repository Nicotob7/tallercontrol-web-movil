"""Formularios de TallerControl."""
from django import forms

from .models import OrdenTrabajo


class OrdenTrabajoForm(forms.ModelForm):
    """
    Formulario de la orden de trabajo.

    A diferencia del ejemplo entregado en clases, aqui los campos se
    declaran uno por uno en vez de usar fields = '__all__'. Asi el
    formulario no expone campos que no corresponde editar desde la web.
    """

    class Meta:
        model = OrdenTrabajo
        fields = [
            'folio',
            'vehiculo',
            'motivo',
            'kilometraje',
            'estado',
            'mecanico',
            'fecha_ingreso',
            'foto',
        ]
        widgets = {
            'fecha_ingreso': forms.DateInput(
                attrs={'type': 'date'},
                format='%Y-%m-%d',
            ),
            'motivo': forms.TextInput(),
        }

    def clean_kilometraje(self):
        """Valida que el kilometraje no sea un valor imposible."""
        kilometraje = self.cleaned_data.get('kilometraje')
        if kilometraje is not None and kilometraje > 3000000:
            raise forms.ValidationError(
                'El kilometraje ingresado es demasiado alto, revise el dato.'
            )
        return kilometraje


class LoginForm(forms.Form):
    """Formulario de ingreso. Se mantiene igual que en el ejemplo."""

    username = forms.CharField(label='Usuario')
    password = forms.CharField(widget=forms.PasswordInput, label='Contraseña')
