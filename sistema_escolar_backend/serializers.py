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
        fields = '__all__'

    def get_materias_json(self, obj):
        return obj.get_materias()  # Llama al método get_materias del modelo Maestros
        
class AlumnoSerializer(serializers.ModelSerializer):
    user=UserSerializer(read_only=True)
    class Meta:
        model = Alumnos
        fields = "__all__"