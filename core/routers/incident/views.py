from dependency_injector.wiring import Provide, inject
from django.shortcuts import get_object_or_404
from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from django.db.models import Q
from core.common.controllers import BaseTableController
from core.common.pagination import PAGINATION_PARAMS, paginate_queryset
from core.containers import Container
from core.models import Detection, Error, Handling, Sensor

from .serializers import DetectionSerializer, ErrorSerializer, HandlingSerializer

@extend_schema(tags=["Error"])
class ErrorListAPIView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(parameters=PAGINATION_PARAMS, responses=ErrorSerializer(many=True))
    @inject
    def get(
        self,
        request,
        factory_id,
        sensor_id,
        controller: BaseTableController = Provide[Container.base_controller],
    ):
        get_object_or_404(Sensor, pk=sensor_id, factory_id=factory_id)

        base_qs = (
            Error.objects.filter(detections__log__sensor_id=sensor_id)
            .distinct()
            .prefetch_related("detections", "handlings")
        )
        queryset = controller.filter_queryset(base_qs, request.query_params)

        q = request.query_params.get("q", "").strip()
        if q:
            queryset = queryset.filter(
                Q(error_index__icontains=q)
                | Q(error_type__icontains=q)
                | Q(description__icontains=q)
            )

        queryset = paginate_queryset(queryset, request.query_params)
        serializer = ErrorSerializer(
            queryset,
            many=True,
            context={"factory_id": factory_id, "sensor_id": sensor_id},
        )
        return Response({"items": serializer.data})

    @extend_schema(request=ErrorSerializer, responses=ErrorSerializer)
    def post(self, request, factory_id, sensor_id):
        get_object_or_404(Sensor, pk=sensor_id, factory_id=factory_id)
        serializer = ErrorSerializer(
            data=request.data,
            context={"factory_id": factory_id, "sensor_id": sensor_id},
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)

@extend_schema(tags=["Error"])
class ErrorDetailAPIView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(responses=ErrorSerializer)
    def get(self, request, factory_id, sensor_id, pk):
        get_object_or_404(Sensor, pk=sensor_id, factory_id=factory_id)
        instance = get_object_or_404(Error, pk=pk)
        return Response(
            ErrorSerializer(
                instance, context={"factory_id": factory_id, "sensor_id": sensor_id}
            ).data
        )

    @extend_schema(request=ErrorSerializer, responses=ErrorSerializer)
    def patch(self, request, factory_id, sensor_id, pk):
        get_object_or_404(Sensor, pk=sensor_id, factory_id=factory_id)
        instance = get_object_or_404(Error, pk=pk)
        serializer = ErrorSerializer(
            instance,
            data=request.data,
            partial=True,
            context={"factory_id": factory_id, "sensor_id": sensor_id},
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)