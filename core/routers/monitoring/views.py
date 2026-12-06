from dependency_injector.wiring import Provide, inject
from django.shortcuts import get_object_or_404
from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from core.common.controllers import BaseTableController
from core.common.pagination import PAGINATION_PARAMS, paginate_queryset
from core.containers import Container
from core.models import Log, Sensor, SensorData

from .serializers import LogSerializer, SensorDataSerializer, SensorSerializer


class SensorListAPIView(APIView):
    @extend_schema(parameters=PAGINATION_PARAMS, responses=SensorSerializer(many=True))
    @inject
    def get(
        self,
        request,
        controller: BaseTableController = Provide[Container.base_controller],
    ):
        queryset = controller.filter_queryset(
            Sensor.objects.all(), request.query_params
        )
        queryset = paginate_queryset(queryset, request.query_params)
        serializer = SensorSerializer(queryset, many=True)
        return Response(serializer.data)

    @extend_schema(request=SensorSerializer, responses=SensorSerializer)
    def post(self, request):
        serializer = SensorSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class SensorDetailAPIView(APIView):
    @extend_schema(responses=SensorSerializer)
    def get(self, request, pk):
        instance = get_object_or_404(Sensor, pk=pk)
        return Response(SensorSerializer(instance).data)

    @extend_schema(request=SensorSerializer, responses=SensorSerializer)
    def put(self, request, pk):
        instance = get_object_or_404(Sensor, pk=pk)
        serializer = SensorSerializer(instance, data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    @extend_schema(responses={204: None})
    def delete(self, request, pk):
        get_object_or_404(Sensor, pk=pk).delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class SensorDataListAPIView(APIView):
    @extend_schema(
        parameters=PAGINATION_PARAMS, responses=SensorDataSerializer(many=True)
    )
    @inject
    def get(
        self,
        request,
        controller: BaseTableController = Provide[Container.base_controller],
    ):
        queryset = controller.filter_queryset(
            SensorData.objects.all(), request.query_params
        )
        queryset = paginate_queryset(queryset, request.query_params)
        return Response(SensorDataSerializer(queryset, many=True).data)


class LogListAPIView(APIView):
    @extend_schema(parameters=PAGINATION_PARAMS, responses=LogSerializer(many=True))
    @inject
    def get(
        self,
        request,
        controller: BaseTableController = Provide[Container.base_controller],
    ):
        queryset = controller.filter_queryset(Log.objects.all(), request.query_params)
        queryset = paginate_queryset(queryset, request.query_params)
        return Response(LogSerializer(queryset, many=True).data)
