from rest_framework import viewsets
from ..models import Usuario
from ..serializers.usuario import UsuarioSerializer

class UsuarioViewSet(viewsets.ModelViewSet):
    queryset = Usuario.objects.all()
    serializer_class = UsuarioSerializer

from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from api.models import Usuario, Veiculo, Funcionario
from ..serializers.veiculo import VeiculoSerializer
from ..serializers.funcionario import FuncionarioSerializer

@api_view(['GET'])
def perfil_usuario_view(request, cpf):
    if not cpf:
        return Response({'erro': 'CPF obrigatório.'}, status=400)

    try:
        usuario = Usuario.objects.get(cpf=cpf)
        veiculos = Veiculo.objects.filter(usuario=usuario)
        dados = {
            'usuario': {
                'cpf': usuario.cpf,
                'nome': usuario.nome,
                'email': usuario.email,
                'tipo': usuario.tipo,
                'prioridade': usuario.prioridade,
                'foto': usuario.foto,
            },
            'veiculos': [
                {
                    'placa': v.placa,
                    'modelo': v.modelo,
                    'marca': v.marca,
                    'tipo': v.tipo,
                    'imagem_placa': v.imagem_placa
                } for v in veiculos
            ]
        }

        if usuario.tipo == 'funcionario' and hasattr(usuario, 'funcionario'):
            dados['usuario'].update({
                'hierarquia_do_cargo': usuario.funcionario.hierarquia_do_cargo,
                'departamento': usuario.funcionario.departamento
            })

        return Response(dados, status=200)

    except Usuario.DoesNotExist:
        return Response({'erro': 'Usuário não encontrado.'}, status=404)

from rest_framework import status

@api_view(['POST'])
def criar_usuario_view(request):
    dados = request.data

    cpf = dados.get('cpf')
    email = dados.get('email')
    veiculos = dados.get('veiculos')

    if not veiculos or not isinstance(veiculos, list) or len(veiculos) == 0:
        return Response({'erro': 'Pelo menos um veículo deve ser informado'}, status=status.HTTP_400_BAD_REQUEST)

    if Usuario.objects.filter(cpf=cpf).exists():
        return Response({'erro': 'CPF já cadastrado'}, status=status.HTTP_400_BAD_REQUEST)

    if Usuario.objects.filter(email=email).exists():
        return Response({'erro': 'Email já cadastrado'}, status=status.HTTP_400_BAD_REQUEST)

    placas = [v.get('placa') for v in veiculos]
    placas_existentes = Veiculo.objects.filter(placa__in=placas).values_list('placa', flat=True)
    if placas_existentes:
        return Response({'erro': f'Veículo(s) com placa(s) já cadastrada(s): {", ".join(placas_existentes)}'}, status=status.HTTP_400_BAD_REQUEST)

    try:
        usuario = Usuario.objects.create(
            cpf=cpf,
            nome=dados.get('nome'),
            tipo=dados.get('tipo'),
            email=email,
            senha=dados.get('senha'),
            prioridade=dados.get('prioridade'),
            foto=dados.get('foto')
        )

        if usuario.tipo == 'funcionario':
            Funcionario.objects.create(
                usuario=usuario,
                hierarquia_do_cargo=dados.get('hierarquia_do_cargo', ''),
                departamento=dados.get('departamento', '')
            )

        for v in veiculos:
            Veiculo.objects.create(
                placa=v.get('placa'),
                modelo=v.get('modelo'),
                marca=v.get('marca'),
                tipo=v.get('tipo'),
                imagem_placa=v.get('imagem_placa'),
                usuario=usuario
            )

        return Response({'mensagem': 'Usuário e veículos criados com sucesso'}, status=status.HTTP_201_CREATED)

    except Exception as e:
        return Response({'erro': str(e)}, status=status.HTTP_400_BAD_REQUEST)


@api_view(['PUT'])
def atualizar_foto_usuario(request, cpf):
    nova_url = request.data.get('foto')
    if not nova_url:
        return Response({'erro': 'URL da foto não enviada'}, status=400)
    try:
        usuario = Usuario.objects.get(cpf=cpf)
        usuario.foto = nova_url
        usuario.save()
        return Response({'mensagem': 'Foto atualizada', 'url': usuario.foto})
    except Usuario.DoesNotExist:
        return Response({'erro': 'Usuário não encontrado'}, status=404)
    except Exception as e:
        return Response({'erro': str(e)}, status=500)