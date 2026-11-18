from django.contrib.auth.models import Group, User
from django.db import transaction
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from sistema_escolar_backend.models import Alumnos
from sistema_escolar_backend.serializers import AlumnoRegistrationSerializer, AlumnoSerializer


class AlumnosAll(generics.CreateAPIView):
    permission_classes = (permissions.IsAuthenticated,)

    def get(self, request, *args, **kwargs):
        alumnos = (
            Alumnos.objects.select_related("user")
            .filter(user__is_active=True)
            .order_by("id")
        )
        lista = AlumnoSerializer(alumnos, many=True).data
        return Response(lista, status=status.HTTP_200_OK)


class AlumnosView(generics.CreateAPIView):
    def get_permissions(self):
        if self.request.method in ["GET", "PUT", "DELETE"]:
            return [permissions.IsAuthenticated()]
        return []

    def get(self, request, *args, **kwargs):
        alumno_id = request.GET.get("id")
        if not alumno_id:
            return Response(
                {"message": "El parámetro 'id' es requerido."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        alumno = (
            Alumnos.objects.select_related("user")
            .filter(id=alumno_id, user__is_active=True)
            .first()
        )
        if not alumno:
            return Response(
                {"message": "Alumno no encontrado."},
                status=status.HTTP_404_NOT_FOUND,
            )

        return Response(AlumnoSerializer(alumno).data, status=status.HTTP_200_OK)

    @transaction.atomic
    def post(self, request, *args, **kwargs):
        serializer = AlumnoRegistrationSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(
                {
                    "message": "Error de validación en los datos enviados.",
                    "errors": serializer.errors,
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        data = serializer.validated_data
        role = request.data.get("rol") or "alumno"
        email = data["email"]

        user = User.objects.create(
            username=email,
            email=email,
            first_name=data["first_name"].strip(),
            last_name=data["last_name"].strip(),
            is_active=True,
        )
        user.set_password(data["password"])
        user.save()

        group, _ = Group.objects.get_or_create(name=role)
        group.user_set.add(user)

        alumno = Alumnos.objects.create(
            user=user,
            matricula=data["matricula"],
            curp=data["curp"].upper(),
            rfc=data["rfc"].upper(),
            fecha_nacimiento=data["fecha_nacimiento"],
            edad=data["edad"],
            telefono=data["telefono"].strip(),
            ocupacion=data["ocupacion"].strip(),
        )
        alumno.save()

        return Response(
            {
                "message": "Alumno creado correctamente",
                "id": alumno.id,
                "data": AlumnoSerializer(alumno).data,
            },
            status=status.HTTP_201_CREATED,
        )
