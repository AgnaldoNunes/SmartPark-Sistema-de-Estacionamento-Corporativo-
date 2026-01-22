from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from api.services.mapa import criar_vaga, ler_vaga, atualizar_vaga, deletar_vaga, listar_vagas_dia, listar_todos_registros_mapa

# class MapaView(APIView):
#     def get(self, request, vaga_id):
#         vaga = ler_vaga(vaga_id)
#         if vaga:
#             return Response(vaga)
#         return Response({'erro': 'Vaga não encontrada'}, status=status.HTTP_404_NOT_FOUND)

#     def post(self, request, vaga_id):
#         # Recebe os dados do body
#         try:
#             criar_vaga(
#                 vaga_id=vaga_id,
#                 status=request.data['status'],
#                 tipo=request.data['tipo'],
#                 placa=request.data.get('placa', ''),
#                 cpf=request.data.get('cpf', ''),
#                 hora_entrada=request.data.get('hora_entrada', '')
#             )
#             return Response({'msg': 'Vaga criada'}, status=status.HTTP_201_CREATED)
#         except ValueError as e:
#             return Response({'erro': str(e)}, status=status.HTTP_400_BAD_REQUEST)

#     def put(self, request, vaga_id):
#         # Atualiza dados da vaga
#         try:
#             ok = atualizar_vaga(vaga_id, request.data)
#             if ok:
#                 return Response({'msg': 'Vaga atualizada'})
#             return Response({'erro': 'Vaga não encontrada'}, status=status.HTTP_404_NOT_FOUND)
#         except ValueError as e:
#             return Response({'erro': str(e)}, status=status.HTTP_400_BAD_REQUEST)

#     def delete(self, request, vaga_id):
#         deletar_vaga(vaga_id)
#         return Response({'msg': 'Vaga removida'})

# no Redis:

# from rest_framework.decorators import api_view
# from api.services.mapa import ler_vaga, criar_vaga, atualizar_vaga, deletar_vaga
# import json

# @api_view(['GET'])
# def listar_vagas_redis_view(request):
#     """
#     Lista todas as vagas do Redis (use KEYS ou SCAN para pegar todas).
#     """
#     from api.utils.redis_client import redis_client
#     keys = redis_client.keys("vaga:*")
#     vagas = []
#     for key in keys:
#         vaga_id = key.decode().split(":")[1]
#         data = redis_client.get(key)
#         if data:
#             vaga = json.loads(data)
#             vaga['id'] = vaga_id
#             vagas.append(vaga)
#     return Response(vagas)

# @api_view(['GET'])
# def vaga_redis_view(request, vaga_id):
#     vaga = ler_vaga(vaga_id)
#     if not vaga:
#         return Response({'erro': 'Vaga não encontrada'}, status=status.HTTP_404_NOT_FOUND)
#     return Response(vaga)


# backend/api/views/mapa.py

from rest_framework.decorators import api_view
from api.models import Vaga, Reserva
from api.services.mapa import criar_vaga
from api.utils.redis_client import redis_client

def deletar_vaga(vaga_id):
    redis_client.delete(f"vaga:{vaga_id}")

# @api_view(['POST'])
# def sync_mapa_view(request):
#     # Limpa as vagas antigas do Redis
#     for vaga in Vaga.objects.all():
#         deletar_vaga(vaga.localizacao)

#     # Pega todos os dados atuais do SQL
#     for vaga in Vaga.objects.all():
#         print(4)
#         vaga_id = vaga.localizacao
#         # status = vaga.status
#         tipo = vaga.tipo
#         # Pega reserva ativa nessa vaga (se houver)
#         reserva = Reserva.objects.filter(vaga=vaga).order_by('-data_hora_entrada').first()
#         if reserva:
#             placa = reserva.veiculo.placa if reserva.veiculo else None
#             cpf = reserva.usuario.cpf if reserva.usuario else None
#             hora_entrada = reserva.data_hora_entrada.isoformat() if reserva.data_hora_entrada else None
#         else:
#             placa = None
#             cpf = None
#             hora_entrada = None

