from rest_framework import viewsets, permissions
from ai_predictions.models import AIPrediction
from ai_predictions.serializers import AIPredictionSerializer
from google import genai
from google.genai import types
import PIL.Image
import json, re
from django.http import JsonResponse
from rest_framework.views import APIView
from rest_framework.parsers import MultiPartParser
from django.conf import settings

# -------------------------
# AIPrediction ViewSet
# -------------------------
class AIPredictionViewSet(viewsets.ModelViewSet):
    queryset = AIPrediction.objects.all()
    serializer_class = AIPredictionSerializer
    permission_classes = [permissions.IsAuthenticated]  # Only logged-in users can access

    # Optional: filter by order ID
    def get_queryset(self):
        order_id = self.request.query_params.get('order_id')  # type: ignore
        if order_id:
            return self.queryset.filter(order__id=order_id)
        return self.queryset

# -------------------------
# Analyze Item API (GenAI SDK)
# -------------------------
class AnalyzeItemAPI(APIView):
    parser_classes = (MultiPartParser,)
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        image_file = request.FILES.get('image')
        if not image_file:
            return JsonResponse({"status": "error", "message": "No image provided"}, status=400)

        if not getattr(settings, 'GOOGLE_API_KEY', ''):
            return JsonResponse(
                {
                    "status": "error",
                    "message": "AI service is not configured (missing GOOGLE_API_KEY).",
                },
                status=503,
            )

        try:
            client = genai.Client(api_key=settings.GOOGLE_API_KEY)
            # 1. Process Image with Gemini
            img = PIL.Image.open(image_file)
            prompt = """
            Analyze this image and return ONLY a JSON object.
            Check if the item in the image is a wearable clothing item. If the image contains shoes, sandals, slippers, bags, or non-clothing items, return exactly: {"error": "Not a valid clothing item"}
            Otherwise return:
            1. 'color': Choose one from [red, blue, green, black, white, yellow, pink, purple, brown, orange, gray, golden, silver, cyan, magenta, maroon, olive, navy, peach, lavender, teal, beige].
            2. 'clothing_type': Choose one from [T-Shirt, Jeans, shirt, pants, skirt, kurta, pajama, abaya, lahnga, sari, coat, socks, sherwani, hijab].
            """
            # Using the new GenAI SDK
            response = client.models.generate_content(
                model='gemini-2.5-flash',
                contents=[prompt, img],
                config=types.GenerateContentConfig(
                    response_mime_type='application/json',
                    temperature=0,
                ),
            )
            
            # 2. Extract AI data
            # Use regex to find JSON in case the model adds conversational noise
            if not response.text:
                 return JsonResponse({"status": "error", "message": "AI failed to generate a response text"}, status=500)
            
            match = re.search(r'\{.*\}', response.text, re.DOTALL)
            if not match:
                return JsonResponse({"status": "error", "message": "AI failed to generate valid JSON"}, status=500)
                
            data = json.loads(match.group())
            
            if 'error' in data:
                return JsonResponse({"status": "error", "message": data['error']}, status=400)
            
            detected_color = data.get('color', 'unknown')
            detected_type = data.get('clothing_type', 'unknown')
            
            # 3. Calculate Price using provided logic
            final_price = self.calculate_price_tag(detected_type, detected_color)
            
            # 4. THE OUTPUT: Returns all three fields in JSON
            import hashlib
            import time
            temp_hash_val: str = hashlib.md5(f"{detected_type}{detected_color}{time.time()}".encode()).hexdigest()
            # Explicitly type hint as str
            temp_id = temp_hash_val[:10].upper()
            
            return JsonResponse({
                "status": "success",
                "data": {
                    "clothing_type": detected_type.capitalize(),
                    "color": detected_color.capitalize(),
                    "price_tag": f"₹{final_price}",
                    "raw_price": final_price,
                    "temp_qr_data": f"ITEM_{temp_id}"
                }
            })

        except Exception as e:
            import traceback
            traceback.print_exc() # Print full traceback to terminal
            return JsonResponse({"status": "error", "message": f"AI Analysis failed: {str(e)}"}, status=500)

    def calculate_price_tag(self, clothing_type, color):
        base_prices = {
            'sherwani': 1000, 'lahnga': 800, 'sari': 400, 'coat': 300,
            'abaya': 250, 'kurta': 120, 'jeans': 100, 'shirt': 80,
            'pants': 90, 'skirt': 80, 'pajama': 50, 't-shirt': 50,
            'hijab': 40, 'socks': 30
        }
        color_map = {
            'golden': 1.2, 'silver': 1.2, 'white': 1.1, 'black': 1.1, 
            'pink': 1.0, 'purple': 1.0, 'red': 1.0, 'blue': 1.0, 
            'orange': 1.0, 'green': 1.0, 'cyan': 1.0, 'magenta': 1.0, 
            'maroon': 1.0, 'navy': 1.0, 'teal': 1.0, 'gray': 0.9, 
            'brown': 0.9, 'yellow': 0.9, 'olive': 0.9, 'peach': 0.9, 
            'lavender': 0.9, 'beige': 0.9
        }
        
        ctype = clothing_type.lower().strip()
        clr = color.lower().strip()
        base = base_prices.get(ctype, 60)
        multiplier = color_map.get(clr, 1.0)
        
        # Suggested price
        suggested_price = (base * multiplier)
        return int(round(suggested_price / 5.0) * 5)
