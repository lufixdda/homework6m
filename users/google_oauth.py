from rest_framework.generics import CreateAPIView
from .serializers import OAuthCodeSerializer

class GoogleLoginAPIViev(CreateAPIView):
    serializer_class = OAuthCodeSerializer

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request)
        serializer.is_valid(raise_exception=True)

