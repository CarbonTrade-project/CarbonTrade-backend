from dependency_injector.wiring import Provide, inject
from django.shortcuts import get_object_or_404
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from core.common.controllers import BaseTableController
from core.common.pagination import PAGINATION_PARAMS, paginate_queryset
from core.containers import Container
from core.models import Employee, Factory

from .serializers import EmployeeSerializer, FactorySerializer


class FactoryListAPIView(APIView):
    @extend_schema(
        parameters=PAGINATION_PARAMS
        + [
            OpenApiParameter(name="factory_index", type=str, description="工廠編號"),
            OpenApiParameter(name="name", type=str, description="工廠名稱"),
            OpenApiParameter(name="purpose", type=str, description="用途"),
        ],
        responses=FactorySerializer(many=True),
    )
    @inject
    def get(
        self,
        request,
        controller: BaseTableController = Provide[Container.base_controller],
    ):
        queryset = controller.filter_queryset(
            Factory.objects.all(), request.query_params
        )
        queryset = paginate_queryset(queryset, request.query_params)
        serializer = FactorySerializer(queryset, many=True)
        return Response(serializer.data)

    @extend_schema(request=FactorySerializer, responses=FactorySerializer)
    def post(self, request):
        serializer = FactorySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class FactoryDetailAPIView(APIView):
    @extend_schema(responses=FactorySerializer)
    def get(self, request, pk):
        instance = get_object_or_404(Factory, pk=pk)
        serializer = FactorySerializer(instance)
        return Response(serializer.data)

    @extend_schema(request=FactorySerializer, responses=FactorySerializer)
    def put(self, request, pk):
        instance = get_object_or_404(Factory, pk=pk)
        serializer = FactorySerializer(instance, data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    @extend_schema(request=FactorySerializer, responses=FactorySerializer)
    def patch(self, request, pk):
        instance = get_object_or_404(Factory, pk=pk)
        serializer = FactorySerializer(instance, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    @extend_schema(responses={204: None})
    def delete(self, request, pk):
        instance = get_object_or_404(Factory, pk=pk)
        instance.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class EmployeeListAPIView(APIView):
    @extend_schema(
        parameters=PAGINATION_PARAMS, responses=EmployeeSerializer(many=True)
    )
    @inject
    def get(
        self,
        request,
        controller: BaseTableController = Provide[Container.base_controller],
    ):
        queryset = controller.filter_queryset(
            Employee.objects.all(), request.query_params
        )
        queryset = paginate_queryset(queryset, request.query_params)
        return Response(EmployeeSerializer(queryset, many=True).data)

    @extend_schema(request=EmployeeSerializer, responses=EmployeeSerializer)
    def post(self, request):
        serializer = EmployeeSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class EmployeeDetailAPIView(APIView):
    @extend_schema(responses=EmployeeSerializer)
    def get(self, request, pk):
        instance = get_object_or_404(Employee, pk=pk)
        return Response(EmployeeSerializer(instance).data)

    @extend_schema(request=EmployeeSerializer, responses=EmployeeSerializer)
    def put(self, request, pk):
        instance = get_object_or_404(Employee, pk=pk)
        serializer = EmployeeSerializer(instance, data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    @extend_schema(responses={204: None})
    def delete(self, request, pk):
        get_object_or_404(Employee, pk=pk).delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
