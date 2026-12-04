import ast
import json
from django.db import models
from django.contrib.auth.models import User
from rest_framework.authentication import TokenAuthentication

class BearerTokenAuthentication(TokenAuthentication):
    keyword = "Bearer"

# Tabla para los administradores del sistema
class Administradores(models.Model):
    id = models.BigAutoField(primary_key=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=False, blank=False, default=None)
    clave_admin = models.CharField(max_length=255,null=True, blank=True)
    telefono = models.CharField(max_length=255, null=True, blank=True)
    rfc = models.CharField(max_length=255,null=True, blank=True)
    edad = models.IntegerField(null=True, blank=True)
    ocupacion = models.CharField(max_length=255,null=True, blank=True)
    creation = models.DateTimeField(auto_now_add=True, null=True, blank=True)
    update = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return "Perfil del admin "+self.user.first_name+" "+self.user.last_name

def parsear_materias_json(valor):
    """Deserializa materias_json (list, JSON str, literal str o None) a lista limpia."""
    if not valor:
        return []
    if isinstance(valor, list):
        return [m for m in valor if isinstance(m, str) and m]
    if isinstance(valor, str):
        try:
            parsed = json.loads(valor)
        except (ValueError, TypeError):
            try:
                parsed = ast.literal_eval(valor)
            except (ValueError, SyntaxError, TypeError):
                return []
        if isinstance(parsed, list):
            return [m for m in parsed if isinstance(m, str) and m]
    return []


# Tabla con los campos necesarios para un usuario de tipo - Maestro
class Maestros(models.Model):
    AREAS_INVESTIGACION_CHOICES = [
        ("1", "Desarrollo de Software y Arquitecturas Web"),
        ("2", "Inteligencia Artificial y Ciencia de Datos"),
        ("3", "Redes, Ciberseguridad y Sistemas Distribuidos"),
        ("4", "Sistemas Embebidos e Internet de las Cosas (IoT)"),
    ]

    id = models.BigAutoField(primary_key=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=False, blank=False, default=None)
    id_trabajador = models.CharField(max_length=255, null=True, blank=True)
    fecha_nacimiento = models.DateTimeField(auto_now_add=False, null=True, blank=True)
    telefono = models.CharField(max_length=255, null=True, blank=True)
    rfc = models.CharField(max_length=255, null=True, blank=True)
    cubiculo = models.CharField(max_length=255, null=True, blank=True)
    edad = models.IntegerField(null=True, blank=True)
    area_investigacion = models.CharField(
        max_length=255,
        choices=AREAS_INVESTIGACION_CHOICES,
        null=True,
        blank=True,
    )
    materias_json = models.TextField(null=True, blank=True)
    creation = models.DateTimeField(auto_now_add=True, null=True, blank=True)
    update = models.DateTimeField(null=True, blank=True)

    def set_materias(self, materias_list):
        """Serializa el listado de materias a JSON para almacenarlo en BD."""
        self.materias_json = json.dumps(materias_list, ensure_ascii=False)

    def get_materias(self):
        """Deserializa el JSON de materias almacenado en BD."""
        return parsear_materias_json(self.materias_json)

    def __str__(self):
        return "Perfil del maestro " + self.user.first_name + " " + self.user.last_name


# Tabla con los campos necesarios para un usuario de tipo - Alumno
class Alumnos(models.Model):
    id = models.BigAutoField(primary_key=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=False, blank=False, default=None)
    matricula = models.CharField(max_length=255, null=True, blank=True)
    curp = models.CharField(max_length=255, null=True, blank=True)
    rfc = models.CharField(max_length=255, null=True, blank=True)
    fecha_nacimiento = models.DateTimeField(auto_now_add=False, null=True, blank=True)
    edad = models.IntegerField(null=True, blank=True)
    area_investigacion = models.CharField(max_length=255,null=True, blank=True)
    materias_array = models.JSONField(default=list, blank=True)
    creation = models.DateTimeField(auto_now_add=True, null=True, blank=True)
    update = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return "Perfil del maestro "+self.user.first_name+" "+self.user.last_name   

class Alumnos(models.Model):
    id = models.BigAutoField(primary_key=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=False, blank=False, default=None)
    matricula = models.CharField(max_length=255,null=True, blank=True)
    curp = models.CharField(max_length=255,null=True, blank=True)
    rfc = models.CharField(max_length=255,null=True, blank=True)
    fecha_nacimiento = models.DateTimeField(auto_now_add=False, null=True, blank=True)
    edad = models.IntegerField(null=True, blank=True)
    telefono = models.CharField(max_length=255, null=True, blank=True)
    ocupacion = models.CharField(max_length=255,null=True, blank=True)
    creation = models.DateTimeField(auto_now_add=True, null=True, blank=True)
    update = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return "Perfil del alumno "+self.user.first_name+" "+self.user.last_name