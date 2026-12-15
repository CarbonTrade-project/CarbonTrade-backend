from rest_framework import serializers
from core.models import User, Factory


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
    job_title = serializers.CharField(required=False, allow_blank=True, default="")
    telephone = serializers.CharField(required=False, allow_blank=True, default="")

    def validate_username(self, value):
        if User.objects.filter(username=value).exists():
            raise serializers.ValidationError("此帳號名稱已被註冊。")
        return value

    def create(self, validated_data):
        single_owned_id = validated_data.pop("owned_factory_id", "").strip()
        owned_ids = list(validated_data.pop("owned_factory_ids", []))
        assigned_ids = validated_data.pop("assigned_factory_ids", [])
        password = validated_data.pop("password")

        if single_owned_id and single_owned_id not in owned_ids:
            owned_ids.append(single_owned_id)

        user = User(**validated_data)
        if not user.display_name:
            user.display_name = user.username
        user.set_password(password)
        user.save()

        if owned_ids:
            user.owned_factories.set(Factory.objects.filter(factory_index__in=owned_ids))
        if assigned_ids:
            user.assigned_factories.set(Factory.objects.filter(factory_index__in=assigned_ids))
        return user