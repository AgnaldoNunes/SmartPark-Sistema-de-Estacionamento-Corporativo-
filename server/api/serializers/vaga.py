from rest_framework import serializers
from ..models import Vaga

class VagaSerilizer(serializers.ModelSerializer):
    class Meta:
        model = Vaga
        fields = '__all__'