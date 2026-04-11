from rest_framework import viewsets, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import ChatbotLog, AIPrediction
from .serializers import ChatbotLogSerializer, AIPredictionSerializer, AIChatSerializer
from accounts.models import User
from django.utils import timezone
from django.conf import settings
from typing import Any, cast
from rest_framework.request import Request

# -------------------------
# AI Chat ViewSet
# -------------------------
class AIChatViewSet(viewsets.ViewSet):
    permission_classes = [permissions.IsAuthenticated]

    @action(detail=False, methods=['post'])
    def send_message(self, request):
        serializer = AIChatSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=400)

        data = cast(dict[str, Any], serializer.validated_data)
        query = str(data.get('query', ''))
        order_id = data.get('order_id')

        query_lower = query.lower()
        
        # Determine if query is about tracking/orders
        if any(word in query_lower for word in ['track', 'order', 'status', 'where', 'delivered', 'pending', 'processing']):
            from orders.models import Order
            active_orders = Order.objects.filter(customer=request.user).exclude(status__in=['DELIVERED', 'CANCELLED']).order_by('-order_date')
            if active_orders.exists():
                ai_response = "Here is the status of your active orders:\n"
                for order in active_orders:
                    ai_response += (
                        f"🔹 Order #{getattr(order, 'id', '')}: "
                        f"{getattr(order, 'status', '')} "
                        f"(Total: ₹{getattr(order, 'total_amount', '')})\n"
                    )
                ai_response += "\nYou can view more details in your 'My Orders' section."
            else:
                ai_response = "You currently have no active orders. Would you like to schedule a pickup?"
        elif 'price' in query_lower or 'cost' in query_lower or 'how much' in query_lower:
            ai_response = "Our pricing starts at ₹20 per piece for standard wash. Dry cleaning starts at ₹80. You can use our AI Price Estimator for a precise quote!"
        else:
            try:
                # Basic integration with LLM if general query, reusing genai from ai_predictions or basic response
                from google import genai
                if not getattr(settings, 'GOOGLE_API_KEY', ''):
                    raise RuntimeError('Missing GOOGLE_API_KEY')
                client = genai.Client(api_key=settings.GOOGLE_API_KEY)
                prompt = f"You are a helpful customer support agent for Smart Laundry application. The user asks: '{query}'. Provide a short and professional helpful response."
                response = client.models.generate_content(
                    model='gemini-2.5-flash',
                    contents=[prompt],
                )
                ai_response = response.text if response.text else "I am here to help you with laundry services."
            except Exception as e:
                ai_response = "Thank you for your query! I specialize in laundry care, how can I assist you with your garments today?"


        # Save to log
        ChatbotLog.objects.create(
            customer=request.user,
            query=query,
            response=ai_response,
            sentiment='POSITIVE'  # Mock
        )

        return Response({
            'response': ai_response,
            'sentiment': 'POSITIVE'
        })


# -------------------------
# ChatbotLog ViewSet
# -------------------------
class ChatbotLogViewSet(viewsets.ModelViewSet):
    queryset = ChatbotLog.objects.all()
    serializer_class = ChatbotLogSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return self.queryset.filter(customer=self.request.user)


# -------------------------
# AIPrediction ViewSet
# -------------------------
class AIPredictionViewSet(viewsets.ModelViewSet):
    queryset = AIPrediction.objects.all()
    serializer_class = AIPredictionSerializer
    permission_classes = [permissions.IsAuthenticated]

    # Optional: filter by order
    def get_queryset(self):
        request = cast(Request, self.request)
        order_id = request.query_params.get('order_id')
        qs = self.queryset
        if order_id:
            qs = qs.filter(order__id=order_id)
        return qs
