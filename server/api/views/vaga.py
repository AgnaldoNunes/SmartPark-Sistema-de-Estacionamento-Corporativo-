from rest_framework import viewsets
from ..models import Vaga
from ..serializers.vaga import VagaSerilizer

class VagaViewSet(viewsets.ModelViewSet):
    queryset = Vaga.objects.all()
    serializer_class = VagaSerilizer