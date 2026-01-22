from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from api.models import Notificacao
from api.serializers.notificacao import NotificacaoSerializer

@api_view(['GET'])
def listar_notificacoes_usuario(request):
    cpf = request.query_params.get('cpf')

    if not cpf:
        return Response({'erro': 'CPF do usuário é obrigatório.'}, status=status.HTTP_400_BAD_REQUEST)

    try:
        notificacoes = Notificacao.objects.filter(usuario__cpf=cpf).order_by('-data_hora')
        serializer = NotificacaoSerializer(notificacoes, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)
    except Exception as e:
        return Response({'erro': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
