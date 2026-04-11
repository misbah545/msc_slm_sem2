from rest_framework import viewsets, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework import status
from django.core.mail import send_mail
from django.conf import settings
from .models import NewsUpdate
from .serializers import NewsUpdateSerializer


class NewsUpdateViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = NewsUpdate.objects.filter(is_active=True).select_related()
    serializer_class = NewsUpdateSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        return NewsUpdate.objects.filter(is_active=True).order_by('-publish_date')


class ContactViewSet(viewsets.ViewSet):
    permission_classes = [permissions.AllowAny]

    @action(detail=False, methods=['post'])
    def send_email(self, request):
        name = request.data.get('name', '')
        email = request.data.get('email', '')
        message = request.data.get('message', '')
        subject = f"Contact Form: {name}"

        try:
            send_mail(
                subject,
                message,
                settings.DEFAULT_FROM_EMAIL,
                [settings.EMAIL_HOST_USER],
                fail_silently=False,
            )
            return Response({'message': 'Email sent successfully!'}, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

