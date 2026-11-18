import json
from django.contrib.auth.models import Group, User
from django.db import transaction
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from sistema_escolar_backend.models import Maestros
from sistema_escolar_backend.serializers import MaestroRegistrationSerializer, MaestroSerializer


class MaestrosAll(generics.CreateAPIView):
    permission_classes = (permissions.IsAuthenticated,)

    def get(self, request, *args, **kwargs):
        maestros = (
            Maestros.objects.select_related("user")
            .filter(user__is_active=True)
            .order_by("id")
        )
        lista = MaestroSerializer(maestros, many=True).data
        return Response(lista, status=status.HTTP_200_OK)


class MaestrosView(generics.CreateAPIView):
    def get_permissions(self):
        if self.request.method in ["GET", "PUT", "DELETE"]:
            return [permissions.IsAuthenticated()]
        return []

    def get(self, request, *args, **kwargs):
        maestro_id = request.GET.get("id")
        if not maestro_id:
            return Response(
                {"message": "El parámetro 'id' es requerido."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        maestro = (
            Maestros.objects.select_related("user")
            .filter(id=maestro_id, user__is_active=True)
            .first()
        )
        if not maestro:
            return Response(
                {"message": "Maestro no encontrado."},
                status=status.HTTP_404_NOT_FOUND,
            )

        return Response(MaestroSerializer(maestro).data, status=status.HTTP_200_OK)

    @transaction.atomic
    def post(self, request, *args, **kwargs):
        serializer = MaestroRegistrationSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(
                {
                    "message": "Error de validación en los datos enviados.",
                    "errors": serializer.errors,
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        data = serializer.validated_data
        role = request.data.get("rol") or "maestro"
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

        materias_json = json.dumps(request.data["materias_json"], ensure_ascii=False)

        maestro = Maestros.objects.create(
            user=user,
            id_trabajador=data["id_trabajador"],
            fecha_nacimiento=data["fecha_nacimiento"],
            telefono=data["telefono"].strip(),
            rfc=data["rfc"].upper(),
            cubiculo=data["cubiculo"].strip(),
            edad=data.get("edad"),
            area_investigacion=data["area_investigacion"],
            materias_json=materias_json,
        )
        maestro.save()

        return Response(
            {
                "message": "Maestro creado correctamente",
                "id": maestro.id,
                "data": MaestroSerializer(maestro).data,
            },
            status=status.HTTP_201_CREATED,
        )
