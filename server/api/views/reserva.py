from rest_framework.response import Response
from rest_framework.decorators import api_view
from rest_framework import status
from api.serializers.reserva import CriarReservaSerializer
from api.models import Usuario, Veiculo, Credencial, Reserva, Vaga
from api.services.reserva import criar_reserva, liberar_vaga_e_alocar_fila
from django.utils import timezone
from api.services.incidente import incidente_acesso_nao_autorizado, incidente_tempo_excedido, incidente_tentativa_fraude
from api.serializers.reserva import ReservaDetalhesSerializer
from django.http import JsonResponse
from api.models import Usuario, FilaDeEspera


@api_view(['POST'])
def criar_reserva_view(request):
    serializer = CriarReservaSerializer(data=request.data)
    if serializer.is_valid():
        try:
            usuario = Usuario.objects.get(cpf=serializer.validated_data['cpf'])
        except Usuario.DoesNotExist:
            return Response({'erro': 'Usuário não encontrado'}, status=status.HTTP_404_NOT_FOUND)

        veiculo_placa = serializer.validated_data['veiculo']
        try:
            veiculo = Veiculo.objects.get(placa=veiculo_placa, usuario=usuario)
        except Veiculo.DoesNotExist:
            return Response({'erro': 'Veículo não encontrado para este usuário'}, status=status.HTTP_404_NOT_FOUND)

        data = serializer.validated_data.get('data')
        tipo = serializer.validated_data.get('tipo')
        vaga_localizacao = serializer.validated_data.get('vaga')
        vaga_obj = None

        if vaga_localizacao:
            try:
                vaga_obj = Vaga.objects.get(localizacao=vaga_localizacao)
            except Vaga.DoesNotExist:
                return Response({'erro': 'Vaga não encontrada'}, status=status.HTTP_404_NOT_FOUND)

        reserva = criar_reserva(
            usuario=usuario,
            veiculo=veiculo,
            data=data,
            tipo=tipo,
            vaga=vaga_obj
        )

        if reserva:
            return Response({'mensagem': 'Reserva criada com sucesso', 'id_reserva': reserva.id}, status=status.HTTP_201_CREATED)
        else:
            return Response({'mensagem': 'Sem vagas disponíveis ou vaga selecionada indisponível. Usuário na fila de espera.'}, status=status.HTTP_200_OK)
    
    else:
        print("Erros no serializer:", serializer.errors) 
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


from api.services.mapa import atualizar_vaga

