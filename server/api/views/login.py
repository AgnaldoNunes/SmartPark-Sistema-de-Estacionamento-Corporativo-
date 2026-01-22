from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from api.models import Usuario

class LoginView(APIView):
    def post(self, request):
        email = request.data.get('email')
        senha = request.data.get('senha')
        if not email or not senha:
            return Response({'detail': 'Email e senha obrigatórios.'}, status=status.HTTP_400_BAD_REQUEST)
        try:
            usuario = Usuario.objects.get(email=email, senha=senha)
            return Response({'detail':'Usuário foi logado'}, status=status.HTTP_200_OK)
        except Usuario.DoesNotExist:
            return Response({'detail': 'Eamil ou senha inválidos.'}, status=status.HTTP_400_BAD_REQUEST)
        

from rest_framework.decorators import api_view

@api_view(['GET'])
def obter_cpf_por_email_view(request):
    email = request.query_params.get('email')
    if not email:
        return Response({'erro': 'Email é obrigatório.'}, status=status.HTTP_400_BAD_REQUEST)
    try:
        usuario = Usuario.objects.get(email=email)
        return Response({'cpf': usuario.cpf}, status=status.HTTP_200_OK)
    except Usuario.DoesNotExist:
        return Response({'erro': 'Usuário não encontrado.'}, status=status.HTTP_404_NOT_FOUND)