#         # Atualiza no Redis
#         # criar_vaga(
#         #     vaga_id,
#         #     status,
#         #     tipo,
#         #     placa,
#         #     cpf,
#         #     hora_entrada
#         # )
#         criar_vaga(
#             vaga.localizacao,
#             status,
#             tipo,
#             placa,
#             cpf,
#             hora_entrada
#         )
#     return Response({"msg": "Mapa sincronizado do SQL para Redis."})

# backend/api/views/mapa.py

# from api.services.mapa import ler_vaga
# from api.models import Vaga

# @api_view(['GET'])
# def listar_mapa_view(request):
#     data = request.GET.get('data')
#     if not data:
#         return Response({'erro': 'Informe o parâmetro data (YYYY-MM-DD)'}, status=400)

#     vagas = []
#     for vaga in Vaga.objects.all():
#         vaga_id = vaga.localizacao
#         dados = ler_vaga(vaga_id, data)
#         if dados:
#             dados['vaga_id'] = vaga_id
#             vagas.append(dados)
#     return Response(vagas)

# from api.models import Vaga
# from api.services.mapa import ler_vaga

# @api_view(['GET'])
# def listar_mapa_por_dia_view(request):
#     data = request.GET.get('data')
#     if not data:
#         # Data de hoje
#         from datetime import date
#         data = date.today().strftime("%Y-%m-%d")
#     vagas_sql = Vaga.objects.all()
#     vagas = []
#     for vaga in vagas_sql:
#         vaga_id = vaga.localizacao
#         redis_info = ler_vaga(vaga_id, data)
#         if redis_info:
#             redis_info['vaga_id'] = vaga_id
#             vagas.append(redis_info)
#         else:
#             # Monta default para vaga livre
#             vagas.append({
#                 'vaga_id': vaga_id,
#                 'status': 'disponivel',
#                 'placa': None,
#                 'cpf': None,
#                 'hora_entrada': None,
#                 'tipo': getattr(vaga, 'tipo', None),
#                 'data': data
#             })
#     return Response(vagas)

# backend/api/views/mapa.py

from api.models import Vaga
from api.services.mapa import ler_vaga
from rest_framework.decorators import api_view
from rest_framework.response import Response

@api_view(['GET'])
def listar_mapa_por_dia_view(request):
    data = request.GET.get('data')
    vagas_json = []

    for vaga in Vaga.objects.all():
        vaga_id = vaga.localizacao
        dados = ler_vaga(vaga_id, data)
        if not dados:
            # Monta dicionário default com vaga_id preenchido
            dados = {
                "vaga_id": vaga_id,
                "status": "disponivel",
                "tipo": vaga.tipo,
                "placa": None,
                "cpf": None,
                "hora_entrada": None,
                "data": data
            }
        else:
            # Garante que vaga_id esteja presente (até para dados lidos do Redis)
            dados['vaga_id'] = vaga_id
            dados['data'] = data  # só para garantir

        vagas_json.append(dados)
    return Response(vagas_json)

# @api_view(['GET'])
# def listar_vagas_por_dia_view(request):
#     data = request.GET.get('data')  # formato: 'YYYY-MM-DD'
#     if not data:
#         return Response({"erro": "Data não informada"}, status=400)
#     vagas = listar_vagas_dia(data)
#     return Response(vagas)


# from rest_framework.decorators import api_view
# from rest_framework.response import Response
# from api.services.mapa import listar_todos_registros_mapa

# @api_view(['GET'])
# def listar_todos_registros_mapa_view(request):
#     registros = listar_todos_registros_mapa()
#     return Response(registros)


@api_view(['GET'])
def listar_vagas_por_dia_view(request):
    data = request.GET.get('data')
    if not data:
        return Response({'erro': 'Informe o parâmetro data (YYYY-MM-DD)'}, status=400)
    vagas = []
    for vaga in Vaga.objects.all():
        vaga_id = vaga.localizacao
        dados = ler_vaga(vaga_id, data)
        if dados:
            vagas.append(dados)
        else:
            vagas.append({
                "vaga_id": vaga_id,
                "status": "disponivel",
                "tipo": vaga.tipo,
                "placa": None,
                "cpf": None,
                "hora_entrada": None,
                "data": data,
            })
    return Response(vagas)
