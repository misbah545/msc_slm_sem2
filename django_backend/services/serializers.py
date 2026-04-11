from rest_framework import serializers
from .models import ChatbotLog, AIPrediction

class AIChatSerializer(serializers.Serializer):
    query = serializers.CharField(max_length=1000)
    order_id = serializers.IntegerField(required=False, allow_null=True)

class ChatbotLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = ChatbotLog
        fields = '__all__'

class AIPredictionSerializer(serializers.ModelSerializer):
    class Meta:
        model = AIPrediction
        fields = '__all__'
