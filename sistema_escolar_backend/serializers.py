from django.contrib.auth.models import Group, User
from django.contrib.auth.password_validation import validate_password as django_validate_password
from django.db import transaction
from rest_framework import serializers
from .models import Administradores, Alumnos, Maestros


# Este serializer trae los datos de autenticación de cualquier usuario
class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ("id", "first_name", "last_name", "email")


# Definimos el serializer para administradores
class AdminSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)

    class Meta:
        model = Administradores
        fields = "__all__"


# Definimos el serializer para maestros
class MaestroSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    materias_json = serializers.SerializerMethodField()

    class Meta:
        model = Maestros
        fields = "__all__"

    def get_materias_json(self, obj):
        return obj.get_materias()


# Definimos el serializer para alumnos
class AlumnoSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)

    class Meta:
        model = Alumnos
        fields = "__all__"


class BaseUserRegistrationSerializer(serializers.Serializer):
    """Serializer base DRY para validación y creación segura de usuarios y roles."""

    first_name = serializers.CharField(max_length=150)
    last_name = serializers.CharField(max_length=150)
    email = serializers.EmailField(max_length=40)
    password = serializers.CharField(write_only=True)
    confirmar_password = serializers.CharField(write_only=True, required=False, allow_blank=True)
    fecha_nacimiento = serializers.DateTimeField(
        input_formats=["iso-8601", "%Y-%m-%d", "%Y-%m-%dT%H:%M:%S.%fZ", "%Y-%m-%dT%H:%M:%S"]
    )
    telefono = serializers.CharField(max_length=255)
    rfc = serializers.CharField(min_length=12, max_length=13)

    def validate_email(self, value):
        email = value.strip().lower()
        if User.objects.filter(email__iexact=email).exists() or User.objects.filter(username__iexact=email).exists():
            raise serializers.ValidationError(f"El correo {email} ya está registrado.")
        return email

    def validate_rfc(self, value):
        rfc = value.strip().upper()
        if not rfc.isalnum() or not (12 <= len(rfc) <= 13):
            raise serializers.ValidationError("El RFC debe ser alfanumérico y tener entre 12 y 13 caracteres.")
        return rfc

    def validate(self, attrs):
        confirmar = attrs.pop("confirmar_password", None)
        if confirmar is not None and confirmar != "" and attrs.get("password") != confirmar:
            raise serializers.ValidationError({"confirmar_password": "Las contraseñas no coinciden."})
        return attrs

    def _create_user_with_group(self, validated_data, role_name):
        email = validated_data["email"]
        user = User.objects.create(
            username=email,
            email=email,
            first_name=validated_data["first_name"].strip(),
            last_name=validated_data["last_name"].strip(),
            is_active=True,
        )
        user.set_password(validated_data["password"])
        user.save()

        group, _ = Group.objects.get_or_create(name=role_name)
        group.user_set.add(user)
        return user


class AlumnoRegistrationSerializer(BaseUserRegistrationSerializer):
    """Valida el payload DatosAlumno y crea el usuario + perfil de Alumno."""

    matricula = serializers.CharField(max_length=255)
    curp = serializers.CharField(min_length=18, max_length=18)
    edad = serializers.IntegerField(min_value=15, max_value=120)
    ocupacion = serializers.CharField(max_length=255)

    def validate_matricula(self, value):
        matricula = str(value).strip()
        if not matricula:
            raise serializers.ValidationError("La matrícula es obligatoria.")
        if Alumnos.objects.filter(matricula__iexact=matricula).exists():
            raise serializers.ValidationError(f"La matrícula {matricula} ya está registrada.")
        return matricula

    def validate_curp(self, value):
        curp = value.strip().upper()
        if not curp.isalnum() or len(curp) != 18:
            raise serializers.ValidationError("La CURP debe ser alfanumérica y tener exactamente 18 caracteres.")
        return curp

    @transaction.atomic
    def create(self, validated_data):
        user = self._create_user_with_group(validated_data, "alumno")
        return Alumnos.objects.create(
            user=user,
            matricula=validated_data["matricula"],
            curp=validated_data["curp"],
            rfc=validated_data["rfc"],
            fecha_nacimiento=validated_data["fecha_nacimiento"],
            edad=validated_data["edad"],
            telefono=validated_data["telefono"].strip(),
            ocupacion=validated_data["ocupacion"].strip(),
        )


class MaestroRegistrationSerializer(BaseUserRegistrationSerializer):
    """Valida el payload DatosMaestro y crea el usuario + perfil de Maestro."""

    id_trabajador = serializers.CharField(max_length=255)
    cubiculo = serializers.CharField(max_length=255)
    area_investigacion = serializers.CharField(max_length=255)
    materias_json = serializers.ListField(
        child=serializers.CharField(max_length=255),
        allow_empty=False,
    )
    edad = serializers.IntegerField(required=False, allow_null=True, min_value=18, max_value=120)

    def validate_id_trabajador(self, value):
        id_trabajador = str(value).strip()
        if not id_trabajador:
            raise serializers.ValidationError("El ID de trabajador es obligatorio.")
        if Maestros.objects.filter(id_trabajador__iexact=id_trabajador).exists():
            raise serializers.ValidationError(f"El ID de trabajador {id_trabajador} ya está registrado.")
        return id_trabajador

    def validate_area_investigacion(self, value):
        raw = str(value).strip()
        valid_keys = {k for k, _ in Maestros.AREAS_INVESTIGACION_CHOICES}
        label_to_key = {label.lower(): k for k, label in Maestros.AREAS_INVESTIGACION_CHOICES}

        if raw in valid_keys:
            return raw
        if raw.lower() in label_to_key:
            return label_to_key[raw.lower()]
        raise serializers.ValidationError("Área de investigación inválida.")

    def validate_materias_json(self, value):
        cleaned = []
        seen = set()
        for item in value:
            materia = item.strip()
            if not materia:
                raise serializers.ValidationError("Las materias no pueden estar vacías.")
            if materia not in seen:
                seen.add(materia)
                cleaned.append(materia)
        if not cleaned:
            raise serializers.ValidationError("Debe seleccionar al menos una materia a impartir.")
        return cleaned

    @transaction.atomic
    def create(self, validated_data):
        materias = validated_data.pop("materias_json")
        user = self._create_user_with_group(validated_data, "maestro")
        maestro = Maestros(
            user=user,
            id_trabajador=validated_data["id_trabajador"],
            fecha_nacimiento=validated_data["fecha_nacimiento"],
            telefono=validated_data["telefono"].strip(),
            rfc=validated_data["rfc"],
            cubiculo=validated_data["cubiculo"].strip(),
            edad=validated_data.get("edad"),
            area_investigacion=validated_data["area_investigacion"],
        )
        maestro.set_materias(materias)
        maestro.save()
        return maestro