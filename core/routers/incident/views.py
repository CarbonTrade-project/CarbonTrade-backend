from dependency_injector.wiring import Provide, inject
from django.shortcuts import get_object_or_404
from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from core.common.controllers import BaseTableController
from core.common.pagination import PAGINATION_PARAMS, paginate_queryset
from core.containers import Container
from core.models import Detection, Error, Handling

from .serializers import DetectionSerializer, ErrorSerializer, HandlingSerializer


class ErrorListAPIView(APIView):
    @extend_schema(parameters=PAGINATION_PARAMS, responses=ErrorSerializer(many=True))
    @inject
    def get(
        self,
        request,
        controller: BaseTableController = Provide[Container.base_controller],
    ):
        queryset = controller.filter_queryset(
            Error.objects.all(), request.query_params
        )
        queryset = paginate_queryset(queryset, request.query_params)
        return Response({"items": ErrorSerializer(queryset, many=True).data})

    @extend_schema(request=ErrorSerializer, responses=ErrorSerializer)
    def post(self, request):
        serializer = ErrorSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class ErrorDetailAPIView(APIView):
    @extend_schema(responses=ErrorSerializer)
    def get(self, request, pk):
        instance = get_object_or_404(Error, pk=pk)
        return Response(ErrorSerializer(instance).data)

    @extend_schema(request=ErrorSerializer, responses=ErrorSerializer)
    def patch(self, request, pk):
        instance = get_object_or_404(Error, pk=pk)
        serializer = ErrorSerializer(instance, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)


class DetectionListAPIView(APIView):
    @extend_schema(
        parameters=PAGINATION_PARAMS, responses=DetectionSerializer(many=True)
    )
    @inject
    def get(
        self,
        request,
        controller: BaseTableController = Provide[Container.base_controller],
    ):
        queryset = controller.filter_queryset(
            Detection.objects.all(), request.query_params
        )
        queryset = paginate_queryset(queryset, request.query_params)
        return Response({"items": DetectionSerializer(queryset, many=True).data})

    @extend_schema(request=DetectionSerializer, responses=DetectionSerializer)
    def post(self, request):
        serializer = DetectionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class HandlingListAPIView(APIView):
    @extend_schema(
        parameters=PAGINATION_PARAMS, responses=HandlingSerializer(many=True)
    )
    @inject
    def get(
        self,
        request,
        controller: BaseTableController = Provide[Container.base_controller],
    ):
        queryset = controller.filter_queryset(
            Handling.objects.all(), request.query_params
        )
        queryset = paginate_queryset(queryset, request.query_params)
        return Response({"items": HandlingSerializer(queryset, many=True).data})

    @extend_schema(request=HandlingSerializer, responses=HandlingSerializer)
    def post(self, request):
        serializer = HandlingSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
