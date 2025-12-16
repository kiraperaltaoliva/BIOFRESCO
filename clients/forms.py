from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from clients.models import Cliente, TipoCliente


class ClienteForm(forms.ModelForm):
    class Meta:
        model = Cliente
        fields = [
            'nombre_empresa', 'rut', 'tipo_cliente',
            'nombre_contacto', 'telefono', 'email',
            'direccion', 'ciudad', 'region',
            'requerimientos_especiales', 'formato_caja', 'formato_etiqueta',
            'permite_entregas_flash', 'frecuencia_pedidos', 'activo'
        ]
        widgets = {
            'nombre_empresa': forms.TextInput(attrs={'class': 'form-control'}),
            'rut': forms.TextInput(attrs={'class': 'form-control'}),
            'tipo_cliente': forms.Select(attrs={'class': 'form-select'}),
            'nombre_contacto': forms.TextInput(attrs={'class': 'form-control'}),
            'telefono': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'direccion': forms.TextInput(attrs={'class': 'form-control'}),
            'ciudad': forms.TextInput(attrs={'class': 'form-control'}),
            'region': forms.TextInput(attrs={'class': 'form-control'}),
            'requerimientos_especiales': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'formato_caja': forms.TextInput(attrs={'class': 'form-control'}),
            'formato_etiqueta': forms.TextInput(attrs={'class': 'form-control'}),
            'permite_entregas_flash': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'frecuencia_pedidos': forms.TextInput(attrs={'class': 'form-control'}),
            'activo': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class RegistroForm(UserCreationForm):
    """Formulario de registro antiguo - mantener por compatibilidad"""
    email = forms.EmailField(required=True)
    nombre = forms.CharField(max_length=100, required=True)
    apellido = forms.CharField(max_length=100, required=True)
    telefono = forms.CharField(max_length=20, required=False)
    direccion = forms.CharField(widget=forms.Textarea(attrs={'rows': 3}), required=False)

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2', 'nombre', 'apellido', 'telefono', 'direccion']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Personalizar los labels
        self.fields['username'].label = 'Nombre de usuario'
        self.fields['email'].label = 'Correo electrónico'
        self.fields['password1'].label = 'Contraseña'
        self.fields['password2'].label = 'Confirmar contraseña'
        self.fields['nombre'].label = 'Nombre'
        self.fields['apellido'].label = 'Apellido'
        self.fields['telefono'].label = 'Teléfono'
        self.fields['direccion'].label = 'Dirección'

        # Agregar clases CSS
        for field_name in self.fields:
            self.fields[field_name].widget.attrs.update({'class': 'form-control'})

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        user.first_name = self.cleaned_data['nombre']
        user.last_name = self.cleaned_data['apellido']

        if commit:
            user.save()
            # Crear el perfil de cliente
            Cliente.objects.create(
                usuario=user,
                nombre=self.cleaned_data['nombre'],
                apellido=self.cleaned_data['apellido'],
                email=self.cleaned_data['email'],
                telefono=self.cleaned_data.get('telefono', ''),
                direccion=self.cleaned_data.get('direccion', '')
            )

        return user


class ClienteRegistroForm(forms.Form):
    """Formulario de registro para nuevos clientes - Login por email"""
    email = forms.EmailField(
        label='Correo Electronico',
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'tu@email.com'
        })
    )
    password1 = forms.CharField(
        label='Contrasena',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Minimo 8 caracteres'
        })
    )
    password2 = forms.CharField(
        label='Confirmar Contrasena',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Repite tu contrasena'
        })
    )
    nombre_empresa = forms.CharField(
        label='Nombre de Empresa (opcional)',
        max_length=200,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Solo si eres empresa o negocio'
        })
    )
    tipo_cliente = forms.ChoiceField(
        label='Tipo de Cliente',
        choices=Cliente.TIPO_CHOICES,
        initial='PARTICULAR',
        widget=forms.Select(attrs={
            'class': 'form-select'
        })
    )
    rut = forms.CharField(
        label='RUT',
        max_length=12,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '12.345.678-9'
        })
    )
    nombre_contacto = forms.CharField(
        label='Nombre de Contacto',
        max_length=200,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Nombre de la persona de contacto'
        })
    )
    telefono = forms.CharField(
        label='Telefono',
        max_length=20,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '+56 9 1234 5678'
        })
    )
    direccion = forms.CharField(
        label='Direccion (opcional)',
        max_length=300,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Direccion de entrega'
        })
    )
    ciudad = forms.CharField(
        label='Ciudad (opcional)',
        max_length=100,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Ciudad'
        })
    )
    region = forms.CharField(
        label='Region (opcional)',
        max_length=100,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Region'
        })
    )

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError('Este correo electronico ya esta registrado.')
        if User.objects.filter(username=email).exists():
            raise forms.ValidationError('Este correo electronico ya esta en uso.')
        return email

    def clean_rut(self):
        rut = self.cleaned_data.get('rut')
        if Cliente.objects.filter(rut=rut).exists():
            raise forms.ValidationError('Este RUT ya esta registrado.')
        return rut

    def clean(self):
        cleaned_data = super().clean()
        password1 = cleaned_data.get('password1')
        password2 = cleaned_data.get('password2')

        if password1 and password2:
            if password1 != password2:
                raise forms.ValidationError('Las contrasenas no coinciden.')
            if len(password1) < 8:
                raise forms.ValidationError('La contrasena debe tener al menos 8 caracteres.')

        return cleaned_data

    def save(self):
        """Crear usuario y cliente asociado"""
        email = self.cleaned_data['email']

        # Crear usuario con email como username
        user = User.objects.create_user(
            username=email,
            email=email,
            password=self.cleaned_data['password1']
        )

        # Crear cliente asociado
        cliente = Cliente.objects.create(
            usuario=user,
            nombre_empresa=self.cleaned_data.get('nombre_empresa', ''),
            rut=self.cleaned_data['rut'],
            tipo_cliente=self.cleaned_data.get('tipo_cliente', 'PARTICULAR'),
            nombre_contacto=self.cleaned_data['nombre_contacto'],
            telefono=self.cleaned_data['telefono'],
            email=email,
            direccion=self.cleaned_data.get('direccion', ''),
            ciudad=self.cleaned_data.get('ciudad', ''),
            region=self.cleaned_data.get('region', ''),
            activo=True
        )

        return user, cliente
