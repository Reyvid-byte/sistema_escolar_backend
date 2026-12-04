from django.contrib.auth.models import Group, User
from django.db import transaction
from django.db.models import Q
from django.utils import timezone
from django.utils import timezone
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from django.contrib.auth.models import Group
from sistema_escolar_backend.models import Alumnos
from sistema_escolar_backend.serializers import AlumnoSerializer, UserSerializer

from sistema_escolar_backend.views.comun import (
    CAMPOS_USUARIO, buscar_perfil, prohibido, respuesta_faltantes, a_fecha, mayusculas, rol_de
)
from sistema_escolar_backend.views.maestros import extraer_materias_payload

ROL = "alumno"
ROL_ADMIN = "administrador"

def puede_gestionar(user, alumno):
    # Un administrador gestiona a cualquier alumno; un alumno solo su propio registro
    return rol_de(user) == ROL_ADMIN or (rol_de(user) == ROL and alumno.user_id == user.id)

class AlumnosAll(generics.CreateAPIView):
    #Obtener todos los alumnos
    # Necesita permisos de autenticación de usuario para poder acceder a la petición
    permission_classes = (permissions.IsAuthenticated,)
    def get(self, request, *args, **kwargs):
        alumnos = Alumnos.objects.filter(user__is_active=True).order_by("id")
        lista = AlumnoSerializer(alumnos, many=True).data
        return Response(lista, 200)

class AlumnosView(generics.CreateAPIView):
    # Permisos por método (sobrescribe el comportamiento default)
    def get_permissions(self):
        if self.request.method in ['GET', 'PUT', 'DELETE']:
            return [permissions.IsAuthenticated()]
        return []  # POST no requiere autenticación

    #Obtener un alumno por id (GET /alumnos/?id=)
    def get(self, request, *args, **kwargs):
        alumno, error = buscar_perfil(Alumnos, request.query_params.get("id"))
        if error:
            return error
        if not puede_gestionar(request.user, alumno):
            return prohibido("No tienes permiso para ver este alumno")
        return Response(AlumnoSerializer(alumno).data, 200)

    #Actualizar datos de un alumno (PUT /alumnos/); el email y la contraseña no se modifican
    @transaction.atomic
    def put(self, request, *args, **kwargs):
        alumno, error = buscar_perfil(Alumnos, request.data.get("id"))
        if error:
            return error
        if not puede_gestionar(request.user, alumno):
            return prohibido("No tienes permiso para editar este alumno")
        error = respuesta_faltantes(request.data, ["first_name", "last_name"])
        if error:
            return error
        try:
            fecha_nacimiento = a_fecha(request.data.get("fecha_nacimiento")) or alumno.fecha_nacimiento
        except ValueError as e:
            return Response({"message": str(e)}, 400)

        alumno.user.first_name = request.data["first_name"]
        alumno.user.last_name = request.data["last_name"]
        alumno.user.save()

        alumno.matricula = request.data.get("matricula", alumno.matricula)
        alumno.curp = request.data.get("curp", alumno.curp)
        alumno.rfc = mayusculas(request.data.get("rfc", alumno.rfc))
        alumno.fecha_nacimiento = fecha_nacimiento
        alumno.edad = request.data.get("edad", alumno.edad)
        alumno.telefono = request.data.get("telefono", alumno.telefono)
        alumno.ocupacion = request.data.get("ocupacion", alumno.ocupacion)
        alumno.update = timezone.now()
        alumno.save()
        return Response({"message": "Alumno actualizado correctamente", "alumno": AlumnoSerializer(alumno).data}, 200)

    #Eliminar por completo un alumno y su usuario (DELETE /alumnos/?id=)
    @transaction.atomic
    def delete(self, request, *args, **kwargs):
        alumno, error = buscar_perfil(Alumnos, request.query_params.get("id"))
        if error:
            return error
        if not puede_gestionar(request.user, alumno):
            return prohibido("No tienes permiso para eliminar este alumno")
        # Al borrar el User se eliminan en cascada su perfil y su token
        alumno.user.delete()
        return Response({"message": "Alumno eliminado correctamente"}, 200)

    #Registrar nuevo usuario alumno
    @transaction.atomic
    def post(self, request, *args, **kwargs):
        user = UserSerializer(data=request.data)
        if user.is_valid():
            error = respuesta_faltantes(request.data, CAMPOS_USUARIO)
            if error:
                return error
            first_name = request.data['first_name']
            last_name = request.data['last_name']
            email = request.data['email']
            password = request.data['password']
            try:
                fecha_nacimiento = a_fecha(request.data.get("fecha_nacimiento"))
            except ValueError as e:
                return Response({"message": str(e)}, 400)
            if User.objects.filter(Q(email=email) | Q(username=email)).exists():
                return Response({"message":"El usuario "+email+" ya está registrado"},400)
            user = User.objects.create( username = email,
                                        email = email,
                                        first_name = first_name,
                                        last_name = last_name,
                                        is_active = True)
            user.set_password(password)
            user.save()

            # El rol lo define el servidor, no el cliente
            group, created = Group.objects.get_or_create(name=ROL)
            group.user_set.add(user)

            alumno = Alumnos.objects.create(user=user,
                                            matricula= request.data.get("matricula"),
                                            curp= mayusculas(request.data.get("curp")),
                                            rfc= mayusculas(request.data.get("rfc")),
                                            fecha_nacimiento= fecha_nacimiento,
                                            edad= request.data.get("edad"),
                                            telefono= request.data.get("telefono"),
                                            ocupacion= request.data.get("ocupacion"))
            return Response({"Alumno creado con ID= ": alumno.id }, 201)
        return Response(user.errors, status=status.HTTP_400_BAD_REQUEST)