@api_view(['POST'])
def confirmar_entrada_view(request):
    credencial_id = request.data.get('credencial_id')
    placa = request.data.get('placa')

    try:
        credencial = Credencial.objects.get(id=credencial_id, status='ativo')
        reserva = Reserva.objects.get(credencial=credencial)

        if reserva.veiculo.placa != placa:
            incidente_tentativa_fraude(reserva.usuario, reserva)
            return Response({'erro': 'Placa não corresponde à credencial.'}, status=status.HTTP_400_BAD_REQUEST)

        agora = timezone.now()

        if reserva.data != agora.date():
            incidente_acesso_nao_autorizado(reserva.usuario, reserva)
            return Response({'erro': 'A entrada só pode ser confirmada no dia da reserva.'}, status=status.HTTP_400_BAD_REQUEST)

        if reserva.vaga is None:
            return Response({'erro': 'Reserva ainda não tem vaga alocada.'}, status=status.HTTP_400_BAD_REQUEST)

        reserva.data_hora_entrada = agora
        reserva.save()

        credencial.status = 'bloqueado'
        credencial.save()

        serializer = ReservaDetalhesSerializer(reserva)
        return Response({
            'mensagem': 'Entrada confirmada com sucesso.',
            'reserva': serializer.data
        }, status=status.HTTP_200_OK)

    except Credencial.DoesNotExist:
        return Response({'erro': 'Credencial inválida ou inativa.'}, status=status.HTTP_404_NOT_FOUND)
    except Reserva.DoesNotExist:
        return Response({'erro': 'Reserva não encontrada para essa credencial.'}, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({'erro': f'Erro interno: {str(e)}'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
def confirmar_saida_view(request):
    credencial_id = request.data.get('credencial_id')
    placa = request.data.get('placa')

    try:
        credencial = Credencial.objects.get(id=credencial_id, status='bloqueado')

        reservas = Reserva.objects.filter(credencial=credencial, status='ativa')
        if not reservas.exists():
            return Response({'erro': 'Nenhuma reserva ativa encontrada para essa credencial.'}, status=status.HTTP_404_NOT_FOUND)

        reserva = reservas.first()

        if reserva.veiculo.placa != placa:
            return Response({'erro': 'Placa não corresponde à credencial.'}, status=status.HTTP_400_BAD_REQUEST)

        agora = timezone.now()
        entrada = reserva.data_hora_entrada
        if entrada and (agora - entrada).total_seconds() > 12 * 3600:
            incidente_tempo_excedido(reserva.usuario, reserva)

        reserva.data_hora_saida = agora
        reserva.status = 'concluida'
        reserva.save()

        # ATUALIZA REDIS: libera a vaga para o mesmo dia da reserva
        atualizar_vaga(
            vaga_id=reserva.vaga.localizacao,
            data=reserva.data.isoformat(),
            novos_dados={
                "status": "disponivel",
                "placa": None,
                "cpf": None,
                "hora_entrada": None,
                "tipo": reserva.vaga.tipo,
                "data": reserva.data.isoformat(),
                "vaga_id": reserva.vaga.localizacao
            }
        )

        if reserva.vaga:
            liberar_vaga_e_alocar_fila(reserva.vaga)
        credencial.status = 'desativado'
        credencial.save()

        serializer = ReservaDetalhesSerializer(reserva)
        return Response({
            'mensagem': 'Saída confirmada com sucesso.',
            'reserva': serializer.data
        }, status=status.HTTP_200_OK)

    except Credencial.DoesNotExist:
        return Response({'erro': 'Credencial inválida ou inativa.'}, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({'erro': f'Erro interno: {str(e)}'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
def reserva_detalhes_view(request, id):
    try:
        reserva = Reserva.objects.get(id=id)
    except Reserva.DoesNotExist:
        return Response({'erro': 'Reserva não encontrada'}, status=status.HTTP_404_NOT_FOUND)

    serializer = ReservaDetalhesSerializer(reserva)
    return Response(serializer.data, status=status.HTTP_200_OK)

@api_view(['GET'])
def reservas_por_cpf_view(request, cpf):
    try:
        reservas = Reserva.objects.filter(usuario__cpf=cpf).order_by('-data_hora_entrada')
        if not reservas.exists():
            return Response({'erro': 'Nenhuma reserva encontrada para este CPF'}, status=status.HTTP_404_NOT_FOUND)
        
        serializer = ReservaDetalhesSerializer(reservas, many=True)
        return Response(serializer.data)
    except Exception as e:
        return Response({'erro': 'Erro ao buscar reserva'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
def consultar_fila_espera_por_cpf_view(request, cpf):
    try:
        usuario = Usuario.objects.get(cpf=cpf)
    except Usuario.DoesNotExist:
        return JsonResponse({"erro": "Usuário não encontrado"}, status=404)

    filas = FilaDeEspera.objects.filter(usuario=usuario).order_by('-prioridade', 'data_hora')

    dados = [{
        "id": f.id,
        "prioridade": f.prioridade,
        "data_hora": f.data_hora.isoformat(),
        "data_reserva": f.data_reserva.isoformat() if f.data_reserva else None,
        "status": f.status,
        "reserva_id": f.reserva.id if f.reserva else None
    } for f in filas]

    return JsonResponse(dados, safe=False)
