import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .models import Item

@csrf_exempt
def items_api(request):
    # 1. GET：透過 ORM 查詢所有資料
    if request.method == "GET":
        items = list(Item.objects.values("id", "name", "description", "created_at"))
        return JsonResponse({"data": items})

    # 2. POST：透過 ORM 建立並寫入資料
    if request.method == "POST":
        body = json.loads(request.body)
        item = Item.objects.create(
            name=body.get("name"),
            description=body.get("description", "")
        )
        return JsonResponse({
            "id": item.id,
            "name": item.name,
            "description": item.description
        }, status=201)