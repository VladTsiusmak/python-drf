from rest_framework import serializers

from apps.pizza.models import PizzaModel


class PizzaSerializer(serializers.ModelSerializer):
    class Meta:
        model = PizzaModel
        fields = ('id', 'name', 'size', 'price', 'day', 'updated_at', 'created_at')

    def create(self, validated_data):
        return PizzaModel.objects.create(**validated_data, pizza_shop_id=1)

class PizzaPhotoSerializer(serializers.ModelSerializer):
    class Meta:
        model = PizzaModel
        fields = ('photo',)


class PizzaResponseSerializer(serializers.Serializer):
    details = serializers.CharField(default='hello')