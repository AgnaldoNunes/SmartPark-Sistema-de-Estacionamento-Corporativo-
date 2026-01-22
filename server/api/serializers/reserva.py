from rest_framework import serializers
from api.models import Reserva, Veiculo, Credencial, Vaga

class CriarReservaSerializer(serializers.Serializer):
    cpf = serializers.CharField()
    data = serializers.DateField()
    tipo = serializers.ChoiceField(choices=[('eventual', 'Eventual'), ('recorrente', 'Recorrente')])
    veiculo = serializers.CharField()
    vaga = serializers.CharField()
    status = serializers.CharField(default='ativa', required=False)

class VeiculoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Veiculo
        fields = ['placa', 'tipo'] 

class CredencialSerializer(serializers.ModelSerializer):
    class Meta:
        model = Credencial
        fields = ['id', 'qrcode', 'status']

class VagaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Vaga
        fields = ['tipo', 'localizacao']  

class ReservaDetalhesSerializer(serializers.ModelSerializer):
    veiculo = VeiculoSerializer()
    credencial = CredencialSerializer()
    vaga = VagaSerializer()

    class Meta:
        model = Reserva
        fields = ['id', 'tipo', 'status', 'data', 'veiculo', 'credencial', 'vaga']
