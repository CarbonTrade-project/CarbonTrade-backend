from django.db import transaction
from rest_framework import serializers
from core.models import User, Factory
from core.routers.facility.serializers import FactorySerializer


class UserSerializer(serializers.ModelSerializer):
    user_id = serializers.CharField(source="id", read_only=True)
    owned_factory_ids = serializers.SlugRelatedField(
        source="owned_factories", many=True, read_only=True, slug_field="factory_index"
    )
    assigned_factory_ids = serializers.SlugRelatedField(
        source="assigned_factories", many=True, read_only=True, slug_field="factory_index"
    )

    class Meta:
        model = User
        fields = [
            "user_id",
            "username",
            "display_name",
            "role",
            "owned_factory_ids",
            "assigned_factory_ids",
            "job_title",
            "telephone",
        ]


class RegisterSerializer(serializers.Serializer):
    username = serializers.CharField(max_length=150)
    password = serializers.CharField(write_only=True, min_length=4)
    display_name = serializers.CharField(required=False, allow_blank=True, default="")
    role = serializers.ChoiceField(choices=["owner", "employee"], default="employee")
    owned_factory_id = serializers.CharField(required=False, allow_blank=True, default="")
    owned_factory_ids = serializers.ListField(
        child=serializers.CharField(), required=False, default=list
    )
    assigned_factory_ids = serializers.ListField(
        child=serializers.CharField(), required=False, default=list
    )
    new_factory = FactorySerializer(required=False, allow_null=True)
    job_title = serializers.CharField(required=False, allow_blank=True, default="")
    telephone = serializers.CharField(required=False, allow_blank=True, default="")

    def validate_username(self, value):
        if User.objects.filter(username=value).exists():
            raise serializers.ValidationError("此帳號名稱已被註冊。")
        return value

    def validate(self, attrs):
        role = attrs.get("role")
        single_owned_id = attrs.get("owned_factory_id", "").strip()
        owned_ids = [fid for fid in attrs.get("owned_factory_ids", []) if str(fid).strip()]
        new_factory = attrs.get("new_factory")

        if new_factory and role != "owner":
            raise serializers.ValidationError(
                {"new_factory": "只有廠區負責人（owner）可以在註冊時建立新工廠。"}
            )

        if role == "owner" and not single_owned_id and not owned_ids and not new_factory:
            raise serializers.ValidationError(
                {"owned_factory_id": "廠區負責人必須選擇現有工廠或建立新工廠。"}
            )

        return attrs

    @transaction.atomic
    def create(self, validated_data):
        single_owned_id = validated_data.pop("owned_factory_id", "").strip()
        owned_ids = list(validated_data.pop("owned_factory_ids", []))
        assigned_ids = validated_data.pop("assigned_factory_ids", [])
        new_factory_data = validated_data.pop("new_factory", None)
        password = validated_data.pop("password")

        if single_owned_id and single_owned_id not in owned_ids:
            owned_ids.append(single_owned_id)

        # 檢查指定的工廠是否存在，以及是否已經有負責人
        factories_to_own = []
        if owned_ids:
            # 加上 select_for_update() 鎖定資料列，防止兩人同時註冊同一廠區
            factories_to_own = list(
                Factory.objects.select_for_update().filter(pk__in=owned_ids)
            )
            found_ids = {f.pk for f in factories_to_own}
            missing_ids = [fid for fid in owned_ids if fid not in found_ids]
            if missing_ids:
                raise serializers.ValidationError(
                    {"owned_factory_id": f"找不到指定的工廠編號：{missing_ids}"}
                )

            # 檢查是否有工廠已經有負責人
            already_owned = [
                f.pk for f in factories_to_own if f.owners.exists()
            ]
            if already_owned:
                raise serializers.ValidationError(
                    {"owned_factory_id": f"工廠 {already_owned} 已經有負責人，無法重複綁定。"}
                )

        if new_factory_data:
            created_factory = FactorySerializer().create(new_factory_data)
            factories_to_own.append(created_factory)

        user = User(**validated_data)
        if not user.display_name:
            user.display_name = user.username
        user.set_password(password)
        user.save()

        if factories_to_own:
            user.owned_factories.add(*factories_to_own)
        if assigned_ids:
            user.assigned_factories.set(Factory.objects.filter(factory_index__in=assigned_ids))
        return user


class UpdateProfileSerializer(serializers.Serializer):
    display_name = serializers.CharField(max_length=100, required=False, allow_blank=False)
    job_title = serializers.CharField(max_length=100, required=False, allow_blank=True)
    telephone = serializers.CharField(max_length=30, required=False, allow_blank=True)
    current_password = serializers.CharField(write_only=True, required=False, allow_blank=True)
    new_password = serializers.CharField(write_only=True, min_length=4, required=False, allow_blank=True)

    def validate(self, attrs):
        new_password = attrs.get("new_password", "").strip()
        if new_password:
            current_password = attrs.get("current_password", "")
            if not current_password or not self.instance.check_password(current_password):
                raise serializers.ValidationError({"current_password": "目前密碼不正確。"})
        return attrs

    def update(self, instance, validated_data):
        if "display_name" in validated_data:
            instance.display_name = validated_data["display_name"].strip()
        if "job_title" in validated_data:
            instance.job_title = validated_data["job_title"].strip()
        if "telephone" in validated_data:
            instance.telephone = validated_data["telephone"].strip()

        new_password = validated_data.get("new_password", "").strip()
        if new_password:
            instance.set_password(new_password)

        instance.save()
        return instance
